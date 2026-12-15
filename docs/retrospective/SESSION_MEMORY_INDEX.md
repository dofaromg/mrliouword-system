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

> **上一段的「22 份」是錯的，依 `append_only` 原地保留。** 本檔自己加進去之後是 **23 份**
> （下表列出的就是 23 列）。寫的時候我用的是加入本輪紀錄**之前**的數字，
> 加完就過期了，由 CodeRabbit 在 PR #106 指出。這是本輪同一個形狀的第四次，
> 見 `2026-12-13` 紀錄第八節的列表。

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

### 上表第一列是錯的（原列保留，更正在此）

CodeRabbit 在 PR #106 指出，`2026-09-22_two_uploaded_packages_intake` 那一列寫錯了，
而且**它是我「更正 M-2」時寫下的**——也就是更正本身又錯了一次。實測：

- **那份紀錄自己的 delta 編號是 `1`～`5`**（第五節的表格列），不是 `D-n`。
- 我 grep 到的 `D-1`…`D-7` 是它**引用的另外兩個檔案**的編號：

| 包索引檔 | 它自己的 delta |
| --- | --- |
| [`registry/evidence/Mrliou_MRL_Backfill_20260921_v1.index.md`](../../registry/evidence/Mrliou_MRL_Backfill_20260921_v1.index.md) | `D-1`～`D-6` |
| [`registry/evidence/MRL_BridgeNeuralLink_API_Dispatch_v1.index.md`](../../registry/evidence/MRL_BridgeNeuralLink_API_Dispatch_v1.index.md) | `D-1`～`D-7` |

**所以 `D-1` 至少撞了三次**（兩個包索引各一個、`2026-12-08` 一個），
而且**連「`2026-09-22` 的 `D-1`」都還不夠精確**——那一輪收了兩個包。
正確的引用必須指到檔案：「`Mrliou_MRL_Backfill_20260921_v1.index.md` 的 `D-1`」。

### 沒有編號的 delta 在哪裡

上面那張表**只收有編號的**。但大多數紀錄的 delta 寫在第五節的表格裡、沒有編號，
照上表找會完全看不到它們——例如
[`2026-09-22_channel_single_writer_session_record.md`](./2026-09-22_channel_single_writer_session_record.md)
第五節就有三條未驗的 live 條件，上表一條都沒有。這一點由 CodeRabbit 在 PR #106 指出。

**本檔不複製那些內容**（複製就會過期，而且 82 列逐條轉抄一定會抄錯）。
改成指路：下表列出每份紀錄第五節有幾列，有列的就點進去讀。

| 紀錄 | 第五節 delta 列數 |
| --- | --- |
| [`2026-09-22_channel_single_writer_session_record.md`](./2026-09-22_channel_single_writer_session_record.md) | 6 |
| [`2026-09-22_cloudflare_origin_ca_and_build_session_record.md`](./2026-09-22_cloudflare_origin_ca_and_build_session_record.md) | 4 |
| [`2026-09-22_codeql_c_cpp_scope_session_record.md`](./2026-09-22_codeql_c_cpp_scope_session_record.md) | 4 |
| [`2026-09-22_two_uploaded_packages_intake_session_record.md`](./2026-09-22_two_uploaded_packages_intake_session_record.md) | 5 |
| [`2026-09-22_vendor_git_relocation_session_record.md`](./2026-09-22_vendor_git_relocation_session_record.md) | 4 |
| [`2026-09-23_channel_single_writer_recheck_session_record.md`](./2026-09-23_channel_single_writer_recheck_session_record.md) | 3 |
| [`2026-09-23_channel_uncertain_receipt_session_record.md`](./2026-09-23_channel_uncertain_receipt_session_record.md) | 0（散文或無） |
| [`2026-09-25_provenance_repair_session_record.md`](./2026-09-25_provenance_repair_session_record.md) | 3 |
| [`2026-09-26_misjudgment_rectification_session_record.md`](./2026-09-26_misjudgment_rectification_session_record.md) | 0（散文或無） |
| [`2026-09-27_extended_rectification_session_record.md`](./2026-09-27_extended_rectification_session_record.md) | 0（散文或無） |
| [`2026-09-29_cloudflare_secrets_wrong_deploy_session_record.md`](./2026-09-29_cloudflare_secrets_wrong_deploy_session_record.md) | 5 |
| [`2026-09-29_mrl_world_model_build_session_record.md`](./2026-09-29_mrl_world_model_build_session_record.md) | 5 |
| [`2026-10-02_mrliouhan_manus_domain_incident_session_record.md`](./2026-10-02_mrliouhan_manus_domain_incident_session_record.md) | 8 |
| [`2026-10-04_system_status_test_session_record.md`](./2026-10-04_system_status_test_session_record.md) | 4 |
| [`2026-10-05_MRL_codecov_migration_session_record.md`](./2026-10-05_MRL_codecov_migration_session_record.md) | 0（散文或無） |
| [`2026-10-05_provenance_ci_failure_session_record.md`](./2026-10-05_provenance_ci_failure_session_record.md) | 3 |
| [`2026-10-17_structure_indexer_grant_and_health_check_session_record.md`](./2026-10-17_structure_indexer_grant_and_health_check_session_record.md) | 3 |
| [`2026-12-05_pr99_systemab_defects_session_record.md`](./2026-12-05_pr99_systemab_defects_session_record.md) | 6 |
| [`2026-12-06_pr99_landed_via_closeout_session_record.md`](./2026-12-06_pr99_landed_via_closeout_session_record.md) | 3 |
| [`2026-12-06_systemab_six_defect_fixes_session_record.md`](./2026-12-06_systemab_six_defect_fixes_session_record.md) | 4 |
| [`2026-12-08_windows_invalid_filenames_session_record.md`](./2026-12-08_windows_invalid_filenames_session_record.md) | 5 |
| [`2026-12-13_session_memory_index_session_record.md`](./2026-12-13_session_memory_index_session_record.md) | 3 |
| [`MRL_PR87_Provenance_Closure_20260927_session_record.md`](./MRL_PR87_Provenance_Closure_20260927_session_record.md) | 4 |

合計 **82** 列（由下方指令算出，不是手數的）。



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

### 兩條補充指令（CodeRabbit 在 PR #106 指出原本缺這些）

**一、產生「每份紀錄第五節有幾列」那張表**（上面那張就是它的輸出）：

```bash
python3 - <<'PY'
import glob,re
rows=[];tot=0
for f in sorted(glob.glob("docs/retrospective/*_session_record.md")):
    n=f.split("/")[-1]; t=open(f,encoding="utf-8").read()
    m=re.search(r"^##\s*五[、.].*$",t,re.M)
    if not m: rows.append((n,"無第五節")); continue
    rest=t[m.end():]; nx=re.search(r"^##\s",rest,re.M); sec=rest[:nx.start()] if nx else rest
    rr=[l for l in sec.splitlines() if l.strip().startswith("|") and not re.match(r"^\|[\s\-|]+\|$",l.strip())]
    c=max(0,len(rr)-1); tot+=c
    rows.append((n,str(c) if c else "0（散文或無）"))
print("| 紀錄 | 第五節 delta 列數 |"); print("| --- | --- |")
for n,c in rows: print(f"| [`{n}`](./{n}) | {c} |")
print(f"\n合計 **{tot}** 列（由下方指令算出，不是手數的）。")
PY
```

**二、要在「未解的 delta」表追加一列時，用這條產生該列的內容**，
不要手打。它吃「檔案路徑」與「git rev」，印出那個版本裡所有可指認的編號：

```bash
# 用法：bash 這段，改掉 FILE 與 REV
FILE=docs/retrospective/2026-12-08_windows_invalid_filenames_session_record.md
REV=origin/main          # 或某個分支／commit
git show "$REV:$FILE" | grep -o '\b[EDM]-[0-9]\+\b' | sort -u -V | tr '\n' ' '; echo
```

**這條指令只給你編號，不給你那一列的判斷。** 編號是否屬於這份紀錄自己、
還是它引用的別的檔案（像 `2026-09-22` 那一輪就是後者），**必須點進去看**——
本檔上面那個「上表第一列是錯的」就是只看 grep 輸出、沒點進去造成的。

**追加而不是改：** 新的一列加在表格最後，舊列原樣留著。
若舊列是錯的，**不要刪掉它**，在表格下方加一段說明它錯在哪，
格式照本檔「上表第一列是錯的（原列保留，更正在此）」那一節。
