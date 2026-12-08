#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
在 DL580 本機跑這一支，產生「DL580 實機收據」。

為什麼需要它
------------
本輪的 session 紀錄裡有四條驗不了的 delta，全部是因為寫紀錄的那個
Claude session 跑在雲端 Linux 容器裡，碰不到 DL580：

    D-2  DL580 的 platform 是不是 win32            —— 無存取權
    D-3  Windows CI 掛在 invalid path / exit 128   —— 無 job log
    D-4  改名後 git clone 在 DL580 上會不會成功     —— 無法實跑
    D-7  投影端與載體分支現狀                       —— 不在存取範圍

這支腳本在 DL580 上跑，可以直接關掉 D-2 與 D-4：它們需要的就是
「在那台機器上跑一次、把原文輸出貼回來」。D-3 需要 CI job log、
D-7 需要投影端存取權，這支腳本**不碰**，照實記成未處理。

它只做量測，不做判斷
--------------------
- 每一項都附產生它的指令與原始輸出（stdout / stderr / returncode）。
- 量不到的一律寫 not_attempted 並附原因，**不寫成成功也不寫成失敗**。
- 不改動任何既有檔案，不刪任何東西，只在輸出目錄新增檔案。
  （倉庫規章：history_policy append_only、任何刪除都要反覆確認）

用法
----
    python verify_on_dl580.py                     # 全部跑，含 clone 測試
    python verify_on_dl580.py --no-clone          # 跳過 clone（離線時）
    python verify_on_dl580.py --out D:\MRL\receipts
    python verify_on_dl580.py --record <紀錄檔路徑>   # 驗存檔的紀錄雜湊

輸出
----
    dl580_receipt_<時間戳>.json   機器可讀，含每一項的原始輸出
    dl580_receipt_<時間戳>.md     人可讀，可直接貼進 session 紀錄

把 .md 的內容（或 .json）交回，D-2 與 D-4 就能從 delta 變成已驗證。
"""

import argparse
import datetime
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile

# 本輪交付的紀錄檔，以及它在某一個 commit 上的 sha256。
#
# 注意：這份紀錄依 append_only 還在持續被追加，所以雜湊是**綁 commit 的**，
# 不是這個檔名的永久指紋。下面釘的是 RECORD_PINNED_AT 那個 commit 的版本。
# 要驗別的版本，用 --record-sha <你要比的雜湊> 覆蓋，不必改這支腳本。
RECORD_NAME = "2026-12-08_windows_invalid_filenames_session_record.md"
RECORD_REPO_PATH = os.path.join("docs", "retrospective", RECORD_NAME)
RECORD_PINNED_AT = "05b9c574ef7afa3a8960c8c6dd9a0530c26a0110"
RECORD_SHA256 = "f59b5547ce951ebd50122b571d7e2cceee116d4571ae29052b5adc3668e58df3"
RECORD_SIZE = 47873

REPO_URL = "https://github.com/dofaromg/mrliouword-system.git"
# 改名後的 main（雲端量到 970 追蹤檔 / 0 個 Windows 禁用字元檔名）
REF_AFTER_RENAME = "e3484d36dcaf8e7da384aac45d2eff67b0f389d8"
# 改名前的 commit。Windows 上簽出它**預期仍然失敗**，因為歷史不改寫。
REF_BEFORE_RENAME = "647d95503b66812a364616adc31953d5e5b453cd"

INVALID_CHARS = '*?<>:"|'


def run(cmd, cwd=None, timeout=900):
    """跑一條指令，把原始輸出完整記下來。不丟例外，讓呼叫端決定怎麼記。"""
    entry = {"cmd": cmd, "cwd": cwd}
    try:
        p = subprocess.run(
            cmd,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
        )
        entry["returncode"] = p.returncode
        entry["stdout"] = p.stdout.decode("utf-8", "replace")
        entry["stderr"] = p.stderr.decode("utf-8", "replace")
    except FileNotFoundError as e:
        entry["returncode"] = None
        entry["error"] = "command_not_found: %s" % e
    except subprocess.TimeoutExpired:
        entry["returncode"] = None
        entry["error"] = "timeout after %ss" % timeout
    except Exception as e:  # 任何其他失敗也記成資料，不中斷整份收據
        entry["returncode"] = None
        entry["error"] = "%s: %s" % (type(e).__name__, e)
    return entry


def machine_facts():
    """D-2 要的就是這一段：這台機器實際是什麼。"""
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    return {
        "sys.platform": sys.platform,
        "os.name": os.name,
        "platform.platform": platform.platform(),
        "platform.machine": platform.machine(),
        "platform.node": platform.node(),
        "python_version": sys.version,
        "cwd": os.getcwd(),
        "utc_time": now_utc.isoformat(),
        "local_time": now_utc.astimezone().isoformat(),
        "filesystem_encoding": sys.getfilesystemencoding(),
    }


def scan_invalid(root):
    """走實際的工作樹，找含 Windows 禁用字元的檔名。"""
    total = 0
    bad = []
    for dirpath, dirnames, filenames in os.walk(root):
        if ".git" in dirnames:
            dirnames.remove(".git")
        for name in filenames:
            total += 1
            if any(c in name for c in INVALID_CHARS):
                bad.append(os.path.join(dirpath, name)[len(root) :].lstrip("\\/"))
    return {"files_walked": total, "invalid_count": len(bad), "invalid_paths": bad}


def clone_test(ref, label, do_checkout):
    """
    D-4 要的就是這一段：在這台機器上實跑 clone。

    do_checkout=True  → 預設行為，會建工作樹，受檔名限制影響
    do_checkout=False → --no-checkout，只寫 objects/refs，不受檔名限制
    """
    result = {"ref": ref, "label": label, "checkout": do_checkout, "steps": []}
    tmp = tempfile.mkdtemp(prefix="mrl_clone_%s_" % label)
    target = os.path.join(tmp, "repo")
    try:
        cmd = ["git", "clone", "--no-tags", "--filter=blob:none"]
        if not do_checkout:
            cmd.append("--no-checkout")
        cmd += [REPO_URL, target]
        step = run(cmd)
        result["steps"].append(step)
        if step.get("returncode") != 0:
            result["outcome"] = "clone_failed"
            return result

        step = run(["git", "fetch", "--depth", "1", "origin", ref], cwd=target)
        result["steps"].append(step)
        if step.get("returncode") != 0:
            result["outcome"] = "fetch_failed"
            return result

        step = run(["git", "checkout", "--force", ref], cwd=target)
        result["steps"].append(step)
        result["checkout_returncode"] = step.get("returncode")
        if step.get("returncode") == 0:
            result["outcome"] = "checkout_succeeded"
            result["tree_scan"] = scan_invalid(target)
        else:
            # 這不是腳本壞了。改名前的 commit 在 Windows 上簽出失敗是
            # **預期結果**，而且正是「歷史不改寫」的代價。
            result["outcome"] = "checkout_failed"
        return result
    finally:
        # 只刪自己剛建的暫存 clone，不碰任何既有檔案。
        shutil.rmtree(tmp, ignore_errors=True)


def hash_file(path):
    h = hashlib.sha256()
    size = 0
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
            size += len(chunk)
    return h.hexdigest(), size


def find_record():
    """沒給 --record 時，往上找倉庫裡的正本路徑。找不到就回 None，不猜。"""
    here = os.path.abspath(os.path.dirname(__file__))
    for _ in range(4):
        cand = os.path.join(here, RECORD_REPO_PATH)
        if os.path.exists(cand):
            return cand
        cand2 = os.path.join(here, RECORD_NAME)
        if os.path.exists(cand2):
            return cand2
        parent = os.path.dirname(here)
        if parent == here:
            break
        here = parent
    return None


def check_record(path, expected_sha=None):
    auto = False
    if not path:
        path = find_record()
        auto = True
    if not path:
        return {
            "status": "not_attempted",
            "reason": "未提供 --record，且在本檔上溯 4 層內找不到 %s" % RECORD_REPO_PATH,
        }
    if not os.path.exists(path):
        return {"status": "not_attempted", "reason": "路徑不存在: %s" % path}
    digest, size = hash_file(path)
    exp = expected_sha or RECORD_SHA256
    return {
        "status": "measured",
        "path": os.path.abspath(path),
        "path_auto_detected": auto,
        "sha256_measured": digest,
        "sha256_expected": exp,
        "expected_pinned_at_commit": None if expected_sha else RECORD_PINNED_AT,
        "size_measured": size,
        "size_expected": None if expected_sha else RECORD_SIZE,
        "matches": digest == exp,
        "note": (
            "雜湊綁 commit。不相符不代表檔案壞了，可能只是你手上的版本不是 "
            "%s 那一版——這份紀錄依 append_only 持續被追加。" % RECORD_PINNED_AT
        ),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".", help="收據輸出目錄（只新增檔案）")
    ap.add_argument("--record", default=None, help="紀錄檔路徑；省略則自動往上找倉庫正本")
    ap.add_argument("--record-sha", default=None, help="要比對的 sha256，覆蓋腳本內釘的那個")
    ap.add_argument("--no-clone", action="store_true", help="跳過 clone 測試")
    args = ap.parse_args()

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    receipt = {
        "receipt_version": 1,
        "produced_by": "dl580_handover/verify_on_dl580.py",
        "purpose": "在 DL580 本機量測，關閉 session 紀錄的 D-2 與 D-4",
        "generated_at_utc": stamp,
        "machine": machine_facts(),
        "git_version": run(["git", "--version"]),
        "record_file": check_record(args.record, args.record_sha),
        "clone_tests": {},
        "not_attempted": {
            "D-3": "需要投影端 Windows CI 的 job log，本腳本不取",
            "D-7": "需要 Mrliou/mrliouword-system 的存取權，本腳本不取",
        },
    }

    if args.no_clone:
        receipt["clone_tests"] = {
            "status": "not_attempted",
            "reason": "--no-clone",
        }
    else:
        receipt["clone_tests"] = {
            "after_rename_with_checkout": clone_test(
                REF_AFTER_RENAME, "after", True
            ),
            "before_rename_with_checkout": clone_test(
                REF_BEFORE_RENAME, "before", True
            ),
            "before_rename_no_checkout": clone_test(
                REF_BEFORE_RENAME, "before_nc", False
            ),
        }

    os.makedirs(args.out, exist_ok=True)
    json_path = os.path.join(args.out, "dl580_receipt_%s.json" % stamp)
    md_path = os.path.join(args.out, "dl580_receipt_%s.md" % stamp)

    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(receipt, fh, ensure_ascii=False, indent=2)

    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write(render_md(receipt))

    print("收據已寫出（只新增，未改動任何既有檔案）：")
    print("  " + os.path.abspath(json_path))
    print("  " + os.path.abspath(md_path))
    print()
    print("這台機器量到的：")
    print("  sys.platform      = %s" % receipt["machine"]["sys.platform"])
    print("  platform.platform = %s" % receipt["machine"]["platform.platform"])
    ct = receipt["clone_tests"]
    if isinstance(ct, dict) and "after_rename_with_checkout" in ct:
        for key in (
            "after_rename_with_checkout",
            "before_rename_with_checkout",
            "before_rename_no_checkout",
        ):
            print("  %-34s %s" % (key, ct[key].get("outcome")))
    rf = receipt["record_file"]
    if rf.get("status") == "measured":
        print("  紀錄檔                = %s" % rf.get("path"))
        print("  紀錄檔雜湊相符        = %s" % rf.get("matches"))
        if not rf.get("matches"):
            print("    （不相符不等於檔案壞了——雜湊綁 commit，見收據的 note）")
    else:
        print("  紀錄檔                = 未量測：%s" % rf.get("reason"))
    print()
    print("把這兩個檔交回，D-2 與 D-4 就能從 delta 變成已驗證。")
    print("D-3 與 D-7 本腳本沒碰，仍是 delta。")


def render_md(r):
    m = r["machine"]
    out = []
    out.append("# DL580 實機收據")
    out.append("")
    out.append("由 `dl580_handover/verify_on_dl580.py` 在 **DL580 本機**產生。")
    out.append("每一項都附產生它的指令與原始輸出；量不到的寫 `not_attempted`，")
    out.append("**不寫成成功也不寫成失敗**。")
    out.append("")
    out.append("產生時間（UTC）：`%s`" % r["generated_at_utc"])
    out.append("")
    out.append("## 一、這台機器實際是什麼（關閉 D-2）")
    out.append("")
    out.append("| 項目 | 值 |")
    out.append("| --- | --- |")
    for k in (
        "sys.platform",
        "os.name",
        "platform.platform",
        "platform.machine",
        "platform.node",
        "filesystem_encoding",
        "cwd",
        "local_time",
    ):
        out.append("| `%s` | `%s` |" % (k, m.get(k)))
    out.append("")
    out.append("```")
    out.append("python_version: %s" % m.get("python_version", "").replace("\n", " "))
    gv = r.get("git_version", {})
    out.append("git --version: %s" % (gv.get("stdout", "") or gv.get("error", "")).strip())
    out.append("```")
    out.append("")
    out.append("## 二、clone 實跑（關閉 D-4）")
    out.append("")
    ct = r.get("clone_tests", {})
    if ct.get("status") == "not_attempted":
        out.append("**未執行**，原因：`%s`" % ct.get("reason"))
    else:
        out.append("| 測試 | 預期 | 實測 outcome | checkout rc |")
        out.append("| --- | --- | --- | --- |")
        rows = [
            ("after_rename_with_checkout", "改名後、含 checkout → 應成功"),
            ("before_rename_with_checkout", "改名前、含 checkout → 應失敗（歷史不改寫）"),
            ("before_rename_no_checkout", "改名前、--no-checkout → 應成功（不建工作樹）"),
        ]
        for key, expect in rows:
            t = ct.get(key, {})
            out.append(
                "| `%s` | %s | **%s** | `%s` |"
                % (key, expect, t.get("outcome"), t.get("checkout_returncode"))
            )
        out.append("")
        after = ct.get("after_rename_with_checkout", {})
        scan = after.get("tree_scan")
        if scan:
            out.append("改名後工作樹掃描（實走檔案系統，不是看 git tree）：")
            out.append("")
            out.append("```")
            out.append("files_walked:  %s" % scan["files_walked"])
            out.append("invalid_count: %s" % scan["invalid_count"])
            for p in scan["invalid_paths"]:
                out.append("  BAD: %s" % p)
            out.append("```")
            out.append("")
        out.append("<details><summary>每一步的原始輸出</summary>")
        out.append("")
        for key, _ in rows:
            t = ct.get(key, {})
            out.append("### %s" % key)
            out.append("")
            for step in t.get("steps", []):
                out.append("```")
                out.append("$ %s" % " ".join(step.get("cmd", [])))
                out.append("returncode: %s" % step.get("returncode"))
                if step.get("error"):
                    out.append("error: %s" % step["error"])
                so = (step.get("stdout") or "").strip()
                se = (step.get("stderr") or "").strip()
                if so:
                    out.append("--- stdout ---")
                    out.append(so[:4000])
                if se:
                    out.append("--- stderr ---")
                    out.append(se[:4000])
                out.append("```")
                out.append("")
        out.append("</details>")
    out.append("")
    out.append("## 三、存檔的紀錄檔雜湊")
    out.append("")
    rf = r.get("record_file", {})
    if rf.get("status") != "measured":
        out.append("**未執行**，原因：`%s`" % rf.get("reason"))
    else:
        out.append("| 項目 | 值 |")
        out.append("| --- | --- |")
        out.append("| 路徑 | `%s` |" % rf["path"])
        out.append("| sha256 實測 | `%s` |" % rf["sha256_measured"])
        out.append("| sha256 預期 | `%s` |" % rf["sha256_expected"])
        out.append("| 位元組 實測 / 預期 | `%s` / `%s` |" % (rf["size_measured"], rf["size_expected"]))
        out.append("| 預期雜湊釘在 commit | `%s` |" % rf.get("expected_pinned_at_commit"))
        out.append("| **相符** | **%s** |" % rf["matches"])
        out.append("")
        out.append("> %s" % rf.get("note", ""))
    out.append("")
    out.append("## 四、本腳本沒碰的（仍是 delta）")
    out.append("")
    for k, v in r.get("not_attempted", {}).items():
        out.append("- **%s**：%s" % (k, v))
    out.append("")
    out.append("---")
    out.append("")
    out.append("這份收據是 DL580 的實機輸出。沙盒結果不得寫成 DL580 實機結果，")
    out.append("反之亦然：這裡沒有一項是從雲端容器抄來的。")
    out.append("")
    return "\n".join(out)


if __name__ == "__main__":
    main()
