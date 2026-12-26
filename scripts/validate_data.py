"""發布前最後一關：確認準備發布的內容完整，而且沒有比線上版本少太多。不通過就以 1 結束，不存檔、不部署。

用法：python scripts/validate_data.py
（先跑過 build_site.py。比對對象是 origin/main 已存的資料，沒有就用 HEAD。）

逐家檢查與「壞的那家沿用上一版」在 build_site.py 先做完，這裡只擋漏網的整體異常：
- data/、docs/ 的 JSON 能否解析、網頁引用的檔案是否存在
- 欄位、風險等級、配息率、網頁與 Excel 筆數（check_site.site）
- 總檔數低於線上版本的 90%，或任何一家歸零
環境變數 ACCEPT：人工放行的通路（同「更新基金資料」的選單）；放行時不比總檔數，歸零仍會擋。
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "validate_report.txt"  # 失敗原因，alert.py 會放進 Issue；不進版本庫
sys.path.insert(0, str(ROOT))


def compare(new, old, limit, accept=False):
    """new、old：{通路: 檔數}。回傳問題清單。"""
    bad = [f"{b} 由 {n} 檔變成 0 檔" for b, n in old.items() if n and not new.get(b)]
    a, b = sum(old.values()), sum(new.values())
    if not accept and b < (1 - limit / 100) * a:
        bad.append(f"總檔數由 {a} 變成 {b}，減少超過 {limit}%")
    return bad


def published(path):
    """線上版本（已存進 main 的）檔案內容；第一次建立時沒有，回傳 None。"""
    for ref in ("origin/main", "HEAD"):
        r = subprocess.run(["git", "show", f"{ref}:{path}"], cwd=ROOT, capture_output=True)
        if r.returncode == 0:
            return r.stdout.decode("utf-8")
    return None


def files():
    """JSON 都能解析；網頁連到的站內檔案都存在。"""
    bad = []
    for p in sorted([*(ROOT / "data").glob("*.json"), *(ROOT / "docs").glob("*.json")]):
        try:
            json.loads(p.read_text("utf-8"))
        except ValueError as e:
            bad.append(f"{p.relative_to(ROOT)} 不是有效的 JSON：{e}")
    for p in sorted((ROOT / "docs").glob("*.html")):
        for link in sorted(set(re.findall(r'(?:href|src)="([^"#?:$]+)"', p.read_text("utf-8")))):
            if not (p.parent / link).exists():
                bad.append(f"{p.name} 連到不存在的檔案：{link}")
    return bad


def main():
    REPORT.unlink(missing_ok=True)
    bad = files()
    if not bad:
        import blackrock_funds as bf
        import check_site
        count = lambda d: {b: len(r) for b, r in d["rows"].items()}  # noqa: E731
        bad = check_site.site()
        old = published("data/last.json")
        if old:
            new = count(json.loads((ROOT / "data" / "last.json").read_text("utf-8")))
            accept = os.environ.get("ACCEPT", "") not in ("", "不放行")
            before = {b: n for b, n in count(json.loads(old)).items() if b in bf.QUERY_BANKS}  # 設定裡刻意移除的通路不比
            bad += compare(new, before, bf.GATE["max_drop_percent"], accept)
    if bad:
        REPORT.write_text("\n".join(bad[:30]) + "\n", "utf-8")
        print("\n".join("::error::" + x for x in bad[:30]))
        sys.exit("驗證沒有通過，不發布")
    print("驗證通過，可以發布")


if __name__ == "__main__":
    main()
