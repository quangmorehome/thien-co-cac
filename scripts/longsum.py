"""Thiên Cơ Các - tóm tắt dài 7-10 dòng cho từng bài (AI Gemini) để đọc lướt mà không cần mở báo.
Cách làm: máy tải trang bài báo (tôn trọng robots.txt, chậm, ít), AI đọc rồi viết lại BẰNG LỜI CỦA AI. Toàn văn bài chỉ nằm trong bộ nhớ lúc xử lý,
KHÔNG lưu và KHÔNG đăng (TĐ-08). Chặn mọi dòng có 10 từ liên tiếp trùng bài gốc. Trang vẫn kèm link bài gốc.
Cần khóa GEMINI_API_KEY. Không có khóa thì bỏ qua, trang dùng tóm tắt ngắn của báo."""
import json, os, re, time
from html.parser import HTMLParser
from urllib import robotparser
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import ai

UA = "ThienCoCac/0.1 (doc tin ca nhan; tom tat bang AI, khong luu toan van)"
BOILER = re.compile(r"đọc thêm|xem thêm|bấm vào|theo dõi .* trên|bản quyền|liên hệ quảng cáo|đăng ký nhận|nguồn ảnh|ảnh:|video:|tin liên quan|bình luận", re.I)
SYSTEM = """Bạn là biên tập viên của Thiên Cơ Các. Với mỗi bài trong danh sách, viết bản tóm tắt bằng tiếng Việt để người đọc lướt nhanh mà không cần mở báo.
QUY TẮC TUYỆT ĐỐI:
1. Chỉ dùng thông tin có trong "text" của chính bài đó. Không dùng kiến thức bên ngoài, không suy đoán, không thêm số liệu, tên người, tên tổ chức hay ngày tháng.
2. Viết bằng LỜI CỦA BẠN. Không chép nguyên văn câu của bài. Không dùng quá 8 từ liên tiếp giống bài gốc.
3. "lines": từ 7 đến 10 dòng, mỗi dòng một ý, tối đa 28 từ, theo thứ tự: chuyện gì xảy ra, ở đâu và khi nào, ai liên quan, số liệu chính, nguyên nhân, hệ quả hoặc phản ứng, điều sắp tới. Nếu bài quá ngắn không đủ ý thì viết ít dòng hơn (tối thiểu 3 dòng), không bịa thêm.
4. Bỏ qua phần không phải nội dung bài (đường dẫn đọc thêm, quảng cáo, chú thích ảnh, bình luận).
5. Chỉ trả về MỘT mảng JSON, không thêm chữ nào khác: [{"id": "...", "lines": ["...", "..."]}], mỗi bài một phần tử, đúng id đã cho."""
DEFAULTS = {"enabled": True, "per_batch": 2, "max_requests_per_run": 4, "max_pages_per_run": 12, "min_lines": 3, "max_lines": 10,
            "max_chars": 4500, "verbatim_words": 10, "top_per_type": 40, "max_age_hours": 48}


class Ex(HTMLParser):
    SKIP = {"script", "style", "nav", "footer", "aside", "noscript", "header", "form", "figure", "figcaption"}
    def __init__(self):
        super().__init__(convert_charrefs=True); self.skip = 0; self.on = False; self.buf = []; self.paras = []; self.og = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and a.get("property") == "og:image" and a.get("content"): self.og = a["content"]
        if tag in self.SKIP: self.skip += 1
        if tag == "p" and not self.skip: self.on = True; self.buf = []
    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip: self.skip -= 1
        if tag == "p" and self.on:
            t = " ".join("".join(self.buf).split()); self.on = False
            if len(t) >= 60 and not BOILER.search(t): self.paras.append(t)
    def handle_data(self, d):
        if self.on and not self.skip: self.buf.append(d)


_ROBOTS = {}
def allowed(url):
    p = urlsplit(url); host = p.scheme + "://" + p.netloc
    if host not in _ROBOTS:
        rp = robotparser.RobotFileParser()
        try:
            with urlopen(Request(host + "/robots.txt", headers={"User-Agent": UA}), timeout=15) as r:
                rp.parse(r.read().decode("utf-8", "ignore").splitlines())
        except HTTPError as e:
            if e.code == 404: rp.parse([])
            else: rp = None
        except Exception:
            rp = None
        _ROBOTS[host] = rp
    rp = _ROBOTS[host]
    return bool(rp) and rp.can_fetch(UA, url)


def fetch_text(url, max_chars=4500):
    """Trả về (văn bản bài, ảnh og:image) hoặc (None, None). Chỉ giữ trong bộ nhớ."""
    if not url.startswith(("http://", "https://")) or not allowed(url): return None, None
    with urlopen(Request(url, headers={"User-Agent": UA, "Accept-Language": "vi"}), timeout=25) as r:
        raw = r.read(1_500_000)
        m = re.search(r"charset=([\w-]+)", r.headers.get("Content-Type", ""))
    ex = Ex(); ex.feed(raw.decode(m.group(1) if m else "utf-8", "ignore"))
    text, seen = "", set()
    for t in ex.paras:
        if t in seen: continue
        seen.add(t); text += t + "\n"
        if len(text) >= max_chars: break
    return (text[:max_chars] or None), ex.og


def wlist(s): return re.findall(r"[\wÀ-ỹ]+", s.lower())
def ngrams(ws, n): return {" ".join(ws[i:i + n]) for i in range(len(ws) - n + 1)}


def check(it, r, text, cfg):
    """Hậu kiểm: đúng id, 3-10 dòng, số liệu có trong bài, tên riêng có trong bài (tin Việt), không có link, không chép nguyên văn quá 10 từ liên tiếp."""
    if not isinstance(r, dict) or r.get("id") != it["id"] or not isinstance(r.get("lines"), list): return None
    src = it["title"] + " " + text; sg = ngrams(wlist(src), int(cfg["verbatim_words"])); out = []
    for ln in r["lines"]:  # dòng nào không đạt thì bỏ riêng dòng đó, không bỏ cả bài
        if not isinstance(ln, str): continue
        ln = ln.strip().lstrip("-•* ").strip()
        if len(ln) < 15 or len(ln) > 320 or re.search(r"https?://|www\.", ln): continue
        if not ai.nums_ok(ln, src): continue
        if it.get("lang", "vi") == "vi" and not ai.names_ok(ln, src): continue
        lw = wlist(ln)
        if len(lw) >= int(cfg["verbatim_words"]) and ngrams(lw, int(cfg["verbatim_words"])) & sg: continue
        if ln not in out: out.append(ln)
        if len(out) >= int(cfg["max_lines"]): break
    return out if len(out) >= int(cfg["min_lines"]) else None


def run(items, root, now, fetch=None, sleep=time.sleep):
    fetch = fetch or fetch_text
    cfg = dict(DEFAULTS)
    try:
        with open(os.path.join(root, "ai.json"), encoding="utf-8") as f: cfg.update(json.load(f).get("long", {}))
    except Exception: pass
    acfg = ai.load_cfg(root)
    rep = {"enabled": bool(cfg["enabled"] and acfg["enabled"]), "done": 0, "failed": 0, "pending": 0, "requests": 0, "model": None, "note": ""}
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not rep["enabled"]: rep["note"] = "Đã tắt trong ai.json"; return rep
    if not key: rep["note"] = "Chưa có khóa GEMINI_API_KEY, chưa tóm tắt dài được"; return rep
    prio, best = {2: 0, 1: 1, 3: 2}, {}
    for it in items:  # các bài bị tính lỗi bởi bản cũ (quá khắt khe) được thử lại
        if it.get("long_fail") and it.get("long_v") != 2: it.pop("long_fail")
    why = {"page": 0, "check": 0, "format": 0}
    for it in sorted(items, key=lambda i: -i.get("score", 0)):  # chỉ tóm tắt dài cho các tin xếp cao nhất mỗi mục
        best[it["type"]] = best.get(it["type"], 0) + 1; it["_rank"] = best[it["type"]]
    cand = [i for i in items if not i.get("long") and i.get("long_fail", 0) < 2 and i["_rank"] <= int(cfg["top_per_type"])
            and i["url"].startswith(("http://", "https://")) and (now - ai_pdate(i["published"])).total_seconds() <= cfg["max_age_hours"] * 3600]
    cand.sort(key=lambda i: -i.get("score", 0))  # theo điểm quan trọng, vì bản tin và bản đọc xếp theo điểm
    rep["pending"] = len(cand)
    st = ai._load_state(root, now.strftime("%Y-%m-%d")); docs = []
    for it in cand[: int(cfg["max_pages_per_run"])]:
        try:
            text, og = fetch(it["url"], int(cfg["max_chars"]))
        except Exception:
            text, og = None, None
        if og and not it.get("image") and og.startswith(("http://", "https://")): it["image"] = og
        if not text or len(text) < 200: it["long_fail"] = it.get("long_fail", 0) + 1; it["long_v"] = 2; rep["failed"] += 1; why["page"] += 1
        else: docs.append((it, text))
        sleep(1.0)
    sub = {"requests": 0, "model": None, "note": ""}; per = max(1, int(cfg["per_batch"]))
    for b in range(int(cfg["max_requests_per_run"])):
        batch = docs[b * per:(b + 1) * per]
        if not batch or sub.get("_stop") or st["used"] >= int(acfg["daily_cap"]): break
        text = ai.request(acfg, key, st, [{"id": i["id"], "lang": i.get("lang", "vi"), "title": i.get("title_vi") or i["title"], "text": t} for i, t in batch], SYSTEM, sub, sleep)
        if text is None: break
        try: res = {r.get("id"): r for r in ai.parse(text) if isinstance(r, dict)}
        except Exception: res = {}
        if not res:  # AI trả sai định dạng: lỗi của lượt gọi, không tính lỗi cho bài, lượt sau thử lại
            why["format"] += len(batch); rep["failed"] += len(batch); continue
        for it, t in batch:
            out = check(it, res.get(it["id"]), t, cfg)
            if out is None: it["long_fail"] = it.get("long_fail", 0) + 1; it["long_v"] = 2; rep["failed"] += 1; why["check"] += 1
            else: it["long"], it["long_by"] = out, "AI"; rep["done"] += 1
        sleep(float(acfg["pause_seconds"]))
    ai._save_state(root, st)
    rep.update({"requests": sub["requests"], "model": sub["model"], "note": sub.get("note", "")})
    for it in items: it.pop("_rank", None)
    if rep["failed"]:
        msg = "Chưa tóm tắt được %d bài: %d bài không tải được nội dung (báo chặn hoặc bài quá ngắn), %d bài bản AI không đạt kiểm tra, %d bài AI trả sai định dạng." % (rep["failed"], why["page"], why["check"], why["format"])
        rep["note"] = (rep["note"] + " " + msg).strip()
    return rep


def ai_pdate(s):
    from datetime import datetime
    return datetime.fromisoformat(s.replace("Z", "+00:00"))
