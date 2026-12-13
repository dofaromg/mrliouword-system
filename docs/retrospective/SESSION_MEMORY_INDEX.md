---
canonical_authority: Mr.liou
origin_signature: MrLiouWord
source_repo: dofaromg/mrliouword-system
source_artifact: docs/retrospective/SESSION_MEMORY_INDEX.md
source_version: "2026-12-13"
derivative_role: generated
artifact_owner: Mr.liou
contributors:
  - Claude Code（撰寫）
  - Mr.liou（canonical_authority；2026-12-13 在 PR #105 的 review 指示「新增記憶檔案」，並選定形式為跨輪 session 記憶索引、另開 PR）
transformation: 把 docs/retrospective/ 既有 22 份 session 紀錄的 front matter、H1 與編號 delta 抽成一份跨輪索引，供下一輪開工先讀
verification_status: partial
preserved_at: "2026-12-13"
---

<!-- mrl-origin: MrLiouWord -->

# MRL 跨輪 Session 記憶索引

> **這份不是 CORE。** 母體 `MRL_MOTHER.md` 的 memory 層已經有多個成員
> （`MRL_AgentMemory`、`MRL_MemoryIndex`、`MRL_MemoryArchive`、`MRL_MemoryBridge` 等，
> 用 `python3 tools/mother_core_registry.py --find memory` 可查）。
> 依 `CLAUDE.md`「造新東西之前：先查母體有沒有」，本檔是**倉庫側的 implementation／adapter**，
> `derivative_role: generated`，**不得宣稱自己是任何一個 CORE**。

## 這份要解決什麼

每一輪開工都讀 `CLAUDE.md`，但 `CLAUDE.md` 是規章，不列「前面那些輪各自發生過什麼」。
紀錄有 22 份，翻完太慢，於是**上一輪踩過的坑下一輪照踩**——這一點在
`docs/retrospective/2026-09-20_claude_session_error_log.md` 的九則裡已經出現過不只一次。

本檔是入口，不是摘要。它只做三件事：**列出有哪些紀錄、哪些 delta 還沒解、下一輪先讀什麼。**
要知道某一輪到底怎麼回事，點進那一份讀，本檔不轉述——
轉述會丟細節，而丟掉的那一塊通常就是重蹈覆轍的那一塊。

## 下一輪開工：先讀這三樣

| 順序 | 讀什麼 | 為什麼 |
| --- | --- | --- |
| 1 | `CLAUDE.md`（正本 `Mrliou_claude.md`） | 規章、邊界、七步、完成即停止 |
| 2 | [`2026-09-20_claude_session_error_log.md`](./2026-09-20_claude_session_error_log.md) | 九則錯誤，**一半以上不是自己發現的** |
| 3 | 本檔下方「未解的 delta」一節 | 哪些事到今天還是驗不了 |

## 全部 session 紀錄

| 日期 | 主題（檔案的 H1） | verification_status | 檔案 |
| --- | --- | --- | --- |
| 2026-09-22 | Channel 單寫者修補 session 紀錄 | `partial` | [`2026-09-22_channel_single_writer_session_record.md`](./2026-09-22_channel_single_writer_session_record.md) |
| 2026-09-22 | Session 紀錄 — 2026-09-22 Cloudflare Origin CA 與 particle-api 建構 | `partial` | [`2026-09-22_cloudflare_origin_ca_and_build_session_record.md`](./2026-09-22_cloudflare_origin_ca_and_build_session_record.md) |
| 2026-09-22 | Session 紀錄 — 2026-09-22 CodeQL c-cpp 掃描範圍 | `partial` | [`2026-09-22_codeql_c_cpp_scope_session_record.md`](./2026-09-22_codeql_c_cpp_scope_session_record.md) |
| 2026-09-22 | Session 紀錄 — 2026-09-22 兩個上傳包的收納與核對 | `partial` | [`2026-09-22_two_uploaded_packages_intake_session_record.md`](./2026-09-22_two_uploaded_packages_intake_session_record.md) |
| 2026-09-22 | Session 紀錄 — 2026-09-22 方案 C：Git 上游檔搬入 vendor/git/ | `partial` | [`2026-09-22_vendor_git_relocation_session_record.md`](./2026-09-22_vendor_git_relocation_session_record.md) |
| 2026-09-23 | Channel 五步復盤 R01 | `partial` | [`2026-09-23_channel_single_writer_recheck_session_record.md`](./2026-09-23_channel_single_writer_recheck_session_record.md) |
| 2026-09-23 | Channel uncertain-response receipt — R04 | `partial` | [`2026-09-23_channel_uncertain_receipt_session_record.md`](./2026-09-23_channel_uncertain_receipt_session_record.md) |
| 2026-09-25 | 2026-09-25 來源漏檢修補與同系統關係回填 | `partial` | [`2026-09-25_provenance_repair_session_record.md`](./2026-09-25_provenance_repair_session_record.md) |
| 2026-09-26 | 2026-09-26 誤判更正紀錄 | `partial` | [`2026-09-26_misjudgment_rectification_session_record.md`](./2026-09-26_misjudgment_rectification_session_record.md) |
| 2026-09-27 | 2026-09-27 詳查與更正 R02 | `partial` | [`2026-09-27_extended_rectification_session_record.md`](./2026-09-27_extended_rectification_session_record.md) |
| 2026-09-29 | 2026-09-24～09-29：Cloudflare secrets、錯誤部署、公開 log 外露 | `partial` | [`2026-09-29_cloudflare_secrets_wrong_deploy_session_record.md`](./2026-09-29_cloudflare_secrets_wrong_deploy_session_record.md) |
| 2026-09-29 | 2026-09-29 MRL 世界模型本體建構 session 紀錄 | `partial` | [`2026-09-29_mrl_world_model_build_session_record.md`](./2026-09-29_mrl_world_model_build_session_record.md) |
| 2026-10-02 | 2026-10-02 Mrliouhan.ai／Manus 事件 session record | `partial` | [`2026-10-02_mrliouhan_manus_domain_incident_session_record.md`](./2026-10-02_mrliouhan_manus_domain_incident_session_record.md) |
| 2026-10-04 | 系統狀態實測紀錄 — 2026-10-04 | `partial` | [`2026-10-04_system_status_test_session_record.md`](./2026-10-04_system_status_test_session_record.md) |
| 2026-10-05 | PR #93 Codecov migration session record | `partial` | [`2026-10-05_MRL_codecov_migration_session_record.md`](./2026-10-05_MRL_codecov_migration_session_record.md) |
| 2026-10-05 | 2026-10-05 provenance CI failure session record | `partial` | [`2026-10-05_provenance_ci_failure_session_record.md`](./2026-10-05_provenance_ci_failure_session_record.md) |
| 2026-10-17 | 2026-10-17 structure-indexer 授權拒絕查證與倉庫健康檢查 session 紀錄 | `partial` | [`2026-10-17_structure_indexer_grant_and_health_check_session_record.md`](./2026-10-17_structure_indexer_grant_and_health_check_session_record.md) |
| 2026-12-05 | 2026-12-05 PR #99 SystemA/SystemB 十則缺陷查證與修正 session 紀錄 | `**無 front matter**` | [`2026-12-05_pr99_systemab_defects_session_record.md`](./2026-12-05_pr99_systemab_defects_session_record.md) |
| 2026-12-06 | 2026-12-06 PR #99 復查與 landed_via 收尾 session 紀錄 | `partial` | [`2026-12-06_pr99_landed_via_closeout_session_record.md`](./2026-12-06_pr99_landed_via_closeout_session_record.md) |
| 2026-12-06 | 2026-12-06 SystemA/SystemB 六條審查缺陷修正 session 紀錄 | `partial` | [`2026-12-06_systemab_six_defect_fixes_session_record.md`](./2026-12-06_systemab_six_defect_fixes_session_record.md) |
| 2026-12-08 | 2026-12-08 Windows 禁用字元檔名改名 — Session 紀錄 | `partial` | [`2026-12-08_windows_invalid_filenames_session_record.md`](./2026-12-08_windows_invalid_filenames_session_record.md) |
| 2026-12-13 | 2026-12-13 跨輪 session 記憶索引 — Session 紀錄 | `partial` | [`2026-12-13_session_memory_index_session_record.md`](./2026-12-13_session_memory_index_session_record.md) |
| （檔名無日期） | MRL PR #87 provenance 收斂紀錄 | `partial` | [`MRL_PR87_Provenance_Closure_20260927_session_record.md`](./MRL_PR87_Provenance_Closure_20260927_session_record.md) |

另有三份不是 session 紀錄、但屬於同一層的檔案：

| 檔案 | 是什麼 |
| --- | --- |
| [`2026-09-20_claude_session_error_log.md`](./2026-09-20_claude_session_error_log.md) | 九則錯誤紀錄，`CLAUDE.md` 指名開工前讀 |
| [`SESSION_RECORD_TEMPLATE.md`](./SESSION_RECORD_TEMPLATE.md) | 格式本身，不是紀錄 |
| `2026-09-22_*_evidence.json`／`2026-09-23_*_evidence.json` | 三份結構化證據，附在對應紀錄旁 |

## 這份索引量到的三件事

不是評價，是從檔案本身量出來的：

1. **沒有任何一輪是 `verified`。** 23 份紀錄中 22 份有 front matter，
   `verification_status` **22 份全部都是 `partial`**。這代表每一輪都有驗不了的東西留下來——
   依 `.mrliou/meta.json` 的 `difference_policy: preserve_as_delta_not_failure`，
   那是對的做法，但也代表**「partial」已經變成預設值，不再帶有警示作用**。
2. **一份沒有 front matter**：`2026-12-05_pr99_systemab_defects_session_record.md`。
   沒有 front matter 就沒有 `verification_status`、沒有 `derivative_role`、
   也不會被來源欄位檢查看見。
3. **只有三份用了可指認的編號**（`E-n`／`D-n`／`M-n`）：
   `2026-09-22_two_uploaded_packages_intake`（`D-1`、`D-2`、`D-3`、`D-6`、`D-7`，寫在散文裡）、
   `2026-12-08_windows_invalid_filenames`（表格與散文都有）、
   以及 `2026-12-13` 這一份。
   **其餘 20 份的錯誤與 delta 沒有編號**，無法逐條被指到、被追蹤、被宣告關閉。

   > 第 3 點我第一次寫成「只有一份」，那是假的。原因是我拿**表格列**的樣式
   > （`| D-n |`）去數，而 `2026-09-22` 那份的編號寫在散文裡，整份被漏掉。
   > 這與下一節記的方法限制是同一個形狀，本輪一共發生三次。改用
   > `grep -o "\bD-[0-9]\+"` 逐份掃才量對。

## 未解的 delta

| 紀錄 | 位置 | 編號 delta | 編號錯誤 |
| --- | --- | --- | --- |
| `2026-09-22_two_uploaded_packages_intake` | `origin/main` | `D-1`、`D-2`、`D-3`、`D-6`、`D-7`（散文） | 無編號 |
| `2026-12-08_windows_invalid_filenames` | `origin/main` | `D-1`～`D-5` | `E-1`～`E-4` |
| `2026-12-08_windows_invalid_filenames` | PR #105 分支（**尚未合併**） | `D-1`～`D-7` | `E-1`～`E-18` |
| `2026-12-13_session_memory_index`（本輪） | 本分支 | `M-D-1`～`M-D-3` | `M-1`、`M-2` |

> **編號會撞名，而且已經撞了。** `2026-09-22` 的 `D-1` 與 `2026-12-08` 的 `D-1`
> 是**兩件完全不同的事**，只是剛好都叫 `D-1`。所以引用任何一條 delta 時
> **必須連紀錄檔名一起寫**，例如「`2026-12-08` 的 `D-4`」，不能只寫「`D-4`」。
> 本輪的紀錄為了避開這個問題，改用 `M-` 前綴。

`D-6`、`D-7` 在 PR 版本裡是**散文**，不是表格列（見下一節的方法限制）。
每一條 delta 的內容、為什麼驗不了、以及「能驗的條件是什麼」，
一律看那一份紀錄的第五節，本檔不複製——複製就會過期。

**PR #105 合併後，這張表要更新。** 不是改既有列，是**追加一列**並標明合併後的狀態。

## 維護規則

- **`append_only`。** 只追加列，不改既有列；既有列寫錯了，在它下面追加更正，
  原列保留。這是 `.mrliou/meta.json` 的 `history_policy`，不是本檔自己的規定。
- **每新增一輪 session 紀錄，就在上表加一列。** 漏加比寫錯嚴重——
  漏加的那一輪在下一輪等於不存在。
- **表格裡的任何值都不要手寫。** 用下一節那條指令重新產生，從輸出抄。
  這一條的由來見 `2026-12-08` 紀錄第八節：那一輪凡是手寫的計數都錯過至少一次，
  凡是從指令輸出抄的都沒錯。

## 這份索引是怎麼產生的（可重跑、可查證）

表格由這條指令產生，不是手打的：

```bash
python3 - <<'PY'
import glob,re
rows=[]
for f in sorted(glob.glob("docs/retrospective/*_session_record.md")):
    name=f.split("/")[-1]; t=open(f,encoding="utf-8").read()
    fm = t.split("---",2)[1] if t.startswith("---") else ""
    vs = (re.search(r"^verification_status:\s*(.+)$",fm,re.M) or [None,"**無 front matter**"])[1].strip()
    h  = re.search(r"^#\s+(.+)$",t,re.M)
    title = h.group(1).strip() if h else "(無 H1)"
    m = re.match(r"(\d{4}-\d{2}-\d{2})_",name)
    rows.append((m.group(1) if m else "（檔名無日期）", title, vs, name))
rows.sort(key=lambda r:(r[0],r[3]))
print("| 日期 | 主題（檔案的 H1） | verification_status | 檔案 |")
print("| --- | --- | --- | --- |")
for d,t,v,n in rows:
    print(f"| {d} | {t} | `{v}` | [`{n}`](./{n}) |")
PY
```

**這個方法有一個已知限制，寫在這裡而不是藏起來**：抽 delta 編號時我原本用
`\|\s*(D-\d+)\s*\|` 去掃**表格列**，於是 PR #105 版本裡以散文形式出現的
`D-6`、`D-7` 被漏數，第一次量出來的是「`D-1`～`D-5`」。
改用 `grep -c "D-6"` 直接數才看到。**同一個形狀在 `2026-12-08` 紀錄裡出現過三次：
指令量到的東西，不等於你要問的東西。** 所以上表的 delta 欄位是人工核對過的，
不是那條 regex 的輸出——這一點必須說明，否則下一個人會以為它也是自動產生的。
