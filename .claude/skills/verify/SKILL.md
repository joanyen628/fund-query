---
name: verify
description: 修改爬蟲、設定、網頁或 workflow 之後、回報完成或開 PR 之前，用來驗證 fund-query 沒有被改壞。
---

# 驗證 fund-query

在專案根目錄依序執行，任何一步失敗就先修好再繼續。需要 Python 3.12 與 `pip install -r requirements.txt`；Windows 請用 Git Bash。

會寫檔的步驟都在暫存資料夾執行，不會動到專案裡的檔案。

## 1. 語法、規則測試、重建與驗證（一定要跑）

不抓基金網站，約 1 分鐘：

```bash
git fetch -q origin main
T=$(mktemp -d) && cp -R . "$T/p" && (
  cd "$T/p" &&
  python -m compileall -q blackrock_funds.py build_site.py check_site.py alert.py scripts &&
  python check_site.py --rules &&
  python build_site.py --publish-only &&
  python scripts/validate_data.py &&
  python scripts/test_alert.py
) && echo "通過，重建的網頁在 $T/p/docs"
```

最後要看到「通過」。會檢查 JSON 語法、必要欄位、網頁引用的檔案，以及總檔數不低於線上版本的 90%、沒有任何一家通路歸零。

## 2. 小規模實抓（改了抓取或解析才需要）

把 `kgi` 換成改到的那一家，代號見 `python blackrock_funds.py --help`。約 4 分鐘：

```bash
D=$(mktemp -d) && python blackrock_funds.py --banks kgi --no-dividend --no-auto-install --out "$D/out" --cache-dir "$D/cache"
```

核對輸出的「抓到」檔數，和 `data/last.json` 裡那一家相差不超過 10%。

被網站擋下就停，如實寫「實抓未完成」，不要加快、並行或換方式硬闖。

## 3. 看畫面（改了網頁才需要）

把路徑換成第 1 步最後顯示的資料夾：

```bash
python -m http.server 8765 --directory <重建的 docs 資料夾>
```

確認切換通路、搜尋、展開配息、右上角選單都正常，手機寬度沒有橫向捲動。本機看不到線上人數是正常的，統計服務只接受正式網址。

## 4. 確認沒有帶到產生檔

```bash
git status --short
```

不應該出現 `docs/` 或程式自動維護的 `data/` 檔案。

## 回報

用表格列出每一步：指令、結束代碼、結果；並寫出改前與改後的檔數。沒跑的步驟寫明「沒跑」與原因。
**不可以**為了通過而放寬門檻、跳過檢查或使用 ACCEPT。
