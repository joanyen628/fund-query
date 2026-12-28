# 貝萊德基金通路查詢

網站：https://toooooooommyccccc05.github.io/fund-query/

依銀行與證券通路查詢基金名稱、年化配息率、風險等級與下單代碼。資料整理自 12 家通路與 MoneyDJ 的公開頁面，每週一至週五早上自動更新。

非貝萊德或各銀行、證券的官方網站，不構成投資建議；下單前請以各通路公告為準。

## 複製到自己的專案使用

任何人都可以複製一份，用自己的 GitHub 帳號更新與維護，不需要伺服器或金鑰。複製後兩份各自獨立，互不影響。
只想查資料的話，直接開上面的網站就好，不必複製。

`fund-query` 與 `fund-portfolio` 會互相連結、互相監看，建議**兩個都複製**，並把第 1～2 步在兩個專案都做完，再做第 3 步。

### 1. 複製專案

登入 GitHub，在專案頁右上角按 **Fork**，Owner 選自己，**專案名稱不要改**，按 **Create fork**。另一個專案：[fund-portfolio](https://github.com/toooooooommyccccc05/fund-portfolio)。

之後的步驟都在**自己帳號底下的專案**操作。

### 2. 打開功能

複製來的專案，下列功能預設是關閉的：

1. **自動執行：** **Actions** → 按 **I understand my workflows, go ahead and enable them**。
2. **排程：** 在 Actions 左邊分別點「**更新基金資料**」與「**互相監看**」，看到 **Enable workflow** 就按下去。
3. **異常通知：** **Settings → General → Features** → 勾選 **Issues**。
4. **網站：** **Settings → Pages** → Source 選 **GitHub Actions**。
5. **通知信：** 專案右上角按 **Watch → All Activity**，才會收到 Issue 的通知信。

### 3. 改成自己的網址

用 GitHub 網頁打開 [`sources.yaml`](sources.yaml)，按鉛筆編輯開頭的 `site`，改完按 **Commit changes** 存到 `main`。`你的帳號` 換成自己的 GitHub 帳號：

```yaml
  url: https://你的帳號.github.io/fund-query/
  portfolio_url: https://你的帳號.github.io/fund-portfolio/
  counter_url: ""
```

`counter_url` 是人數統計，留空就是關閉，不影響查詢。想要自己的統計，見[維護說明](維護說明.md)「人數統計」。

`README.md` 開頭的網站連結也改成自己的。

### 4. 第一次更新

1. 到 **Actions**，等「快速發布」出現綠色勾勾。
2. 點「**更新基金資料**」→ **Run workflow** → 選項保持預設，再按綠色的 **Run workflow**，約 30～50 分鐘。
3. 打開 `https://你的帳號.github.io/fund-query/`，確認徽章是綠色，而且右上角選單連到的是自己的網站。
4. 編輯 `.github/workflows/update.yml`，把 `cron` 的分鐘改一下再存檔（例如 17 改 18）。GitHub 只會把排程失敗的信寄給**最後修改排程的人**。

| 遇到的狀況 | 怎麼處理 |
|---|---|
| 網站顯示 404，或 `deploy-pages` 失敗 | 第 2 步的 Pages 還沒開。開好後到 Actions 手動跑一次「快速發布」 |
| 選單還是連到原本的網站 | 第 3 步沒有存到 `main`，或「快速發布」還沒跑完 |
| 專案頁出現 **Sync fork** | 只有想拿原專案的新版程式時才按。**不要選 Discard commits**，會把自己的設定與資料蓋掉 |

## 異常處理手冊

**平常不需要做任何事。** 有異常時會自動開一張 GitHub Issue，寫明哪一家、發生什麼、怎麼處理；恢復後自動關閉。
標題 `[爬蟲異常]` 要處理，`[資料提醒]` 有空再看。
網頁右上方的徽章也看得到：🟢 資料正常、🟡 部分沿用舊資料、🔴 已經好幾天沒更新。

**資料抓錯時不會蓋掉舊資料。** 出問題的那一家沿用上一版，其他家照常更新，所以不必急著處理。

**兩個網站會互相監看。** 其中一個的排程整個停掉時，它自己不會發通知，所以由另一個網站開 Issue「另一個網站很久沒更新，需要處理」。

**會自動重跑。** 有 `[爬蟲異常]` 時，每天中午前後自動重跑一次，同一次異常最多 2 次。暫時性的問題通常會自己恢復，Issue 也會自動關閉；2 次後還沒恢復，再照下面處理。不使用 AI，沒有費用。

### 第一步：重跑一次

多數問題是對方網站當下不穩，重跑就好：

1. 打開本專案的 **Actions** 分頁
2. 左邊點「**更新基金資料**」
3. 右邊按 **Run workflow** → 再按綠色的 **Run workflow**
4. 約 30～50 分鐘後，看 Issue 有沒有自動關閉

### 第二步：看到什麼、改哪裡

| Issue 或紀錄寫的 | 代表什麼 | 怎麼處理 |
|---|---|---|
| 檔數由 X 變成 Y | 對方下架很多基金，或只抓到一部分 | 到該通路網站數一下。**真的變少**：Run workflow 時在「放行」選那一家。**沒有變少**：查詢方式改了，看下一列 |
| 檔數逐漸減少 | 每次少一點，90 天內累計少超過 10% | 同上一列：真的變少就放行（之後重新起算），沒有就查查詢方式 |
| 清單沒有抓齊：網站寫 X 檔，只讀到 Y 檔 | 國泰翻頁漏抓 | 重跑一次。連續 3 天都這樣，代表清單格式改了，見第三步 `run_cathay` |
| 沒有抓到任何基金／抓取失敗 | 網站換網址，或查詢條件的代碼改了 | 改 [`sources.yaml`](sources.yaml) 裡那一家的網址或代碼 |
| 台新：清單找不到「申購」按鈕 | 台新只列有「申購」按鈕的基金，按鈕的寫法改了 | 打開台新基金搜尋頁看按鈕是否還在，再改 `run_taishin` 裡的 `Gen_ProductBuy` |
| 風險等級空白或無法辨識（例如「XX」） | 對方改了風險等級的寫法 | 在 `sources.yaml` 的 `risk_levels` 加上「XX」與深淺數字；如果是「未提供」，代表頁面改版，見第三步 |
| 風險等級同時改變 | 對方大幅調整，或網站回傳錯誤 | 到網站抽查 3 檔。確實調整了，就在 Run workflow 時放行 |
| MoneyDJ 配息率：X 檔沒有取得 | 被限流，或配息頁改版 | 先隔天再看；連續 3 天就是改版，見第三步 |
| MoneyDJ 主檔 | 彰銀的查詢網站異常 | 已自動改用上次的主檔。連續一週就檢查 `sources.yaml` 的「彰銀」 |
| 基金未顯示：無法判斷幣別 | 出現新幣別 | 加進 `sources.yaml` 的 `currencies` |
| 新的基金系列 | 分類表沒有這檔 | 加進 `sources.yaml` 的 `assets` |
| 中國信託：風險屬性待確認／可能已下架 | 中信不開放自動化程式，要由人擷取 | 照[維護說明](維護說明.md)「更新中信清單」，約 5 分鐘 |
| 中國信託：風險屬性已超過 90 天 | 人工清單該更新了 | 同上，照維護說明做一次，日期就會更新 |
| MoneyDJ 配息：基準日停在某一天 | 超過 45 天沒有新的配息資料 | 打開 Issue 裡的連結。頁面有新配息代表讀取方式壞了，見第三步 `moneydj_dividend`；頁面也沒有就再等 |
| 另一個網站很久沒更新 | 兩個網站每天互相監看；對方的排程停了，或網站打不開 | 到**對方**專案的 Actions →「更新基金資料」。看到 disabled 就按 **Enable workflow**，再按 Run workflow |
| 這次更新沒有完成 | 程式中途停止，網站維持原樣 | 點 Issue 裡的執行紀錄，看第一個紅色 ✗ 的步驟，對照下表 |

| 紅色 ✗ 的步驟 | 怎麼處理 |
|---|---|
| `pip install`、`playwright install` | 多半是下載當下失敗，重跑即可。一直失敗：把 `requirements.txt` 的版本換成較新的 |
| `check_site.py --rules` | 有人改壞程式或 `sources.yaml`（常見是縮排或少了引號）。到檔案的 History 還原上一版 |
| `build_site.py` | 看最後幾行的錯誤訊息，見第三步 |
| `validate_data.py` | 發布前最後把關沒過，Issue 的「原因」會寫哪一家、哪個欄位。檔數真的變少才在 Run workflow 時放行 |
| `存回資料`、`deploy-pages` | GitHub 暫時異常，重跑即可 |

### 第三步：網站真的改版，需要改程式

每一家在 `blackrock_funds.py` 都有獨立的函式，互不影響：

| 通路 | 函式 | 資料型態 |
|---|---|---|
| 彰銀（也是共用主檔）、元大銀行 | `run_master_and_chb`、`run_yuanta` | JSON 清單＋明細頁 |
| 國泰、北富 | `run_cathay`、`run_fubon` | 清單直接有風險等級；只有新基金才讀明細頁 |
| 台新、玉山 | `run_taishin`、`run_esun` | 網頁清單 |
| 中信 | `run_ctbc` | 人工清單＋逐號偵測新基金 |
| 凱基、永豐、群益、富邦證券 | `run_kgi`、`run_sino`、`run_capital`、`run_fbs` | MoneyDJ 代管頁面 |
| 元大證券 | `run_yuantasec` | 瀏覽器操作查詢頁 |
| 配息 | `moneydj_dividend` | MoneyDJ 配息頁表格 |

可以把 Issue 內容、該函式與網站網址交給工程師或 AI 工具處理；AI 工具請先讀 [CLAUDE.md](CLAUDE.md)。想在 GitHub 上直接請 Claude 修，見 [選配設定](.github/workflows/claude-auto-fix.yml.example)。改完上傳後，`check_site.py --rules` 會先測試，不通過不會發布。

### 要退回上一版時

多數情況不需要退回，壞資料會自動擋下。只有「錯的內容已經上線」才用得到。

**改程式後壞掉（最常見）：** 到 **Pull requests → Closed**，打開那一張 PR，按最下面的 **Revert**，再合併它產生的新 PR。

**資料錯了：**

1. 到 **Actions → 更新基金資料**，按右上角 **⋯ → Disable workflow**，避免又被自動更新蓋掉。
2. 打開專案的 `data` 資料夾，按 **History**，找到最後一次正常的那筆，複製它的編號（例如 `a1b2c3d`）。
3. 在電腦上的專案資料夾執行，把 `a1b2c3d` 換成剛才的編號：

```bash
git pull && git restore --source=a1b2c3d --staged --worktree data docs && git commit -m "退回上一版資料" && git push
```

4. 上傳後到 **Actions → 快速發布 → Run workflow** 按一次，約 1 分鐘後網站就會退回。
如果中信清單 `ctbc_search.json` 是在那之後才更新的，也會一起退回，要再上傳一次。
5. 問題修好後，回到第 1 步的位置按 **Enable workflow**。忘了開的話，網站會停在舊資料。

不熟指令的話，把這一段和編號交給工程師或 AI 工具處理。

## 使用統計

[使用統計頁](https://toooooooommyccccc05.github.io/fund-query/stats.html)列出兩個網站的人數、人次、使用時段、各通路與基金的點擊次數，右上角選單也能進入。網址公開，知道的人都看得到。
統計頁或網頁上方的人數不見了，代表 Cloudflare 的統計服務異常，**不影響查詢功能**；處理方式見[維護說明](維護說明.md)「人數統計」。

## 常改的設定

| 想改什麼 | 改哪裡 |
|---|---|
| 網址、公司代碼、資產分類、排列順序、幣別、檢查門檻 | [`sources.yaml`](sources.yaml)，每項都有中文說明 |
| 更新時間 | `.github/workflows/update.yml` 的 `cron`（UTC，台灣時間減 8 小時） |
| 套件版本 | `requirements.txt` |

改完 `sources.yaml` 上傳後，約 1 分鐘會自動重建網頁；改了網址或代碼，要再手動跑一次「更新基金資料」。

## 保護機制

- **逐家檢查：** 檔數少超過 10%、必要欄位空白、風險等級無法辨識或大量改變，就只保留那一家的上一版。
- **防止慢慢變少：** 檔數也跟 90 天內的最高值比。
- **防止漏抓一頁：** 國泰核對網站寫的總檔數；台新、玉山、元大證券遇到空頁會重試，連續 3 次都空才算抓完。
- **配息率逐檔檢查：** 空白、日期倒退、未來日期或超過 40%，就沿用該檔上次的資料。
- **發布前總檢查：** `scripts/validate_data.py` 確認檔案完整、總檔數不低於線上版本的 90%、沒有任何一家歸零；不通過就不發布，網站維持原樣。
- **改程式先開 PR：** 「檢查 PR」會自動測試，通過再合併。
- **已核對的代號會記住：** `data/moneydj_map.json`、`data/yuantasec_known.json`、`data/ctbc_state.json`，程式自動維護。
- **版本全部鎖定：** 套件、Python 3.12、Ubuntu 24.04。

其他說明（中信清單、檔案用途、原則）見[維護說明](維護說明.md)。
