"""Thiên Cơ Các - bản tin tổng hợp bằng quy tắc, KHÔNG cần AI và không cần khóa.
Gom các tin cùng một chuyện từ nhiều báo, chấm độ quan trọng theo các tiêu chí của chủ trang, rồi viết ra data/digest.json.
Chữ trong bản tin đều lấy nguyên từ tiêu đề và đoạn mô tả của chính các báo, máy chỉ chọn và sắp xếp (nên không thể bịa).
Chạy mỗi giờ trong GitHub Actions. Khi AI chạy được (digest.py) thì AI ghi đè bằng bản tin viết lại thông minh hơn."""
import json, os, re
from tts_text import speakable
from datetime import datetime, timedelta, timezone

STOP = set('và của là có không được cho một những này khi để với các mình đang thấy nhưng rất cũng thì như nên sẽ đã vì nếu hay hoặc trong ra vào lên xuống đó nào gì ai tôi bạn họ nó đây kia còn chỉ rồi lại nữa mà bị từ tại theo về trên dưới sau trước hơn nhất nhiều ít đều vẫn cần phải muốn biết làm hôm nay ngày mai việc người chưa sao thế vậy tin nói liên quan'.split())
WORD = re.compile(r"[\wÀ-ỹ]+")
BIG = {"chinh-tri", "chien-su", "kinh-te"}                                      # chính trị, chiến sự, kinh tế lớn
POLICY = {"dat-dai-nha-o", "giao-thong", "lao-dong", "thue-tai-chinh"}           # tiền bạc, giao thông, lương, nhà đất
EFFECT = re.compile(r"có hiệu lực|hiệu lực từ|áp dụng từ|từ ngày \d|từ \d{1,2}/\d{1,2}|bắt đầu từ|sắp có hiệu lực", re.I)
PENALTY = re.compile(r"mức phạt|xử phạt|thuế|lệ phí|phải nộp|bắt buộc", re.I)
LAW = re.compile(r"nghị định|thông tư|nghị quyết|luật|quy định|quyết định|chỉ thị", re.I)
REASON = {"Cần hành động": "Có ngày hiệu lực, mức phạt hoặc nghĩa vụ cụ thể", "Nên biết": "Liên quan quy định, đời sống hoặc nhiều báo cùng đưa", "Tham khảo": "Tin tham khảo"}


def toks(s): return [w for w in WORD.findall(s.lower()) if w not in STOP]
def grams(s):
    t = toks(s)
    return {t[i] + " " + t[i + 1] for i in range(len(t) - 1)}
def outlet(src): return (src or "").split(" - ")[0].strip()
def pdate(s):
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return None
def sentences(s): return [x.strip() for x in re.split(r"(?<=[.!?])\s+", (s or "").strip()) if x.strip()]
def words(s): return len(WORD.findall(s))


def score(it, n_out, now):
    """Điểm quan trọng của một tin theo bốn tiêu chí: nhiều báo cùng đưa, chính trị/chiến sự/kinh tế lớn, đời sống, luật sắp có hiệu lực."""
    tp = set(it.get("topics") or [])
    text = (it.get("title_vi") or it["title"]) + " " + (it.get("summary") or "")
    s = 2.0 * max(0, n_out - 1) + 2.0 * min(2, len(tp & BIG)) + (3.0 if tp & POLICY else 0)
    if it["type"] == 2: s += 2
    if EFFECT.search(text): s += 3
    if PENALTY.search(text): s += 1
    d = pdate(it["published"])
    if d:
        h = (now - d).total_seconds() / 3600
        s += 3 if h <= 6 else 2 if h <= 24 else 1 if h <= 48 else 0
    return round(s, 1)


def annotate(items, now):
    """Gắn điểm và cờ "quan trọng" cho từng tin (dùng để xếp thứ tự trong các mục)."""
    for it in items:
        n = len({outlet(it["source"])} | {outlet(a) for a in it.get("also", [])})
        it["score"] = score(it, n, now)
        it["imp"] = it["score"] >= 7


def cluster(pool, ok=lambda a, b: True):
    """Gom các tin cùng một chuyện: chung ít nhất 2 cặp từ ở tiêu đề, hoặc 3 cặp từ ở tiêu đề + đầu mô tả."""
    t = [grams(i["title"]) for i in pool]
    d = [grams(i["title"] + " " + (i.get("summary") or "")[:160]) for i in pool]
    par = list(range(len(pool)))
    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    for a in range(len(pool)):
        for b in range(a + 1, len(pool)):
            if ok(pool[a], pool[b]) and (len(t[a] & t[b]) >= 2 or len(d[a] & d[b]) >= 3):
                par[find(b)] = find(a)
    out = {}
    for i in range(len(pool)):
        out.setdefault(find(i), []).append(pool[i])
    return list(out.values())


def merge_events(items, prio):
    """Gộp các tin CÙNG MỘT CHUYỆN do các báo khác nhau đưa (trong vòng 36 giờ) thành một thẻ, ghi nhận báo nào cùng đưa.
    Nhờ vậy các mục Thiên Hạ, Pháp Lệnh, Phong Văn không lặp nội dung, và "nhiều báo cùng đưa" trở thành điểm quan trọng."""
    def ok(a, b):
        da, db = pdate(a["published"]), pdate(b["published"])
        return outlet(a["source"]) != outlet(b["source"]) and da and db and abs((da - db).total_seconds()) <= 36 * 3600
    out = []
    for g in cluster(items, ok):
        g.sort(key=lambda i: (prio.get(i["type"], 3), -len(i.get("summary") or ""), i["published"]))
        p = g[0]
        for o in g[1:]:
            if o["source"] not in p["also"]:
                p["also"].append(o["source"])
            p.setdefault("also_items", []).append({"source": o["source"], "title": o.get("title_vi") or o["title"], "url": o["url"], "t": o["published"]})
            p["also_items"] += o.get("also_items", [])
        out.append(p)
    return out


def story_of(g, now):
    outs = sorted({outlet(i["source"]) for i in g} | {outlet(a) for i in g for a in i.get("also", [])})
    g.sort(key=lambda i: (-i.get("score", 0), i["published"]), reverse=False)
    best = g[0]
    title = best.get("title_vi") or best["title"]
    ss = sentences(best.get("summary") or "")
    summ = " ".join(ss[:2])[:300] if ss else title
    base = summ   # bản dùng để ĐỌC: không chèn câu "Theo <báo>"
    for o in g[1:]:  # thêm một câu của báo khác nếu nói thêm điều gì mới
        if outlet(o["source"]) != outlet(best["source"]) and o.get("summary"):
            s2 = sentences(o["summary"])[0]
            if len(grams(s2) & grams(summ)) < max(2, len(grams(s2)) // 2) and len(summ) + len(s2) < 420:
                summ += " Theo " + outlet(o["source"]) + ": " + s2
                break
    text = " ".join((i.get("title_vi") or i["title"]) + " " + (i.get("summary") or "") for i in g)
    if EFFECT.search(text) and (LAW.search(text) or PENALTY.search(text)):
        imp = "Cần hành động"
    elif any(i["type"] == 2 or (set(i.get("topics") or []) & POLICY) for i in g) or len(outs) >= 2:
        imp = "Nên biết"
    else:
        imp = "Tham khảo"
    why = REASON[imp] + (" (%d báo)" % len(outs) if len(outs) >= 2 and imp != "Tham khảo" else "")
    ent = {}
    for i in g:  # dòng thời gian gồm cả bài của các báo đã được gộp vào tin này
        ent[i["url"]] = {"id": i["id"], "t": i["published"], "title": i.get("title_vi") or i["title"], "source": i["source"], "url": i["url"]}
        for a in i.get("also_items", []):
            ent.setdefault(a["url"], {"id": i["id"] + "-" + str(len(ent)), "t": a["t"], "title": a["title"], "source": a["source"], "url": a["url"]})
    sec = min((i["type"] for i in g), key=lambda x: {2: 0, 1: 1, 3: 2}.get(x, 3))
    src = best if best.get("long") else next((i for i in g if i.get("long")), None)
    lines = list(src["long"]) if src else None   # tóm tắt dài 7-10 dòng do AI viết, nếu đã có
    body = " ".join(l if l[-1:] in ".!?" else l + "." for l in lines) if lines else base
    say = speakable(title.rstrip(".") + ". " + body)   # không đọc tên báo (đã thấy trên trang)
    sector = next((x for i in g for x in (i.get("sectors") or [])), "tin-khac")
    return {"title": title[:120], "summary": summ, "section": sec, "sector": sector, "lines": lines, "say": say, "words": words(say), "impact": imp, "impact_reason": why, "outlets": outs, "score": max(i.get("score", 0) + 1.5 * (len(outs) - 1) for i in g),
            "items": sorted(ent.values(), key=lambda x: x["t"])}


def domestic_first(stories, root):
    """Bản tin tổng hợp chú trọng tin trong nước: bỏ chiến sự quốc tế (có bảng riêng), tin nước ngoài khác chỉ xen 1 sau mỗi 6 tin trong nước."""
    try:
        with open(os.path.join(root, "filters.json"), encoding="utf-8") as f:
            cfg = json.load(f)
    except Exception:
        cfg = {}
    word = lambda t, w, flags=0: re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", t, flags)
    home, abroad = [], []
    for st in stories:
        text = st["title"] + " " + st["summary"]
        foreign = all(re.search(r"Thế giới|World", i["source"]) for i in st["items"])
        war = any(word(text, w, re.I) for w in cfg.get("war_words", [])) and any(word(text, p) for c in cfg.get("wars", []) for p in c["places"])
        if war:
            continue
        (abroad if foreign else home).append(st)
    out = []
    for k, st in enumerate(home):
        out.append(st)
        if k % 6 == 5 and abroad:
            out.append(abroad.pop(0))
    return out or abroad


def build(items, root, now):
    """Ghi data/digest.json bằng quy tắc. Trả về báo cáo ngắn cho health.json."""
    c = {"window_hours": 24, "local_min_items": 2, "pool_minutes": 90, "local_max_stories": 120, "per_section_min": 12}
    try:
        with open(os.path.join(root, "ai.json"), encoding="utf-8") as f:
            c.update(json.load(f).get("digest", {}))
    except Exception:
        pass
    rep = {"status": "skipped", "stories": 0, "n_items": 0, "note": ""}
    since = now - timedelta(hours=c["window_hours"])
    pool = [i for i in items if (pdate(i["published"]) or since) >= since and i["type"] in (1, 2, 3) and (i.get("lang", "vi") == "vi" or i.get("title_vi"))]
    rep["n_items"] = len(pool)
    if len(pool) < int(c["local_min_items"]):
        rep["note"] = "Chưa đủ tin để tổng hợp"; return rep
    stories = sorted((story_of(g, now) for g in cluster(pool)), key=lambda s: -s["score"])
    stories = domestic_first(stories, root)
    budget, used, out = int(c["pool_minutes"]) * 150, 80, []   # kho tin đủ cho bản dài nhất; 150 chữ mỗi phút ở tốc độ 1x
    for st in stories:
        if out and (used + st["words"] > budget or len(out) >= int(c["local_max_stories"])):
            continue
        used += st["words"]; out.append(st)
    for sec in (1, 2, 3):  # mỗi mục luôn có đủ tin để nghe riêng
        have = sum(1 for x in out if x["section"] == sec)
        for st in stories:
            if have >= int(c["per_section_min"]): break
            if st["section"] == sec and st not in out:
                out.append(st); used += st["words"]; have += 1
    out.sort(key=stories.index)   # giữ thứ tự ưu tiên tin trong nước
    for k, st in enumerate(out):
        st["important"] = (k < 8 and st["score"] >= 5) or st["impact"] == "Cần hành động"
        st.pop("score", None)
    tops = "; ".join(s["title"].rstrip(".")[:90] for s in out[:3])
    head = "%d diễn biến chính trong %d giờ qua, đáng chú ý nhất: %s." % (len(out), c["window_hours"], tops)
    names = {}
    try:
        with open(os.path.join(root, "filters.json"), encoding="utf-8") as f:
            names = {d["id"]: d["name"] for d in json.load(f).get("sectors", [])}
    except Exception:
        pass
    digest = {"method": "rule", "sectors": [{"id": k, "name": v} for k, v in names.items()], "updated": now.isoformat(), "window_hours": c["window_hours"], "n_items": len(pool), "est_words": used,
              "headline": head, "stories": out}
    p = os.path.join(root, "data", "digest.json")
    with open(p + ".tmp", "w", encoding="utf-8") as f:
        json.dump(digest, f, ensure_ascii=False, indent=1)
    os.replace(p + ".tmp", p)
    rep.update({"status": "ok", "stories": len(out)})
    return rep
