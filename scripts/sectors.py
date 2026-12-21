"""Thiên Cơ Các - chia tin theo mảng chuyên ngành, thống kê, đánh giá nhanh và (nếu có khóa AI) phân tích từng mảng.
- classify(): gắn mỗi tin vào tối đa 3 mảng bằng từ khóa (định nghĩa trong filters.json, mục "sectors", sửa được không cần code).
- build(): tính số tin hôm nay so với hôm qua, 7 ngày, số báo, từ khóa nổi bật, các diễn biến chính, đánh giá nhanh bằng quy tắc. Ghi data/sectors.json.
- analyze(): AI viết tổng quan và các ý chính cho từng mảng, chỉ dựa vào tin của mảng đó, có hậu kiểm. Tùy chọn, cần khóa."""
import json, os, re, time
from datetime import datetime, timedelta, timezone
import ai, digest_local as dl

TZ = timezone(timedelta(hours=7))
STOP = dl.STOP
SYSTEM = """Bạn là biên tập viên chuyên ngành của Thiên Cơ Các. Bạn nhận tin của một mảng trong những ngày gần đây (mỗi tin có id, giờ đăng, nguồn, tiêu đề, tóm tắt) cùng vài số liệu thống kê. Hãy viết bản phân tích ngắn bằng tiếng Việt cho người không chuyên.
QUY TẮC TUYỆT ĐỐI:
1. Chỉ dùng thông tin có trong các tin và số liệu được đưa. Không dùng kiến thức bên ngoài, không thêm số liệu, tên người, tên tổ chức, ngày tháng. Không dự đoán tương lai, không đưa lời khuyên đầu tư.
2. "overview": 2 đến 3 câu nêu tình hình chung của mảng, tối đa 420 ký tự.
3. "points": 3 đến 5 ý chính, mỗi ý một câu, tối đa 200 ký tự, mỗi ý nêu rõ điều đã xảy ra và vì sao đáng chú ý theo chính các tin.
4. "watch": 0 đến 3 điều cần theo dõi tiếp, CHỈ gồm những việc mà các tin đã nhắc là sắp diễn ra hoặc đang chờ quyết định, mỗi điều tối đa 180 ký tự. Không có thì để mảng rỗng.
5. Chỉ trả về MỘT đối tượng JSON: {"overview": "...", "points": ["..."], "watch": ["..."]}, không thêm chữ nào khác."""


def defs_of(root):
    try:
        with open(os.path.join(root, "filters.json"), encoding="utf-8") as f:
            return json.load(f).get("sectors") or []
    except Exception:
        return []


def has(text, words):
    return [w for w in words if re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", text)]


def classify(items, root):
    """Gắn it["sectors"] (tối đa 3 mảng, mảng đầu là mảng chính). Không khớp mảng nào thì là tin-khac."""
    defs = [d for d in defs_of(root) if d["id"] != "tin-khac"]
    for it in items:
        title = (it.get("title_vi") or it["title"]).lower()
        text = (title + " " + (it.get("summary") or "")).lower().replace("luật sư", " ")
        sc = {}
        for d in defs:
            s = 3 * len(has(title, d["kw"])) + len(has(text, d["kw"])) + (3 if any(h.lower() in it["source"].lower() for h in d.get("hint", [])) else 0)
            if s >= 2:
                sc[d["id"]] = s
        it["sectors"] = sorted(sc, key=lambda k: -sc[k])[:3] or ["tin-khac"]
    return items


def outlet(src): return (src or "").split(" - ")[0].strip()
def pdate(s): return dl.pdate(s)


def keywords(items):
    c = {}
    for it in items:
        t = [w for w in dl.WORD.findall((it.get("title_vi") or it["title"]).lower()) if w not in STOP and len(w) > 1]
        for g in {t[i] + " " + t[i + 1] for i in range(len(t) - 1)}:
            c[g] = c.get(g, 0) + 1
    return [[k, v] for k, v in sorted(c.items(), key=lambda kv: (-kv[1], kv[0])) if v >= 2][:6]


def assess(name, n, prev, avg6, outs, best, action, kws):
    out = []
    if n == 0:
        out.append("Hôm nay chưa có tin nào thuộc mảng này.")
    else:
        if prev == 0: tr = "mảng này vừa có tin trở lại sau một ngày trống"
        elif n >= prev * 1.3 and n - prev >= 3: tr = "tăng %d%% so với hôm qua (%d tin)" % (round((n - prev) * 100 / prev, 0), prev)
        elif n <= prev * 0.7 and prev - n >= 3: tr = "giảm %d%% so với hôm qua (%d tin)" % (round((prev - n) * 100 / prev, 0), prev)
        else: tr = "tương đương hôm qua (%d tin)" % prev
        out.append("Trong 24 giờ qua có %d tin, %s." % (n, tr))
        if avg6 >= 1 and n >= avg6 * 1.5 and n - avg6 >= 3:
            out.append("Cao hơn bình thường: trung bình 6 ngày trước là %.0f tin mỗi ngày." % avg6)
        if outs >= 2:
            out.append("%d báo cùng đưa tin về mảng này." % outs)
        if best and best[1] >= 2:
            out.append("Chuyện được nhiều báo đưa nhất: %s (%d báo)." % (best[0], best[1]))
        if action:
            out.append("%d tin có ngày hiệu lực, mức phạt hoặc nghĩa vụ cụ thể, nên đọc kỹ." % action)
        if kws:
            out.append("Cụm từ xuất hiện nhiều: " + ", ".join("%s (%d)" % (k, v) for k, v in kws[:4]) + ".")
    return out


def build(items, root, now):
    defs = defs_of(root)
    if not defs:
        return {"status": "skipped", "note": "Chưa có mục sectors trong filters.json"}
    old = {}
    try:
        with open(os.path.join(root, "data", "sectors.json"), encoding="utf-8") as f:
            old = {s["id"]: s for s in json.load(f).get("sectors", [])}
    except Exception:
        pass
    today = now.astimezone(TZ).date(); out = []
    for d in defs:
        its = [i for i in items if d["id"] in (i.get("sectors") or [])]
        ages = [(now - pdate(i["published"])).total_seconds() / 3600 if pdate(i["published"]) else 9999 for i in its]
        n = sum(1 for a in ages if a <= 24); prev = sum(1 for a in ages if 24 < a <= 48)
        days = [0] * 7
        for i in its:
            dt = pdate(i["published"])
            if dt:
                k = (today - dt.astimezone(TZ).date()).days
                if 0 <= k < 7: days[6 - k] += 1
        avg6 = sum(days[:6]) / 6
        recent = [i for i, a in zip(its, ages) if a <= 72 and (i.get("lang", "vi") == "vi" or i.get("title_vi"))]
        outs = {outlet(i["source"]) for i, a in zip(its, ages) if a <= 24} | {outlet(x) for i, a in zip(its, ages) if a <= 24 for x in i.get("also", [])}
        stories = sorted((dl.story_of(g, now) for g in dl.cluster(recent)), key=lambda s: -s["score"])[:8]
        for k, s in enumerate(stories):
            s["important"] = (k < 3 and s["score"] >= 5) or s["impact"] == "Cần hành động"
            for x in ("score", "say", "words", "section", "sector", "lines"): s.pop(x, None)
        best = max(((s["title"], len(s["outlets"])) for s in stories), key=lambda t: t[1], default=None)
        action = sum(1 for i, a in zip(its, ages) if a <= 72 and (i.get("impact") == "Cần hành động" or (dl.EFFECT.search((i.get("title_vi") or i["title"]) + " " + (i.get("summary") or "")) and dl.LAW.search(i["title"]))))
        kws = keywords(recent)
        sig = "%d|%d|%s" % (len(recent), n, max((i["published"] for i in recent), default=""))
        prevs = old.get(d["id"], {})
        out.append({"id": d["id"], "name": d["name"], "icon": d.get("icon", "article"), "count": n, "prev": prev, "week": sum(days), "days": days, "outlets": len(outs),
                    "important": sum(1 for i, a in zip(its, ages) if a <= 72 and i.get("imp")), "action": action, "keywords": kws, "assessment": assess(d["name"], n, prev, avg6, len(outs), best, action, kws),
                    "stories": stories, "sig": sig, "ai": prevs.get("ai")})
    doc = {"updated": now.isoformat(), "sectors": out}
    p = os.path.join(root, "data", "sectors.json")
    with open(p + ".tmp", "w", encoding="utf-8") as f: json.dump(doc, f, ensure_ascii=False, indent=1)
    os.replace(p + ".tmp", p)
    return {"status": "ok", "sectors": len(out), "note": ""}


def valid_ai(obj, src):
    if not isinstance(obj, dict) or not isinstance(obj.get("overview"), str) or not isinstance(obj.get("points"), list): return None
    ov, pts, wt = obj["overview"].strip(), [x.strip() for x in obj["points"] if isinstance(x, str) and x.strip()], [x.strip() for x in (obj.get("watch") or []) if isinstance(x, str) and x.strip()]
    if not ov or len(ov) > 480 or not (3 <= len(pts) <= 5) or len(wt) > 3: return None
    if any(len(x) > 240 for x in pts) or any(len(x) > 220 for x in wt): return None
    for x in [ov] + pts + wt:
        if re.search(r"https?://|www\.", x) or not ai.nums_ok(x, src) or not ai.names_ok(x, src): return None
    return {"overview": ov, "points": pts, "watch": wt}


def analyze(items, root, now, sleep=time.sleep, max_sectors=2, refresh_hours=3):
    """AI phân tích tối đa max_sectors mảng mỗi lượt (ưu tiên mảng có nhiều tin và đã đổi nhiều). Cần khóa; không có thì bỏ qua."""
    acfg = ai.load_cfg(root); rep = {"status": "skipped", "done": 0, "failed": 0, "note": "", "requests": 0, "model": None}
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not (acfg["enabled"] and key):
        rep["note"] = "Chưa có khóa GEMINI_API_KEY, chỉ có đánh giá nhanh bằng quy tắc"; return rep
    p = os.path.join(root, "data", "sectors.json")
    try:
        with open(p, encoding="utf-8") as f: doc = json.load(f)
    except Exception:
        rep["note"] = "Chưa có dữ liệu mảng"; return rep
    cand = []
    for s in doc["sectors"]:
        if s["id"] == "tin-khac" or s["week"] < 4 or not s["stories"]: continue
        a = s.get("ai"); upd = pdate(a["updated"]) if a else None
        if a and a.get("sig") == s["sig"] and upd and now - upd < timedelta(hours=24): continue
        if a and upd and now - upd < timedelta(hours=refresh_hours): continue
        cand.append(s)
    cand.sort(key=lambda s: -s["count"])
    st = ai._load_state(root, now.strftime("%Y-%m-%d"))
    for s in cand[:max_sectors]:
        if st["used"] >= int(acfg["daily_cap"]): rep["note"] = "Đã chạm hạn mức trong ngày do mình đặt (daily_cap)"; break
        pool = [i for i in items if s["id"] in (i.get("sectors") or []) and (now - pdate(i["published"])).total_seconds() <= 72 * 3600 and (i.get("lang", "vi") == "vi" or i.get("title_vi"))]
        pool.sort(key=lambda i: -i.get("score", 0)); pool = pool[:25]
        payload = {"mang": s["name"], "so_lieu": {"tin_24h": s["count"], "tin_24h_truoc_do": s["prev"], "tin_7_ngay": s["week"], "so_bao": s["outlets"]},
                   "tin": [{"id": i["id"], "time": pdate(i["published"]).astimezone(TZ).strftime("%H:%M %d/%m"), "source": i["source"], "title": i.get("title_vi") or i["title"], "summary": (i.get("summary") or "")[:200]} for i in pool]}
        src = " ".join((i.get("title_vi") or i["title"]) + " " + (i.get("summary") or "") for i in pool) + " " + json.dumps(payload["so_lieu"])
        text = ai.request(acfg, key, st, payload, SYSTEM, rep, sleep)
        if text is None: break
        try: res = valid_ai(ai.parse_obj(text), src)
        except Exception: res = None
        if res is None: rep["failed"] += 1; continue
        s["ai"] = dict(res, updated=now.isoformat(), sig=s["sig"], model=rep["model"]); rep["done"] += 1
        sleep(float(acfg["pause_seconds"]))
    ai._save_state(root, st); rep.pop("_stop", None)
    with open(p + ".tmp", "w", encoding="utf-8") as f: json.dump(doc, f, ensure_ascii=False, indent=1)
    os.replace(p + ".tmp", p)
    rep["status"] = "ok" if rep["done"] else ("failed" if rep["failed"] else "skipped")
    return rep
