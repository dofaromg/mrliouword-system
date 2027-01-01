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


def git_lfs_off(*args):
    """把 LFS 過濾器關掉的 git 指令。

    **`-c` 只作用於這一個 git 行程，不會寫進 clone 出來的 repo。** 實測：
    clone 完進去查 `git config --get filter.lfs.smudge`，拿到的是那台機器自己的設定，
    不是我傳的 `cat`。所以 clone、fetch、checkout **每一條都要自己帶**，
    只給 clone 帶是不夠的——CodeRabbit 在對 `353d448` 的 review 指出這一點。

    漏掉 checkout 的後果很具體：clone 那一步被繞過去了，checkout 卻用機器原本的
    過濾器，於是在沒裝 git-lfs 的機器上可能回非 0，收據記成 `checkout_failed`，
    `delta_status()` 就給 D-4 一個**否定結論**——而那是 LFS 失敗，不是檔名失敗。
    """
    return [
        "git",
        "-c", "filter.lfs.smudge=cat",
        "-c", "filter.lfs.clean=cat",
        "-c", "filter.lfs.process=",
        "-c", "filter.lfs.required=false",
    ] + list(args)


def walk_worktree(root):
    """實際走訪工作樹（排除 .git），證明有沒有簽出檔案。

    `git ls-files` 列的是 index，不是工作樹，而且未追蹤檔案不會出現在裡面，
    所以它不能單獨當「工作樹是空的」的證據。走訪失敗時記 not_available，
    **不記 0**——量不到不是量到 0。
    """
    out = {"files_walked": 0, "dirs_walked": 0, "top_level_names": []}
    errors = []
    try:
        for name in sorted(os.listdir(root)):
            out["top_level_names"].append(name)
        for dirpath, dirnames, filenames in os.walk(
            root, onerror=lambda e: errors.append(str(e))
        ):
            if ".git" in dirnames:
                dirnames.remove(".git")
            out["dirs_walked"] += len(dirnames)
            out["files_walked"] += len(filenames)
    except OSError as e:
        return {"status": "not_available", "error": "%s: %s" % (type(e).__name__, e)}
    if errors:
        out["status"] = "walked_with_errors"
        out["errors"] = errors
    else:
        out["status"] = "walked"
    return out


def clone_test(ref, label, do_checkout):
    """
    D-4 要的就是這一段：在這台機器上實跑 clone。

    do_checkout=True  → 預設行為，會建工作樹，受檔名限制影響
    do_checkout=False → --no-checkout，只寫 objects/refs，不受檔名限制
    """
    result = {"ref": ref, "label": label, "checkout": do_checkout, "steps": []}
    tmp = tempfile.mkdtemp(prefix="mrl_clone_%s_" % label)
    target = os.path.join(tmp, "repo")
    # 暫存目錄**不自動刪**：倉庫規章的刪除限制明確涵蓋「暫存檔、測試副本」，
    # 且要求任何刪除都要反覆確認。路徑寫進收據，由人決定何時清。
    result["workdir"] = target
    result["workdir_retained"] = True

    # 把 LFS 過濾器關掉再 clone。**這不是為了好看，是為了讓這個測試只問一件事。**
    # 2026-12-12 在 DL580 實機上發現：倉庫根目錄的 .gitattributes 對 18 種副檔名
    # 設了 filter=lfs，而那台機器沒裝 git-lfs，於是 checkout 整個中止
    # （`git-lfs: command not found` → `Clone succeeded, but checkout failed`）。
    # 不關掉它，三組測試在那台機器上全部會記成 clone_failed，D-4 會被記成「仍未解決」，
    # 而真正的原因跟檔名**無關**。關掉之後 LFS 檔會以指標文字簽出，
    # 工作樹照建，檔名限制照測——那才是 D-4 要問的東西。
    # git-lfs 在不在，另外量、另外記（見 lfs_probe），不混進這個結果裡。
    # 這一行原本是（逐字保留，依 append_only 不讓任何一版文字消失）：
    #     cmd = ["git", "clone", "--no-tags", "--filter=blob:none"]
    cmd = git_lfs_off("clone", "--no-tags", "--filter=blob:none")
    if not do_checkout:
        cmd.append("--no-checkout")
    cmd += [REPO_URL, target]
    step = run(cmd)
    result["steps"].append(step)
    if step.get("returncode") != 0:
        result["outcome"] = "clone_failed"
        return result

    step = run(git_lfs_off("fetch", "--depth", "1", "origin", ref), cwd=target)
    result["steps"].append(step)
    if step.get("returncode") != 0:
        result["outcome"] = "fetch_failed"
        return result

    if not do_checkout:
        # --no-checkout 的情境**不得**簽出，否則測到的是 checkout 限制，
        # 不是它號稱要測的「不建工作樹的 clone」。
        # 兩個證據分開記，因為它們證的不是同一件事：
        #   `git ls-files` 列的是 **index**，不是工作樹，未追蹤檔案不會出現在裡面
        #   （CodeRabbit 在 PR #105 對 `0b46e84` 的 review 指出，已實測確認）。
        #   所以另外**實際走訪目錄**，那才是工作樹的證據。
        step = run(["git", "ls-files"], cwd=target)
        result["steps"].append(step)
        if step.get("returncode") == 0:
            result["index_files_listed"] = len(
                [l for l in (step.get("stdout") or "").splitlines() if l.strip()]
            )
            result["index_listing_status"] = "listed"
        else:
            # 指令失敗或 timeout 時 stdout 是空的。空輸出不是「0 檔」，
            # 是「量不到」——不得把量不到寫成量到 0。
            result["index_files_listed"] = None
            result["index_listing_status"] = "not_available"
        result["worktree_walk"] = walk_worktree(target)
        result["outcome"] = "clone_no_checkout_succeeded"
        result["note"] = (
            "刻意不跑 git checkout。檔名限制擋的是 checkout，"
            "所以這一組證明的是：不建工作樹的 clone 不受壞檔名影響。"
        )
        return result

    step = run(git_lfs_off("checkout", "--force", ref), cwd=target)
    result["steps"].append(step)
    result["checkout_returncode"] = step.get("returncode")
    if step.get("returncode") == 0:
        result["outcome"] = "checkout_succeeded"
        result["tree_scan"] = scan_invalid(target)
    elif step.get("returncode") is None:
        # timeout／指令不存在時 `run()` 記 returncode=None。那是**量不到**，
        # 不是「checkout 失敗」——把它記成 checkout_failed，D-4 就會拿到一個
        # 沒有依據的否定結論。CodeRabbit 在對 `0b46e84` 的 review 指出。
        result["outcome"] = "checkout_unavailable"
    else:
        # 這不是腳本壞了。改名前的 commit 在 Windows 上簽出失敗是
        # **預期結果**，而且正是「歷史不改寫」的代價。
        result["outcome"] = "checkout_failed"
    return result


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
    try:
        digest, size = hash_file(path)
    except OSError as e:
        # 讀不到就記成未量測，**不要讓整份收據生不出來**。
        return {
            "status": "not_attempted",
            "path": os.path.abspath(path),
            "reason": "讀取失敗: %s: %s" % (type(e).__name__, e),
        }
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
        # git-lfs 單獨量、單獨記。這台機器有沒有裝它，跟「改名後 clone 成不成功」
        # 是兩件事；2026-12-12 在 DL580 上就是因為沒裝它而 checkout 失敗，
        # 那跟檔名無關。clone 測試一律關掉 LFS 過濾器，所以這個結果不影響 D-4。
        "lfs_probe": run(["git", "lfs", "version"]),
        "lfs_note": (
            "clone 測試以 -c filter.lfs.smudge=cat -c filter.lfs.process= "
            "-c filter.lfs.required=false 執行，LFS 檔以指標文字簽出。"
            "這樣三組測試問的才只有檔名這一件事。"
        ),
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
        ct_res = {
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
        ct_res["workdirs_retained"] = [
            v["workdir"] for v in ct_res.values()
            if isinstance(v, dict) and v.get("workdir")
        ]
        receipt["clone_tests"] = ct_res

    os.makedirs(args.out, exist_ok=True)
    # append_only：只新增，不覆寫。同一秒跑兩次會撞檔名，所以用獨佔建立，
    # 撞到就換一個後綴，絕不蓋掉已存在的收據。
    json_path, md_path, suffix = None, None, 0
    reserved_unused = []  # 撞名時保留下來、沒寫內容的空檔，一律不刪
    while json_path is None:
        tag = stamp if suffix == 0 else "%s_%d" % (stamp, suffix)
        jp = os.path.join(args.out, "dl580_receipt_%s.json" % tag)
        mp = os.path.join(args.out, "dl580_receipt_%s.md" % tag)
        if os.path.exists(jp) or os.path.exists(mp):
            suffix += 1
            continue
        try:
            jfh = open(jp, "x", encoding="utf-8")
        except FileExistsError:
            suffix += 1
            continue
        try:
            mfh = open(mp, "x", encoding="utf-8")
        except FileExistsError:
            # **不刪 jp。** 規章的刪除限制涵蓋「暫存檔、測試副本」，
            # 連「本次剛建立的空檔」也不例外——這正是 E-8 犯過的錯的同一形狀。
            # 保留它，把路徑寫進收據，由人決定何時清。
            # CodeRabbit 在對 `0b46e84` 的 review 指出原本這裡會 os.unlink。
            jfh.close()
            reserved_unused.append(os.path.abspath(jp))
            suffix += 1
            continue
        json_path, md_path = jp, mp
        receipt["receipt_files"] = {"json": os.path.abspath(jp), "md": os.path.abspath(mp)}
        if reserved_unused:
            receipt["reserved_unused_files"] = reserved_unused
        with jfh:
            json.dump(receipt, jfh, ensure_ascii=False, indent=2)
        with mfh:
            mfh.write(render_md(receipt))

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

    if isinstance(ct, dict) and ct.get("workdirs_retained"):
        print()
        print("暫存 clone **刻意保留**（規章：暫存檔／測試副本也不自行刪除）：")
        for d in ct["workdirs_retained"]:
            print("  " + d)
        print("要清理請自行刪除，本腳本不刪任何東西。")

    print()
    d2, d4 = delta_status(receipt)
    print("這份收據關掉了什麼：")
    print("  D-2  %s" % d2)
    print("  D-4  %s" % d4)
    print("  D-3  未處理（需投影端 Windows CI 的 job log，本腳本不取）")
    print("  D-7  未處理（需 Mrliou/* 存取權，本腳本不取）")
    print()
    print("交回 .json（完整證據）與 .md（可讀摘要）。Markdown 若標了截斷，")
    print("完整輸出只在 .json 裡，請一併交回。")


def delta_status(r):
    """只依實測結果判定，不預設成功。"""
    m = r.get("machine", {})
    d2 = "已量測：sys.platform=%s（可據此判定）" % m.get("sys.platform")

    ct = r.get("clone_tests", {})
    if not isinstance(ct, dict) or ct.get("status") == "not_attempted":
        return d2, "**仍未解決** —— clone 測試未執行（%s）。要關 D-4 必須不加 --no-clone 再跑一次" % (
            ct.get("reason") if isinstance(ct, dict) else "未執行"
        )
    after = ct.get("after_rename_with_checkout", {})
    oc = after.get("outcome")
    # 「D-4 的驗證已完成」與「改名後 clone 成功」是**兩件事**，分開講。
    # 原本四處（紀錄、README、MANIFEST、這裡）把它們混在一句「已關閉」裡，
    # 於是 `checkout_failed` 同時被寫成「關閉」又寫成「只有成功才關閉」。
    # CodeRabbit 在對 `0b46e84` 的 review 指出這個不一致。
    if oc == "checkout_succeeded":
        scan = after.get("tree_scan", {})
        return d2, (
            "**驗證已完成，結論是肯定的** —— 改名後含 checkout 的 clone 成功，"
            "工作樹走 %s 檔、%s 個禁用字元檔名" % (scan.get("files_walked"), scan.get("invalid_count"))
        )
    if oc == "checkout_failed":
        return d2, (
            "**驗證已完成，結論是否定的** —— checkout 實際跑完並回傳非 0，"
            "改名後仍簽不出來，見收據原始輸出（rc=%s）" % after.get("checkout_returncode")
        )
    if oc == "checkout_unavailable":
        return d2, (
            "**仍未解決** —— checkout **量不到**（timeout 或指令不存在，returncode=None），"
            "那不是「失敗」，不能據此給否定結論。要判定 D-4 必須重跑一次"
        )
    return d2, "**仍未解決** —— 改名後那一組沒走到 checkout（outcome=%s），clone/fetch 階段就失敗了，不能據此判定 D-4" % oc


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
    lp = r.get("lfs_probe", {})
    out.append(
        "git lfs version: %s (returncode=%s)"
        % (
            ((lp.get("stdout") or "") or (lp.get("stderr") or "") or lp.get("error", "")).strip().replace("\n", " ")
            or "（無輸出）",
            lp.get("returncode"),
        )
    )
    out.append("```")
    out.append("")
    out.append(
        "> git-lfs 在不在，**不影響 D-4 的判定**：clone／fetch／checkout 都帶著 "
        "`-c filter.lfs.smudge=cat -c filter.lfs.process= -c filter.lfs.required=false` 執行。"
    )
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
            (
                "before_rename_no_checkout",
                "改名前、--no-checkout → 應成功，且**不跑 checkout**（證明不建工作樹就不受檔名限制）",
            ),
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
        # --no-checkout 那一組的證據：index 與工作樹**分開**列。
        # CodeRabbit 在對 353d448 的 review 指出，原本只有 JSON 有這一段，
        # 而 README 允許只交回 .md——那樣「有沒有真的沒簽出」在可讀收據裡就沒有證據。
        nc = ct.get("before_rename_no_checkout", {})
        if nc:
            out.append("`--no-checkout` 那一組的工作樹證據：")
            out.append("")
            out.append("```")
            out.append("index_listing_status: %s" % nc.get("index_listing_status"))
            out.append("index_files_listed:   %s  (git ls-files，列的是 index，不是工作樹)"
                       % nc.get("index_files_listed"))
            ww = nc.get("worktree_walk") or {}
            out.append("worktree_walk.status:      %s" % ww.get("status"))
            out.append("worktree_walk.files_walked: %s" % ww.get("files_walked"))
            out.append("worktree_walk.dirs_walked:  %s" % ww.get("dirs_walked"))
            out.append("worktree_walk.top_level:    %s" % (ww.get("top_level_names"),))
            for e in (ww.get("errors") or []):
                out.append("  WALK-ERROR: %s" % e)
            if ww.get("error"):
                out.append("  WALK-ERROR: %s" % ww["error"])
            out.append("```")
            out.append("")
            out.append(
                "> `worktree_walk` 才是「沒簽出」的證據（實走目錄）。"
                "`status` 不是 `walked` 時代表**量不到**，不是量到 0。"
            )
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
                for tag, txt in (("stdout", so), ("stderr", se)):
                    if not txt:
                        continue
                    out.append("--- %s ---" % tag)
                    if len(txt) > 4000:
                        # 不默默截斷：明示被截了多少，並指向完整輸出在哪
                        out.append(txt[:4000])
                        out.append(
                            "...[本 Markdown 在此截斷：%s 共 %d 字元，少了 %d 字元。"
                            "完整輸出在同名 .json 收據裡，請一併交回]"
                            % (tag, len(txt), len(txt) - 4000)
                        )
                    else:
                        out.append(txt)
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
    out.append("## 三之二、暫存 clone 的去處")
    out.append("")
    ctr = (r.get("clone_tests") or {}).get("workdirs_retained")
    if ctr:
        out.append("**刻意保留，本腳本不刪任何東西**（規章的刪除限制涵蓋暫存檔與測試副本）：")
        out.append("")
        out.append("```")
        for d in ctr:
            out.append(d)
        out.append("```")
        out.append("")
        out.append("要清理請自行刪除。")
    else:
        out.append("無（clone 測試未執行）。")
    out.append("")
    out.append("## 三之三、這份收據關掉了哪些 delta")
    out.append("")
    d2, d4 = delta_status(r)
    out.append("| delta | 依本收據的實測結果 |")
    out.append("| --- | --- |")
    out.append("| D-2 | %s |" % d2)
    out.append("| D-4 | %s |" % d4)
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
