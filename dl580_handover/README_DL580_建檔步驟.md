# DL580 建檔存檔包（2026-12-08 Windows 禁用檔名這一輪）

> 擁有者 2026-12-08 裁定：**「完成即停止要連上 dl580 本地伺服器建檔存檔保存才算完成」。**
> 所以本輪**尚未完成**。這個資料夾是為那一步準備的交付包。

## 為什麼不是我直接存進去

寫這一包的 Claude session 跑在**雲端容器**裡，碰不到 DL580 的檔案系統。
實測過的存取狀況（不是推測）：

```
MRL-DL580 / ProgramData   → 在 Remote Control 清單裡，但不提供給雲端 session
MRL-DL580 / MRL_Mother    → 同上
可用資料夾                 → 0 個
```

兩個資料夾都回報 `not_available`。**原因不確定**，所以下面列的排除方向不保證
能讓雲端 session 用到它。已知的候選原因：該資料夾在家目錄下的隱藏目錄內、
那台機器的 Claude 需要更新到能提供該位置的版本、或該機器不允許雲端 session
執行指令。

**我沒有用沙盒結果冒充 DL580 的結果，也沒有假裝存檔已完成。**

## 兩條路，選一條

### 路線 A：在 DL580 上自己跑（不需要雲端連線）

1. 把這整個 `dl580_handover/` 資料夾複製到 DL580 上要存檔的位置
   （例如 `MRL_Mother` 底下）。
2. 在 DL580 上開終端機，`cd` 到該資料夾，跑：

   ```
   python verify_on_dl580.py
   ```

   省略 `--record` 時它會自己往上找倉庫正本
   `docs/retrospective/2026-12-08_windows_invalid_filenames_session_record.md`；
   找不到就記成 `not_attempted`，**不會亂猜**。要驗特定一份就明寫路徑：

   ```
   python verify_on_dl580.py --record <你存檔的那一份紀錄>
   ```

   離線的話加 `--no-clone`（clone 測試會被記成 `not_attempted`，不會記成失敗）。

   > **但 `--no-clone` 的收據關不掉 D-4。** 它只記 `not_attempted`，
   > 而「沒執行」不是「已驗證」。要關 D-4 必須**不加 `--no-clone`** 跑一次。
   > 腳本的結尾訊息與收據都會依實測結果直說 D-4 是已關閉還是仍未解決，
   > 不會因為產出了收據就宣稱關掉。

3. 它會產生兩個收據檔（**只新增，不改也不刪任何既有檔案**）：

   ```
   dl580_receipt_<時間戳>.json    機器可讀，含每一步的原始輸出
   dl580_receipt_<時間戳>.md      人可讀，可直接貼進 session 紀錄
   ```

4. 把 `.md` 的內容交回來。**那份收據一存進 DL580，建檔存檔這一步就成立了**，
   而且它同時關掉紀錄裡兩條驗不了的 delta（見下一節）。

### 路線 B：讓雲端 session 直接寫進 DL580

需要那台機器把資料夾提供給雲端 session。設定位置在 **DL580 上的 Claude 桌面版：
設定 → Claude Code → Remote Control**。能提供之後我就能附掛並直接寫檔。
**但如上所述，`not_available` 的原因不確定，調整後仍可能無法從雲端 session 使用。**

也可以直接在 DL580 上開一個跑在那台機器的 session（Claude 桌面版，或在要工作的
資料夾裡跑 `claude remote-control`），由它接手這一步。

## 這一步會順便關掉兩條 delta

session 紀錄第五節有四條驗不了的 delta，其中兩條**只需要在 DL580 上跑一次**：

| delta | 命題 | 這支腳本量什麼 |
| --- | --- | --- |
| **D-2** | DL580 的 platform 是 `win32` | `sys.platform`、`platform.platform` 等實際值 |
| **D-4** | 改名後 `git clone` 在 DL580 上會成功 | 三組實跑：改名後含 checkout、改名前含 checkout、改名前 `--no-checkout` |

另兩條**這支腳本不碰**，照實記成未處理：

| delta | 為什麼不碰 |
| --- | --- |
| **D-3** | 需要投影端 Windows CI 的 job log |
| **D-7** | 需要 `Mrliou/mrliouword-system` 的存取權，不在本 session 範圍 |

三組 clone 測試的預期結果（**預期不等於結果，請看實測**）：

```
改名後 + checkout        應成功      ← 這才是 D-4 要的
改名前 + checkout        應失敗      ← 歷史不改寫的代價，壞檔名永遠留在舊 commit
改名前 + --no-checkout   應成功      ← clone 不建工作樹就不受檔名限制
```

**上面第三行是 `4accc79` 的原文，依擁有者裁定「文件內容也要只增不改」原地保留、連前綴都不加。**
我在 `8ad90ac` 把它**直接覆寫**成另一句——那是錯的，錯在覆寫這件事本身。
CodeRabbit 在對 `0b46e84` 的 review 指出，實測 `git diff --numstat 4accc79 HEAD`
對本檔得 **21 插入、2 刪除**，所以那一次確實不是只增。更正的句子追加在這裡：

`8ad90ac` 當時覆寫上去的那一行，逐字如下（它本身沒說錯，錯的是覆寫）：

```
改名前 + --no-checkout   應成功      ← 且刻意不跑 checkout，證明不建工作樹就不受檔名限制
```

本輪再追加一句更準的：**擋住的是 checkout，不是「每一種 clone」。**

**D-4 要關閉的條件，只有一個**：第一組（改名後 + checkout）實際跑到 checkout
且回傳 0。其餘情形都不算：

| 實測 outcome | D-4 |
| --- | --- |
| `checkout_succeeded` | **關閉**（並附工作樹掃描：走了幾檔、幾個禁用字元檔名） |
| `checkout_failed` | **關閉，但結論是否定的**——改名後仍簽不出來 |
| `clone_failed` / `fetch_failed` | **仍未解決**——根本沒走到 checkout，不能據此判定 |
| 未執行（`--no-clone`） | **仍未解決**——要重跑一次，不加 `--no-clone` |

**上面那句「只有一個」與表格第二列自相矛盾**，原文依 append_only 保留，更正追加如下。
CodeRabbit 在對 `0b46e84` 的 review 指出：同一份文件裡「只有 `checkout_succeeded`
才算關閉」與「`checkout_failed` 也算關閉」不可能同時成立，而腳本採的是後者。
矛盾的根源是我把**兩件事**寫成一句「關閉」：

| 兩件不同的事 | 由什麼決定 |
| --- | --- |
| **D-4 的驗證完成了沒有** | checkout 有沒有**實際跑完**（回傳一個數字，不是 `None`） |
| **改名後 clone 成不成功** | 那個數字是不是 0 |

照這個區分重排，表格應是（腳本 `delta_status()` 已依此實作並實測）：

| 實測 outcome | D-4 驗證 | 結論 |
| --- | --- | --- |
| `checkout_succeeded` | 已完成 | **肯定**——改名後簽得出來（附工作樹掃描） |
| `checkout_failed` | 已完成 | **否定**——checkout 跑完但回傳非 0 |
| `checkout_unavailable` | **未完成** | 無——timeout／指令不存在（`returncode=None`），**量不到不是失敗** |
| `clone_failed` / `fetch_failed` | **未完成** | 無——沒走到 checkout |
| 未執行（`--no-clone`） | **未完成** | 無——要重跑一次，不加 `--no-clone` |

`checkout_unavailable` 這個 outcome 是這一輪新增的：原本 timeout 會被記成
`checkout_failed`，於是 D-4 會拿到一個**沒有依據的否定結論**。同樣是 CodeRabbit 指出的。

**暫存 clone 一律保留，腳本不刪任何東西。** 規章的刪除限制明確涵蓋
「暫存檔、測試副本」，所以三個暫存 clone 的路徑會寫進收據，由你決定何時清。

第三組是 CodeRabbit 指出、我確認成立的那一則：**檔名限制擋的是 checkout，
不是「每一種 clone」**。紀錄裡原本寫得太絕對，待修清單第 1 項就是它。

## 包裡有什麼

| 檔案 | 說明 |
| --- | --- |
| `README_DL580_建檔步驟.md` | 本檔 |
| `verify_on_dl580.py` | 在 DL580 上跑的量測腳本。只新增檔案，不刪不改 |
| `MANIFEST.json` | 本輪的 commit 鏈、PR、雜湊、以及每個數字是哪條指令量到的 |

**紀錄本身不收進這個資料夾。** 正本是倉庫裡的
`docs/retrospective/2026-12-08_windows_invalid_filenames_session_record.md`，
腳本會自動往上找它並比對 sha256。

為什麼不放副本：這份紀錄依 `append_only` 還在持續被追加，放一份副本進倉庫，
它馬上就會過期，而**過期的副本依規章又不准刪**（「不允許刪除任何歷史」）。
所以倉庫裡只留一份正本。寄給擁有者的那個 zip 裡有一份當時的副本，供離線存檔用。

## 雜湊是綁 commit 的，不相符不等於壞了

腳本裡釘的 `RECORD_SHA256` 對應**某一個 commit** 的那一版（見
`RECORD_PINNED_AT`）。因為紀錄還在被追加，你手上版本不同時雜湊就會不同，
**那不是檔案壞了**。要比別的版本：

```
python verify_on_dl580.py --record <路徑> --record-sha <你要比的雜湊>
```

收據會把「預期雜湊釘在哪個 commit」一起寫出來，所以日後查得了證。

## 這一包在沙盒裡驗過什麼

`verify_on_dl580.py` 在雲端容器跑過完整一輪，確認三組 clone 測試與雜湊比對
都能正常執行（不是只有 `--no-clone`）。**那次是 Linux 的結果，不是 DL580 的結果**，
所以沒有寫進任何收據，也沒有進倉庫。它只證明一件事：**這支腳本不會在你機器上才第一次壞掉。**

> **上面那句話是錯的，依 append_only 原地保留，更正如下。**
> 2026-12-12 擁有者在 DL580 上跑這一包，**第一次就壞了**，而且壞在我完全沒想到的地方：
> 倉庫根目錄的 `.gitattributes` 對 18 種副檔名設了 `filter=lfs`，那台機器沒裝 git-lfs，
> 於是 `git clone` 的 checkout 整個中止（`git-lfs: command not found` →
> `Clone succeeded, but checkout failed`），資料夾裡只有 `.git`，腳本根本不存在。
> 沙盒實測有 `git-lfs/3.4.1`，所以同一條路徑在沙盒**永遠**不會壞——
> 沙盒跟 DL580 的差別（裝了什麼工具）恰恰就是會讓它第一次壞掉的東西。
> 正確的說法只能是：**沙盒跑得過，只證明沙盒跑得過。** 見紀錄 E-17。

## git-lfs 沒裝也能跑（本包已處理）

腳本內部那三次 clone 現在一律帶著這組參數：

```
-c filter.lfs.smudge=cat -c filter.lfs.clean=cat -c filter.lfs.process= -c filter.lfs.required=false
```

LFS 檔會以**指標文字**簽出（內容不是真的二進位檔），工作樹照建、檔名照測，
所以**三組測試問的只剩檔名這一件事**——這正是 D-4 要問的。
這台機器有沒有裝 git-lfs，另外量成收據裡的 `lfs_probe`（`git lfs version` 的原始輸出），
**不混進 D-4 的判定**。

你**自己** clone 這個倉庫時也要帶同一組參數，否則 checkout 一樣會中止：

```powershell
git -c filter.lfs.smudge=cat -c filter.lfs.process= -c filter.lfs.required=false `
    clone --depth 1 -b <分支> https://github.com/dofaromg/mrliouword-system.git <資料夾>
```

要讓一般的 clone 也能用，就得在 DL580 上裝 Git LFS（https://git-lfs.com）——
那是改動你的機器，由你決定，本包不要求。

沙盒那次量到的（僅作為控制組，證明測試有鑑別力）：

```
sys.platform = linux
改名後 + checkout       → checkout_succeeded，工作樹走 970 檔、0 個禁用字元檔名
改名前 + checkout       → checkout_succeeded，工作樹裡有 2 個禁用字元檔名
                          （Linux 放得下這種檔名，Windows 放不下——
                           所以這一組只有在 Windows 上跑才有意義）
改名前 + --no-checkout  → checkout_succeeded
紀錄檔 sha256 比對      → 相符
```

**上面第三組那一行是 `4accc79` 的原文，原地保留。** 它量到的是 `checkout_succeeded`，
因為當時腳本在 `--no-checkout` 情境下仍然跑了 `git checkout`（那就是 E-8 的 Major）。
它是一次真實的量測，量到的是一支壞掉的腳本——所以保留，不是抹掉。

修好之後（`8ad90ac`）我覆寫成下面這兩行，逐字保留：

```
改名前 + --no-checkout  → clone_no_checkout_succeeded，工作樹只有 .git、
                          git ls-files 列出 0 檔（實測，證明真的沒簽出）
```

**覆寫是錯的，而且那句證據也不夠**：
CodeRabbit 在對 `0b46e84` 的 review 指出 `git ls-files` 列的是 **index**，不是工作樹，
未追蹤檔案不會出現在裡面，指令失敗也會給空輸出。本輪實測追加如下（Linux 沙盒，
跑的是本次修正後、尚未提交的工作樹；commit 見本檔所在 PR 的提交鏈），
index 與工作樹**分開記**：

```
改名前 + --no-checkout  → clone_no_checkout_succeeded
  index_listing_status  = listed（先確認 git ls-files 回傳 0，才算這個數）
  index_files_listed    = 0
  worktree_walk         = {"files_walked": 0, "dirs_walked": 0,
                           "top_level_names": [".git"], "status": "walked"}
```

`worktree_walk` 是**實際走訪目錄**的結果，才是「沒簽出」的證據：
最上層只有 `.git`，`.git` 以外 0 檔 0 目錄。`git ls-files` 失敗或 timeout 時，
現在記 `index_files_listed: null` 與 `index_listing_status: "not_available"`，
**不再記成 0**——量不到不是量到 0。
