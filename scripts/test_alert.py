"""測試 alert.py 的自動重跑：該重跑才重跑、不會超過上限。不連網路，也不會真的觸發更新。"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import alert


def run(title, runs):
    """用假的 GitHub 回應執行一次，回傳有沒有觸發更新。"""
    calls = []

    def fake(*args, check=True):
        calls.append(args)
        if args[:2] == ("issue", "list"):
            return json.dumps([{"title": title, "createdAt": "2026-12-01T00:00:00Z"}] if title else [])
        return "\n".join(json.dumps(x) for x in runs) if args[0] == "api" else ""

    alert.gh, real = fake, alert.gh
    try:
        alert.retry("me/repo")
    finally:
        alert.gh = real
    return any(c[:3] == ("workflow", "run", "update.yml") for c in calls)


def one(at, actor="github-actions[bot]", event="workflow_dispatch", status="completed"):
    return {"created_at": at, "actor": actor, "event": event, "status": status}


BAD = "[爬蟲異常] 2026-12-28 資料更新異常，需要處理"
DAILY = one("2026-12-27T23:45:00Z", event="schedule")   # 台灣時間 12/28 早上的排程，不算重跑
A, B = one("2026-12-28T04:00:00Z"), one("2026-12-29T04:00:00Z")
CASES = [
    ("沒有 Issue", None, [], False),
    ("只是資料提醒", "[資料提醒] 2026-12-28 有項目需要人工確認", [], False),
    ("異常，還沒重跑過", BAD, [DAILY], True),
    ("已重跑 1 次", BAD, [A, DAILY], True),
    ("已重跑 2 次就停", BAD, [B, A, DAILY], False),
    ("人工重跑不算次數", BAD, [one("2026-12-28T05:00:00Z", actor="someone"), A, DAILY], True),
    ("上一次異常的重跑不算", BAD, [DAILY, one("2026-12-20T04:00:00Z"), one("2026-12-21T04:00:00Z")], True),
    ("更新正在執行", BAD, [one("2026-12-28T04:00:00Z", event="schedule", status="in_progress")], False),
]
for name, title, runs, want in CASES:
    got = run(title, runs)
    assert got == want, f"{name}：預期 {want}，結果 {got}"
print(f"自動重跑測試通過（{len(CASES)} 種情況）")
