"""Thiên Cơ Các - bản tin AI: gom tin 24 giờ qua thành các diễn biến, viết tổng hợp bằng tiếng Việt.
Tuân theo quy-tac/03-ai-an-toan.md. AI chỉ gom nhóm và viết lời; dòng thời gian, giờ đăng, nguồn và link do mã tạo từ dữ liệu thật,
AI không được tự viết. Chỉ gửi tin công khai. Chạy mỗi giờ trong GitHub Actions, trang chỉ việc đọc data/digest.json."""
import hashlib, json, os, re, time
from datetime import datetime, timedelta, timezone
import ai
from tts_text import speakable

SYSTEM = """Bạn là biên tập viên bản tin của Thiên Cơ Các. Bạn nhận danh sách tin của 24 giờ qua (mỗi tin có id, giờ đăng, nguồn, loại, tiêu đề, tóm tắt). Hãy gom chúng thành các diễn biến và viết bản tin tổng hợp bằng tiếng Việt cho một người bận rộn.
QUY TẮC TUYỆT ĐỐI:
1. Chỉ dùng thông tin có trong danh sách. Không thêm sự kiện, số liệu, tên người, tên tổ chức hay ngày tháng không có trong các tin. Không dự đoán, không bình luận.
2. "headline": 1 đến 2 câu nêu điều đáng chú ý nhất trong 24 giờ qua, tối đa 280 ký tự.
3. "stories": tối đa 8 diễn biến. Mỗi diễn biến gom các tin cùng một sự việc hoặc cùng một chủ đề. Mỗi tin chỉ thuộc tối đa một diễn biến. Tin lẻ, không đáng chú ý thì bỏ qua.
   - "title": tên diễn biến, tối đa 90 ký tự.
   - "summary": 2 đến 3 câu nêu sự việc theo thứ tự thời gian, tối đa 420 ký tự, chỉ dựa vào các tin trong "ids".
   - "ids": danh sách id các tin thuộc diễn biến này.
   - "impact": đúng một trong "Tham khảo", "Nên biết", "Cần hành động". "Cần hành động" chỉ khi các tin nêu hạn chót, nghĩa vụ hoặc chi phí trực tiếp cho người dân (quy định có hiệu lực kèm ngày, mức phạt, thuế). "Nên biết" khi có thể ảnh hưởng gián tiếp tới đời sống. Còn lại là "Tham khảo". Khi không chắc, chọn "Tham khảo".
   - "impact_reason": một câu ngắn bám vào nội dung các tin.
4. Sắp xếp diễn biến từ quan trọng nhất đến ít quan trọng nhất (ưu tiên tin loại 2 là luật và quy định, rồi tin loại 1).
5. Chỉ trả về MỘT đối tượng JSON, không thêm chữ nào khác: {"headline": "...", "stories": [{"title": "...", "summary": "...", "ids": ["..."], "impact": "...", "impact_reason": "..."}]}"""


def cfg_of(root):
    c = {"enabled": True, "window_hours": 24, "min_items": 5, "max_items": 70, "max_stories": 8, "refresh_hours": 3}
    try:
        with open(os.path.join(root, "ai.json"), encoding="utf-8") as f:
            c.update(json.load(f).get("digest", {}))
    except Exception:
        pass
    return c


def text_of(it):
    return (it.get("title_vi") or it["title"]) + " " + (it.get("summary") or "")


def pdate(s):
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return None


def validate(obj, by_id, max_stories):
    """Hậu kiểm bản tin. Trả về (headline, stories). Truyền vào đối tượng AI trả về, bỏ từng diễn biến sai chứ không bỏ cả bản tin."""
    if not isinstance(obj, dict) or not isinstance(obj.get("stories"), list):
        return None, []
    allt = " ".join(text_of(i) for i in by_id.values())
    head = obj.get("headline")
    if not isinstance(head, str) or len(head) > 320 or re.search(r"https?://|www\.", head) or not ai.nums_ok(head, allt):
        head = None
    used, out = set(), []
    for st in obj["stories"]:
        if not isinstance(st, dict) or len(out) >= max_stories:
            continue
        ids = [i for i in (st.get("ids") or []) if isinstance(i, str) and i in by_id and i not in used]
        title, summ, imp, rs = st.get("title"), st.get("summary"), st.get("impact"), st.get("impact_reason")
        if not ids or not all(isinstance(x, str) and x.strip() for x in (title, summ, rs)) or imp not in ai.IMPACTS:
            continue
        src = " ".join(text_of(by_id[i]) for i in ids)
        if len(title) > 120 or len(summ) > 480 or len(rs) > 220 or re.search(r"https?://|www\.", title + summ):
            continue
        if not ai.nums_ok(title + " " + summ, src) or not ai.names_ok(summ, src) or not ai.names_ok(title, src):
            continue
        if imp == "Cần hành động" and not ai.ACTION_WORDS.search(src):
            imp = "Nên biết"
        used.update(ids)
        out.append({"title": title.strip(), "summary": summ.strip(), "impact": imp, "impact_reason": rs.strip(), "ids": ids})
    return head, out


def build(items, root, now, sleep=time.sleep):
    """Tạo data/digest.json. Trả về báo cáo ngắn cho health.json."""
    dc, acfg = cfg_of(root), ai.load_cfg(root)
    rep = {"status": "skipped", "stories": 0, "n_items": 0, "note": "", "requests": 0, "model": None}
    if not (dc["enabled"] and acfg["enabled"]):
        rep["note"] = "Đã tắt trong ai.json"; return rep
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        rep["note"] = "Chưa có khóa GEMINI_API_KEY"; return rep
    since = now - timedelta(hours=dc["window_hours"])
    pool = [i for i in items if (pdate(i["published"]) or since) >= since and i["type"] in (1, 2)
            and (i.get("lang", "vi") == "vi" or i.get("title_vi"))]
    pool.sort(key=lambda i: i["published"], reverse=True)
    pool = pool[:dc["max_items"]]
    rep["n_items"] = len(pool)
    if len(pool) < dc["min_items"]:
        rep["note"] = "Chưa đủ tin để tổng hợp (cần ít nhất %d)" % dc["min_items"]; return rep
    sig = hashlib.sha1(",".join(sorted(i["id"] for i in pool)).encode()).hexdigest()[:12]
    path = os.path.join(root, "data", "digest.json")
    try:
        with open(path, encoding="utf-8") as f:
            old = json.load(f)
    except Exception:
        old = {}
    upd = pdate(old.get("updated", "")) if old else None
    if old.get("sig") == sig and upd and now - upd < timedelta(hours=dc["refresh_hours"]):
        rep["status"], rep["stories"], rep["note"] = "reused", len(old.get("stories", [])), "Không có tin mới, giữ bản tin cũ"; return rep
    st = ai._load_state(root, now.strftime("%Y-%m-%d"))
    if st["used"] >= int(acfg["daily_cap"]):
        rep["note"] = "Đã chạm hạn mức trong ngày do mình đặt (daily_cap)"; return rep
    by_id = {i["id"]: i for i in pool}
    payload = [{"id": i["id"], "time": pdate(i["published"]).astimezone(timezone(timedelta(hours=7))).strftime("%H:%M %d/%m"),
                "source": i["source"], "type": i["type"], "title": i.get("title_vi") or i["title"], "summary": (i.get("summary") or "")[:200]} for i in pool]
    text = ai.request(acfg, key, st, payload, SYSTEM, rep, sleep)
    ai._save_state(root, st)
    rep.pop("_stop", None)
    if text is None:
        rep["status"] = "failed"; return rep
    try:
        head, stories = validate(ai.parse_obj(text), by_id, dc["max_stories"])
    except Exception:
        head, stories = None, []
    if not stories:
        rep["status"], rep["note"] = "failed", "AI trả về bản tin không đạt kiểm tra, giữ bản tin cũ"; return rep
    for s in stories:  # dòng thời gian do mã tạo từ dữ liệu thật
        its = sorted((by_id[i] for i in s.pop("ids")), key=lambda i: i["published"])
        s["sector"] = next((x for i in its for x in (i.get("sectors") or [])), "tin-khac")
        s["section"] = min((i["type"] for i in its), key=lambda x: {2: 0, 1: 1, 3: 2}.get(x, 3))
        outs = sorted({i["source"].split(" - ")[0] for i in its})
        s["outlets"] = outs; s["important"] = s["impact"] != "Tham khảo"
        src = next((i for i in sorted(its, key=lambda i: -i.get("score", 0)) if i.get("long")), None)
        s["lines"] = list(src["long"]) if src else None
        body = " ".join(l if l[-1:] in ".!?" else l + "." for l in s["lines"]) if s["lines"] else s["summary"]
        s["say"] = speakable(s["title"].rstrip(".") + ". " + body)   # không đọc tên báo
        s["words"] = len(s["say"].split())
        s["items"] = [{"id": i["id"], "t": i["published"], "title": i.get("title_vi") or i["title"], "source": i["source"], "url": i["url"]} for i in its]
    try:
        with open(os.path.join(root, "filters.json"), encoding="utf-8") as f:
            sec_list = [{"id": d["id"], "name": d["name"]} for d in json.load(f).get("sectors", [])]
    except Exception:
        sec_list = []
    digest = {"sectors": sec_list, "updated": now.isoformat(), "window_hours": dc["window_hours"], "n_items": len(pool), "sig": sig, "model": rep["model"], "headline": head, "stories": stories}
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(digest, f, ensure_ascii=False, indent=1)
    os.replace(path + ".tmp", path)
    rep["status"], rep["stories"] = "ok", len(stories)
    return rep
