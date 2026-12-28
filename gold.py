"""Giá vàng miếng SJC, một lần mỗi ngày, ghi data/gold.json.
Nguồn: API công khai miễn phí của VNAppMob (trang sjc.com.vn chặn máy chủ GitHub). Khóa ngắn hạn xin mỗi lượt, không lưu.
Không lấy được thì giữ số cũ kèm đúng ngày cũ, không bao giờ ước lượng."""
import json, os
from datetime import datetime, timedelta, timezone
from urllib.request import Request, urlopen

BASE = "https://api.vnappmob.com"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get(path, token=None):
    h = {"User-Agent": "ThienCoCac/0.1", "Accept": "application/json"}
    if token: h["Authorization"] = "Bearer " + token
    with urlopen(Request(BASE + path, headers=h), timeout=30) as r:
        return json.loads(r.read())


def main(root=ROOT, now=None, fetch=get):
    now = (now or datetime.now(timezone.utc)).astimezone(timezone(timedelta(hours=7)))
    path = os.path.join(root, "data", "gold.json")
    try:
        with open(path, encoding="utf-8") as f: old = json.load(f)
    except Exception:
        old = {}
    if old.get("day") == now.strftime("%Y-%m-%d"): return old
    try:
        k = fetch("/api/request_api_key?scope=gold")
        token = k if isinstance(k, str) else k["results"]
        row = fetch("/api/v2/gold/sjc", token)["results"][0]
        buy, sell = float(row["buy_1l"]), float(row["sell_1l"])
        if not all(1e7 < v < 1e9 for v in (buy, sell)): raise ValueError("giá ngoài khoảng hợp lý")
        out = {"day": now.strftime("%Y-%m-%d"), "updated": now.isoformat(), "buy": buy, "sell": sell, "source": "SJC (qua VNAppMob)",
               "flag": bool(old.get("sell")) and abs(sell - old["sell"]) / old["sell"] > 0.03, "error": ""}
    except Exception as e:
        out = dict(old, error=str(e)[:120]); out.pop("day", None)
        print("Giá vàng: chưa lấy được,", out["error"])
    with open(path, "w", encoding="utf-8") as f: json.dump(out, f, ensure_ascii=False)
    return out


if __name__ == "__main__":
    main()
