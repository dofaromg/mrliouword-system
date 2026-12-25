#!/usr/bin/env python3
"""分支內原文保留稽核：整行比對＋去空白，比對基準是各檔自己的第一個 commit。
用法：python3 verbatim_audit.py [目標 revision，預設工作樹]"""
import os, subprocess, sys

def repo_root():
    """倉庫根目錄。TARGETS 的路徑是相對 repo root 的（git show 也是這樣解），
    所以工作樹模式必須用同一個根來解，否則從 tools/ 執行會 FileNotFoundError。
    CodeRabbit 對 f9c556a 的 Minor 指出這一點。"""
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise SystemExit(f"git rev-parse --show-toplevel 失敗 (rc={r.returncode}): {r.stderr.strip()}")
    return r.stdout.strip()

TARGETS = [
    ("docs/retrospective/2026-12-08_windows_invalid_filenames_session_record.md", "3f3c59d"),
    ("dl580_handover/MANIFEST.json",                                              "4accc79"),
    ("dl580_handover/README_DL580_建檔步驟.md",                                   "4accc79"),
    ("dl580_handover/verify_on_dl580.py",                                         "4accc79"),
]

def git_show(rev, path):
    r = subprocess.run(["git", "show", f"{rev}:{path}"],
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise SystemExit(f"git show {rev}:{path} 失敗 (rc={r.returncode}): {r.stderr.strip()}")
    return r.stdout

def read_target(rev, path):
    if rev is None:
        with open(os.path.join(repo_root(), path), encoding="utf-8") as fh:
            return fh.read()
    return git_show(rev, path)

def norm(text):
    return ["".join(line.split()) for line in text.split("\n") if line.strip()]

def main():
    target_rev = sys.argv[1] if len(sys.argv) > 1 else None
    print(f"目標 = {target_rev or '工作樹'}；編碼一律 utf-8；比對 = 整行＋去空白")
    total = 0
    for path, first in TARGETS:
        old = norm(git_show(first, path))
        cur = set(norm(read_target(target_rev, path)))
        missing = [l for l in old if l not in cur]
        total += len(missing)
        print(f"  {first} -> {path}")
        print(f"      原文 {len(old)} 行，其中 {len(missing)} 行在目標裡逐字與去空白都找不到")
        for l in missing:
            print(f"        - {l[:100]}")
    print(f"合計缺行 {total}")

if __name__ == "__main__":
    main()
