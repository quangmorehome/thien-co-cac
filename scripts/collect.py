#!/usr/bin/env python3
"""Thiên Cơ Các - bộ thu thập MVP (chỉ thư viện chuẩn, chưa dùng AI).
Tuân theo quy-tac/00-06: không bịa, có nguồn, giữ dữ liệu cũ khi lỗi, ghi nguyên tử."""
import json, os, re, time, html, difflib
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.request import Request, urlopen
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
import xml.etree.ElementTree as ET
import ai
import digest
import digest_local
import longsum
import sectors

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
RETAIN_DAYS, MAX_PER_SOURCE, DORMANT_H = 7, 30, 24
UA = "ThienCoCac/0.1 (doc tin ca nhan)"
NOW = datetime.now(timezone.utc)
CERT = {"A": "Chính thức", "B": "Chưa xác minh", "C": "Tin đồn"}  # quy tắc 02, mục 1

def load(name, default):
    try:
        with open(os.path.join(DATA, name), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def save(name, obj):  # ghi nguyên tử (TĐ-06)
    tmp = os.path.join(DATA, name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, os.path.join(DATA, name))

def fetch(url):
    last = None
    for i in range(3):  # thử lại tối đa 3 lần, giãn cách tăng dần
        try:
            with urlopen(Request(url, headers={"User-Agent": UA}), timeout=20) as r:
                return r.read()
        except Exception as e:
            last = e
            time.sleep(2 * (i + 1))
    raise last

def local(tag):
    return tag.rsplit("}", 1)[-1].lower()

def strip(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()

def canon(u):
    p = urlsplit(u.strip())
    q = [(k, v) for k, v in parse_qsl(p.query) if not k.lower().startswith(("utm_", "fbclid", "gclid"))]
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path, urlencode(q), ""))

def pdate(s):
    if not s:
        return None
    s = re.sub(r"\s*(?:GMT|UTC)\s*([+-])(\d{1,2})(?::?00)?\s*$", lambda m: " %s%02d00" % (m[1], int(m[2])), s.strip())
    try:
        d = parsedate_to_datetime(s.strip())
    except Exception:
        try:
            d = datetime.fromisoformat(s.strip().replace("Z", "+00:00"))
        except Exception:
            return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)

def parse_feed(data):
    root, out = ET.fromstring(data), []
    for el in root.iter():
        if local(el.tag) not in ("item", "entry"):
            continue
        f = {}
        for c in el:
            t = local(c.tag)
            if t in ("enclosure", "content", "thumbnail") and "img" not in f:
                u, ty = c.get("url") or "", (c.get("type") or c.get("medium") or "").lower()
                if u.startswith(("http://", "https://")) and (t == "thumbnail" or ty.startswith("image")):
                    f["img"] = u
            if t == "link":
                href = c.get("href")
                if href and c.get("rel", "alternate") == "alternate":
                    f["link"] = href
                elif c.text and "link" not in f:
                    f["link"] = c.text
            elif t in ("title", "pubdate", "published", "updated", "date", "description", "summary") and t not in f:
                f[t] = c.text or ""
        raw = f.get("description") or f.get("summary") or ""
        if "img" not in f:  # ảnh nằm trong phần mô tả của bài (cách hầu hết báo Việt Nam dùng)
            m = re.search(r"<img[^>]+src=[\"']([^\"']+)", raw)
            if m and m.group(1).startswith(("http://", "https://")):
                f["img"] = m.group(1)
        out.append({"title": strip(f.get("title")), "link": (f.get("link") or "").strip(),
                    "date": pdate(f.get("pubdate") or f.get("published") or f.get("date") or f.get("updated")),
                    "desc": strip(raw), "image": f.get("img")})
    return out

def norm_title(t):
    return re.sub(r"\W+", " ", t.lower()).strip()

FILT = json.load(open(os.path.join(ROOT, "filters.json"), encoding="utf-8"))

def has(text, words):
    return [w for w in words if re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", text)]

def screen(it, s):
    """Lọc tin rác và gán chủ đề bằng từ khóa (quy tắc 01, mục 2 và 3). Trả về (giữ?, chủ đề)."""
    raw = it["title"] + " " + it["desc"]
    text = raw.lower().replace("luật sư", " ")
    if has(it["title"].lower(), FILT["block_all"] + FILT["block_by_type"].get(str(s["type"]), [])):
        return False, []
    if s["type"] == 1:
        tp = [t for t, w in FILT["topics_1"].items() if has(text, w)]
        if re.search(r"(?<!\w)AI(?!\w)", raw) and "cong-nghe" not in tp:
            tp.append("cong-nghe")
        return (bool(tp) or not s.get("require_topic")), tp
    if s["type"] == 2:
        if not has(text, FILT["law_words"]):
            return False, []
        return True, [t for t, w in FILT["topics_2"].items() if has(text, w)]
    return True, []

def main():
    cfg = json.load(open(os.path.join(ROOT, "sources.json"), encoding="utf-8"))["sources"]
    prev_news, prev_health = load("news.json", {"items": []}), load("health.json", {"sources": []})
    prev_ok = {s["id"]: s.get("last_ok") for s in prev_health.get("sources", [])}
    cutoff, new_items, report, warnings = NOW - timedelta(days=RETAIN_DAYS), [], [], []

    for s in cfg:  # mỗi nguồn cô lập: lỗi một nguồn không phá cả lần chạy
        rec = {"id": s["id"], "name": s["name"], "status": "ok", "items": 0, "error": None,
               "last_ok": prev_ok.get(s["id"])}
        try:
            feed = parse_feed(fetch(s["url"]))
            for it in feed[:MAX_PER_SOURCE]:
                # trường bắt buộc + ngày hợp lệ (không ở tương lai, không quá hạn lưu): quy tắc 02
                if not (it["title"] and it["link"].startswith(("http://", "https://")) and it["date"]):
                    continue
                if it["date"] > NOW + timedelta(hours=1) or it["date"] < cutoff:
                    continue
                keep, topics = screen(it, s)
                if not keep:
                    rec["filtered"] = rec.get("filtered", 0) + 1
                    continue
                new_items.append({
                    "id": __import__("hashlib").sha1(canon(it["link"]).encode()).hexdigest()[:12],
                    "title": it["title"], "url": it["link"], "source": s["name"], "source_id": s["id"],
                    "tier": s["tier"], "lang": s["lang"], "type": s["type"],
                    "published": it["date"].astimezone(timezone.utc).isoformat(),
                    "fetched": NOW.isoformat(),
                    "certainty": CERT[s["tier"]],
                    "summary": it["desc"][:240] or None,  # tóm tắt dự phòng từ chính nguồn, chưa có AI
                    "summary_by": "nguồn", "impact": None, "also": [],
                    "topics": topics, "image": it["image"], "src": it["desc"][:500]})
                rec["items"] += 1
            rec["last_ok"] = NOW.isoformat()
        except Exception as e:
            rec["status"], rec["error"] = "loi", str(e)[:120]
            lo = pdate(rec["last_ok"]) if rec["last_ok"] else None
            if lo and NOW - lo > timedelta(hours=DORMANT_H):
                rec["status"] = "ngu_dong"
        report.append(rec)

    ok = sum(1 for r in report if r["status"] == "ok")
    cmap, merged = {x["id"]: x for x in cfg}, {}
    for i in prev_news.get("items", []):  # lọc lại cả tin cũ bằng bộ lọc mới
        sc = cmap.get(i.get("source_id"))
        if sc:
            keep, tp = screen({"title": i["title"], "desc": i.get("summary") or ""}, sc)
            if keep:
                i["topics"] = tp
                merged[i["id"]] = i
    AIK = ("title_vi", "summary", "summary_by", "impact", "impact_reason", "ai_model", "ai_done", "ai_fail", "long", "long_by", "long_fail", "long_v", "image")
    for i in new_items:  # giữ tin cũ của nguồn đang lỗi (TĐ-06) và giữ kết quả AI đã có
        old = merged.get(i["id"])
        if old and (old.get("ai_done") or old.get("ai_fail") or old.get("long") or old.get("long_fail") or old.get("image")):
            for k in AIK:
                if k in old and (k != "image" or old[k]):
                    i[k] = old[k]
            i.pop("src", None) if old.get("ai_done") else None
        merged[i["id"]] = i
    items = [i for i in merged.values() if pdate(i["published"]) and pdate(i["published"]) >= cutoff]
    items.sort(key=lambda i: i["published"], reverse=True)

    kept = []  # khử trùng lặp: mỗi tin chỉ nằm ở MỘT mục (ưu tiên Pháp Lệnh, rồi Thiên Hạ, rồi Phong Văn)
    prio = {2: 0, 1: 1, 3: 2}
    order = sorted(items, key=lambda i: i["published"], reverse=True)
    order.sort(key=lambda i: prio.get(i["type"], 3))
    for i in order:
        nt = norm_title(i["title"])
        dup = next((k for k in kept if k["source_id"] != i["source_id"]
                    and difflib.SequenceMatcher(None, nt, norm_title(k["title"])).ratio() >= 0.88), None)
        if dup:
            if i["source"] not in dup["also"]:
                dup["also"].append(i["source"])  # ghi nhận, KHÔNG tự nâng nhãn (cần xác minh độc lập)
                dup.setdefault("also_items", []).append({"source": i["source"], "title": i.get("title_vi") or i["title"], "url": i["url"], "t": i["published"]})
        else:
            kept.append(i)
    kept = digest_local.merge_events(kept, prio)
    kept.sort(key=lambda i: i["published"], reverse=True)
    digest_local.annotate(kept, NOW)

    air = ai.enrich(kept, ROOT, NOW) if ok else {"enabled": True, "key": False, "requests": 0, "done": 0, "failed": 0, "note": "Không chạy vì mọi nguồn lỗi"}
    sectors.classify(kept, ROOT)  # chia tin theo mảng chuyên ngành (dùng cả tiêu đề tiếng Việt do AI dịch)
    if ok:
        # Tóm tắt dài chạy TRƯỚC khi dựng bản tin, để bản tin (và bản đọc) dùng được tóm tắt 7-10 dòng của chính lượt này
        air["long"] = longsum.run(kept, ROOT, NOW)
        air["bantin"] = digest_local.build(kept, ROOT, NOW)  # đủ nhiều tin để nghe lâu; chữ đọc là tóm tắt dài do AI viết
        air["sectors"] = sectors.build(kept, ROOT, NOW)  # thống kê, đánh giá nhanh và các diễn biến chính theo từng mảng
        air["sectors_ai"] = sectors.analyze(kept, ROOT, NOW)  # AI phân tích từng mảng (cần khóa), tối đa 2 mảng mỗi lượt

    if ok == 0:
        warnings.append("Mọi nguồn đều lỗi: giữ nguyên news.json cũ, không ghi đè.")
    else:
        save("news.json", {"updated": NOW.isoformat(), "items": kept})
    counts = {str(t): sum(1 for i in kept if i["type"] == t) for t in (1, 2, 3)}
    save("health.json", {"updated": NOW.isoformat(), "run_ok": ok > 0, "sources": report,
                         "counts": counts, "warnings": warnings, "ai": air})
    print(f"{ok}/{len(report)} nguồn ok, {len(kept)} tin", counts)

if __name__ == "__main__":
    main()
