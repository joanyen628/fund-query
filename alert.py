"""更新異常時自動開 GitHub Issue，恢復後自動關閉。由「更新基金資料」最後一步執行，不需要手動跑。

兩個專案（fund-query、fund-portfolio）各有一份相同的檔案，要改請兩邊一起改。

用法一：python alert.py <這次工作的結果 success/failure>
- 工作失敗：標題 [爬蟲異常]，附失敗的步驟、驗證沒過的原因與重跑連結
- 工作成功但 data/health.json 有異常或提醒：列出哪裡、發生什麼、怎麼處理
- 全部正常：關閉先前的 Issue
用法二：python alert.py --watch
- 由「互相監看」每天執行：讀另一個網站的 health.json，打不開或太久沒更新就在本專案開 Issue
  （對方的排程整個停掉時，對方自己不會發通知，所以要由這邊看）
用法三：python alert.py --retry
- 由「互相監看」每天執行：還有 [爬蟲異常] 就自動重跑一次更新，同一次異常最多 RETRY_LIMIT 次
同一種狀況同一時間只有一張 Issue；內容有變才留言，不會每次更新都寄信。
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ALERT, NOTE = "[爬蟲異常]", "[資料提醒]"  # Issue 標題開頭；後面接日期
WATCH_TITLE = "另一個網站很久沒更新，需要處理"
RETRY_LIMIT = 2  # 同一次異常最多自動重跑幾次；多半是暫時性問題，一直失敗代表要人處理，不要一直打擾對方網站
TAIPEI = timezone(timedelta(hours=8))
ROOT = Path(__file__).resolve().parent


def gh(*args, check=True):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(f"gh {args[0]} {args[1]} 失敗：{r.stderr.strip()}")
    return r.stdout.strip()


def failed_steps(repo):
    """這次執行中失敗的步驟名稱；查不到就空白。"""
    out = gh("api", f"repos/{repo}/actions/runs/{os.environ['GITHUB_RUN_ID']}/jobs", "--jq", '.jobs[].steps[] | select(.conclusion == "failure") | .name', check=False)
    return out if not out.startswith("{") else ""


def body(status, health, run_url, steps="", report=""):
    """回傳 Issue 內容；一切正常時回傳空字串。steps：失敗的步驟；report：驗證沒過的原因。"""
    rerun = run_url.split("/runs/")[0] + "/workflows/update.yml"
    problems, notes = health.get("problems", []), health.get("notes", [])
    lines = []
    if status != "success":
        lines += ["## 這次更新沒有完成", "", "網站維持上一版，沒有被改動。",
                  *[f"- 失敗的步驟：`{x}`" for x in steps.splitlines()], *[f"- 原因：{x}" for x in report.splitlines()], "",
                  "請對照 README「異常處理手冊」裡這個步驟的處理方式。", ""]
    else:
        for title, items in (("異常（網頁沿用上一版資料）", problems), ("提醒（不影響其他資料）", notes)):
            if items:
                lines += [f"## {title}", ""] + [f"- **{x['name']}**：{x['why']}\n  - 處理：{x['fix']}" for x in items] + [""]
    if status != "success" or problems:
        lines += [f"系統會在每天中午前後自動重跑，最多 {RETRY_LIMIT} 次；還是沒有恢復，才需要處理。", ""]
    return "\n".join(lines) + f"\n[重跑一次]({rerun})（按 Run workflow）。恢復正常後，這張 Issue 會自動關閉。\n\n[這次的執行紀錄]({run_url})" if lines else ""


def watch(peer, get=None, now=None, wait=20):
    """檢查另一個網站，回傳 Issue 內容；正常時回傳空字串。內容不寫「幾天」，避免每天都留言。"""
    get = get or (lambda url: urllib.request.urlopen(url, timeout=30).read())
    now = now or datetime.now(timezone(timedelta(hours=8)))
    why = f"{peer} 打不開，或缺少 health.json。"
    for i in range(3):
        try:
            h = json.loads(get(peer.rstrip("/") + "/health.json"))
            day = datetime.fromisoformat(h["checked"][:10]).replace(tzinfo=now.tzinfo)
            if (now - day).days < h["max_age_days"]:
                return ""
            why = f"{peer} 從 {h['checked'][:10]} 之後就沒有更新，可能是排程停了。"
            break
        except Exception as e:  # 連不上、找不到檔案、內容不對
            print(f"第 {i + 1} 次讀取失敗：{e}")
            time.sleep(wait if i < 2 else 0)
    return "\n".join(["## 另一個網站沒有正常更新", "", why, "", "處理方式：", "",
                      "1. 打開**那個專案**的 Actions 分頁，點「更新基金資料」。看到黃色的「This scheduled workflow is disabled」就按 **Enable workflow**。",
                      "2. 按 **Run workflow** 手動跑一次。",
                      "3. 專案搬家、網址變了的話，改本專案設定檔裡另一個網站的網址（fund-query 是 `sources.yaml` 的 `portfolio_url`，fund-portfolio 是 `config.py` 的 `QUERY_URL`）。",
                      "", "恢復正常後，這張 Issue 會自動關閉。"])


def retry(repo):
    """還有未解決的 [爬蟲異常] 就觸發一次「更新基金資料」。次數從 Issue 標題的日期（這次異常開始那天）算起，只算自動觸發的。"""
    found = [x for x in json.loads(gh("issue", "list", "-R", repo, "--state", "open", "--limit", "100", "--json", "title,createdAt")) if x["title"].startswith(ALERT)]
    if not found:
        return print("沒有異常，不需要重跑")
    day = re.search(r"\d{4}-\d\d-\d\d", found[0]["title"])
    since = datetime.fromisoformat(day[0] if day else found[0]["createdAt"][:10]).replace(tzinfo=TAIPEI)
    out = gh("api", f"repos/{repo}/actions/workflows/update.yml/runs?per_page=100", "--jq", ".workflow_runs[] | {created_at, status, event, actor: .actor.login} | tojson")
    runs = [json.loads(x) for x in out.splitlines()]
    if any(x["status"] != "completed" for x in runs):
        return print("更新正在執行，這次不重跑")
    n = sum(x["event"] == "workflow_dispatch" and x["actor"] == "github-actions[bot]"
            and datetime.fromisoformat(x["created_at"].replace("Z", "+00:00")) >= since for x in runs)
    if n >= RETRY_LIMIT:
        return print(f"::warning::已自動重跑 {n} 次仍未恢復，請照 README「異常處理手冊」處理")
    gh("workflow", "run", "update.yml", "-R", repo, "--ref", "main")
    print(f"已觸發自動重跑（第 {n + 1} 次，最多 {RETRY_LIMIT} 次）")


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    if sys.argv[1] == "--retry":
        return retry(repo)
    run_url = f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{repo}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    if sys.argv[1] == "--watch":
        peer = json.loads((ROOT / "docs" / "health.json").read_text("utf-8")).get("peer")
        return sync(repo, run_url, (WATCH_TITLE,), WATCH_TITLE, watch(peer) if peer else "")
    path = ROOT / "data" / "health.json"
    status, health, report = sys.argv[1], json.loads(path.read_text("utf-8")) if path.exists() else {}, ROOT / "validate_report.txt"
    failed = status != "success"
    text = body(status, health, run_url, failed_steps(repo) if failed else "", report.read_text("utf-8") if failed and report.exists() else "")
    day = f"{datetime.now(timezone(timedelta(hours=8))):%Y-%m-%d}"
    title = f"{ALERT} {day} 資料更新異常，需要處理" if failed or health.get("problems") else f"{NOTE} {day} 有項目需要人工確認"
    sync(repo, run_url, (ALERT, NOTE), title, text)


def sync(repo, run_url, marks, title, text):
    """text 有內容：開單或更新；空白：關閉先前的單。marks：同類 Issue 的標題開頭。"""
    found = [x for x in json.loads(gh("issue", "list", "-R", repo, "--state", "open", "--limit", "100", "--json", "number,title,body")) if x["title"].startswith(marks)]
    if not text:
        for x in found:
            gh("issue", "close", str(x["number"]), "-R", repo, "--comment", f"已恢復正常（[這次更新]({run_url})）。")
        print(f"正常{'，已關閉 Issue' if found else ''}")
    elif not found:
        url = gh("issue", "create", "-R", repo, "--title", title, "--body", text)
        gh("issue", "edit", url, "--add-assignee", repo.split("/")[0], check=False)  # 指派給擁有者會寄信；組織帳號不能指派，略過
        print(f"::warning::已開 Issue：{url}")
    else:
        n, strip = str(found[0]["number"]), lambda s: s.replace("\r", "").split("actions/runs/")[0].strip()
        if strip(found[0]["body"]) != strip(text):
            old = found[0]["title"]
            keep = next(m for m in marks if old.startswith(m)) == next(m for m in marks if title.startswith(m))  # 同類就保留最初發生的日期
            gh("issue", "edit", n, "-R", repo, "--title", old if keep else title, "--body", text)
            gh("issue", "comment", n, "-R", repo, "--body", f"狀況有變，內容已更新（[這次更新]({run_url})）。")
        print(f"::warning::Issue #{n} 仍未解決")


if __name__ == "__main__":
    main()
