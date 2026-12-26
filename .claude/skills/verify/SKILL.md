---
name: verify
description: 修改爬蟲、設定、網頁或 workflow 之後、回報完成或開 PR 之前，用來驗證 fund-query 沒有被改壞。
---

# 驗證 fund-query

在專案根目錄依序執行，任何一步失敗就先修好再繼續。需要 Python 3.12 與 `pip install -r requirements.txt`。

## 1. 語法與規則測試（一定要跑，不連網）

```bash
python -m compileall -q blackrock_funds.py build_site.py check_site.py alert.py scripts
```

```bash
python check_site.py --rules
```

## 2. 重建網頁並驗證（一定要跑，不連網）

```bash
python build_site.py --publish-only
```

```bash
python scripts/validate_data.py
```

會檢查 JSON 語法、必要欄位、網頁引用的檔案，以及總檔數不低於線上版本的 90%、沒有任何一家通路歸零。結束代碼不是 0 就是沒通過，原因在 `validate_report.txt`。

## 3. 小規模實抓（改了抓取或解析才需要）

把 `kgi` 換成改到的那一家，代號見 `python blackrock_funds.py --help`。結果放在 `build/`，不會動到網站資料，約 4 分鐘：

```bash
python blackrock_funds.py --banks kgi --no-dividend --no-auto-install --out build/dry --cache-dir build/dry-cache
```

核對輸出的「抓到」檔數，和 `data/last.json` 裡那一家相差不超過 10%。


被網站擋下就停，如實寫「實抓未完成」，不要加快、並行或換方式硬闖。

## 4. 看畫面（改了網頁才需要）

```bash
python -m http.server 8765 --directory docs
```

確認切換通路、搜尋、展開配息、右上角選單都正常，手機寬度沒有橫向捲動。本機看不到線上人數是正常的，統計服務只接受正式網址。

## 5. 還原產生檔

```bash
git status --short
```

第 2 步會重寫產生檔，PR 不要帶進去。先看上面的清單，確認沒有自己要保留的 `data/` 修改（例如新的 `ctbc_search.json`），再還原：

```bash
git restore docs data
```

## 回報

列出每一步的結果、改前與改後的檔數。沒跑的步驟寫明「沒跑」與原因。
**不可以**為了通過而放寬門檻、跳過檢查或使用 ACCEPT。
