"""Thiên Cơ Các - bước AI (Gemini): dịch tiêu đề tiếng Anh, tóm tắt tiếng Việt, chấm mức ảnh hưởng.
Tuân theo quy-tac/03-ai-an-toan.md: chỉ dùng văn bản được đưa vào, hậu kiểm bắt buộc, lỗi thì dùng bản dự phòng.
Khóa API chỉ đọc từ biến môi trường GEMINI_API_KEY (GitHub Secrets), không bao giờ in ra log.
Chỉ gửi tin công khai (tiêu đề và đoạn mô tả của RSS). Không gửi bất kỳ dữ liệu cá nhân nào."""
import json, os, re, time
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
IMPACTS = ("Tham khảo", "Nên biết", "Cần hành động")
ACTION_WORDS = re.compile(r"hiệu lực|xử phạt|mức phạt|thuế|lệ phí|\bphí\b|hạn|từ ngày|bắt buộc|phải|deadline|fine|tax|effective", re.I)
DEFAULTS = {"enabled": True, "models": ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite"], "batch": 8,
            "max_requests_per_run": 3, "daily_cap": 150, "pause_seconds": 6}

SYSTEM = """Bạn là biên tập viên của Thiên Cơ Các. Với mỗi bài trong danh sách, hãy viết bằng tiếng Việt.
QUY TẮC TUYỆT ĐỐI:
1. Chỉ dùng thông tin có trong "title" và "text" của chính bài đó. Không dùng kiến thức bên ngoài, không suy đoán, không thêm số liệu, tên người, tên tổ chức hay ngày tháng.
2. Nếu "lang" khác "vi": dịch tiêu đề sang tiếng Việt vào "title_vi". Nếu "lang" là "vi": "title_vi" là null.
3. "summary": 1 đến 2 câu tiếng Việt, tối đa 240 ký tự, chỉ nêu điều bài nói. Nếu nội dung quá ít để tóm tắt thì "summary" là null.
4. "impact" là đúng một trong ba giá trị: "Tham khảo", "Nên biết", "Cần hành động".
   - "Cần hành động": bài nêu hạn chót, nghĩa vụ hoặc chi phí trực tiếp cho người dân (ví dụ quy định mới có hiệu lực kèm ngày, mức phạt, thuế).
   - "Nên biết": thay đổi chính sách hoặc diễn biến có thể ảnh hưởng gián tiếp tới đời sống.
   - "Tham khảo": mọi trường hợp còn lại. Khi không chắc chắn, chọn "Tham khảo".
5. "impact_reason": một câu ngắn bám vào nội dung bài, giải thích mức đã chọn.
6. Chỉ trả về MỘT mảng JSON, không thêm chữ nào khác: [{"id": "...", "title_vi": ..., "summary": ..., "impact": "...", "impact_reason": "..."}], mỗi bài một phần tử, đúng id đã cho."""


class DailyLimit(Exception): pass
class ModelGone(Exception): pass
class RateLimit(Exception): pass
class Fatal(Exception): pass
class Transient(Exception): pass


def short(msg):
    """Rút gọn thông báo lỗi của Google, che mọi thứ giống khóa API (không bao giờ để khóa lọt vào nhật ký hay dữ liệu)."""
    return re.sub(r"\s+", " ", re.sub(r"AIza[\w-]{10,}", "[khóa]", msg or ""))[:140]


def load_cfg(root):
    cfg = dict(DEFAULTS)
    try:
        with open(os.path.join(root, "ai.json"), encoding="utf-8") as f:
            cfg.update({k: v for k, v in json.load(f).items() if k in DEFAULTS})
    except Exception:
        pass
    try:  # mô hình đã được bước kiểm tra xác nhận là có thật thì ưu tiên dùng trước
        with open(os.path.join(root, "data", "ai_models.json"), encoding="utf-8") as f:
            found = [m for m in json.load(f).get("models", []) if isinstance(m, str)]
        if found:
            cfg["models"] = found + [m for m in cfg["models"] if m not in found]
    except Exception:
        pass
    return cfg


def call(model, key, payload, timeout=150, system=None):
    body = {"systemInstruction": {"parts": [{"text": system or SYSTEM}]},
            "contents": [{"role": "user", "parts": [{"text": json.dumps(payload, ensure_ascii=False)}]}],
            "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"}}
    req = Request(API.format(model=model), data=json.dumps(body).encode("utf-8"),
                  headers={"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read())
    except HTTPError as e:
        msg = ""
        try:
            msg = e.read().decode("utf-8", "ignore")[:400]
        except Exception:
            pass
        low = msg.lower()
        if e.code == 429:
            raise (DailyLimit if "perday" in low.replace(" ", "") else RateLimit)("429 " + short(msg))
        if e.code == 400 and ("api key not valid" in low or "api_key_invalid" in low):
            raise Fatal("400 khóa không hợp lệ: " + short(msg))
        if e.code in (404, 400) and ("not found" in low or "not supported" in low or e.code == 404):
            raise ModelGone("%s %s" % (e.code, short(msg)))
        if e.code in (401, 403):
            raise Fatal("%s %s" % (e.code, short(msg)))
        raise Transient("%s %s" % (e.code, short(msg)))
    except (URLError, TimeoutError, OSError):
        raise Transient("mạng")
    try:
        parts = data["candidates"][0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts if not p.get("thought"))
    except Exception:
        raise Transient("phản hồi rỗng")


def parse(text):
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    data = json.loads(t)
    if isinstance(data, dict):
        data = data.get("items") or data.get("results") or []
    if not isinstance(data, list):
        raise ValueError("không phải mảng")
    return data


def parse_obj(text):
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    data = json.loads(t)
    if not isinstance(data, dict):
        raise ValueError("không phải đối tượng")
    return data


NUM = re.compile(r"\d[\d.,]*\d|\d")
def _n(x): return re.sub(r"[.,]", "", x)
def nums_ok(out, src):
    have = {_n(n) for n in NUM.findall(src)}
    return all(_n(n) in have for n in NUM.findall(out or ""))

def names_ok(out, src):
    """Tin tiếng Việt: mọi chữ viết hoa giữa câu (tên riêng) phải có trong văn bản nguồn."""
    low = src.lower()
    for sent in re.split(r"(?<=[.!?])\s+", out or ""):
        for w in re.findall(r"[\wÀ-ỹ]+", sent)[1:]:
            if len(w) > 1 and w[0].isupper() and w.lower() not in low:
                return False
    return True


def check(it, r, src):
    """Hậu kiểm bắt buộc (quy tắc 02 mục 3, quy tắc 03 mục 4). Trả về dict đã làm sạch hoặc None."""
    if not isinstance(r, dict) or r.get("id") != it["id"]:
        return None
    s, tv, imp, rs = r.get("summary"), r.get("title_vi"), r.get("impact"), r.get("impact_reason")
    if imp not in IMPACTS or not isinstance(rs, str) or not rs.strip() or len(rs) > 220:
        return None
    for v in (s, tv):
        if v is not None and (not isinstance(v, str) or re.search(r"https?://|www\.", v)):
            return None
    if s is not None:
        s = s.strip()
        if len(s) > 300 or not nums_ok(s, src) or (it.get("lang", "vi") == "vi" and not names_ok(s, src)):
            return None
    if tv is not None:
        tv = tv.strip()
        if len(tv) > 300 or not nums_ok(tv, it["title"]):
            return None
    if it.get("lang", "vi") == "vi":
        tv = None
    if it["type"] == 3:
        imp = "Tham khảo"
    if imp == "Cần hành động" and not ACTION_WORDS.search(src):
        imp = "Nên biết"
    return {"summary": s or None, "title_vi": tv or None, "impact": imp, "impact_reason": rs.strip()}


def _load_state(root, today):
    try:
        with open(os.path.join(root, "data", "ai_state.json"), encoding="utf-8") as f:
            st = json.load(f)
    except Exception:
        st = {}
    if st.get("date") != today:
        st = {"date": today, "used": 0, "exhausted": []}
    return st


def _save_state(root, st):
    p = os.path.join(root, "data", "ai_state.json")
    with open(p + ".tmp", "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False)
    os.replace(p + ".tmp", p)


def request(cfg, key, st, payload, system, rep, sleep):
    """Gọi AI, tự thử các mô hình trong ai.json. Trả về văn bản hoặc None. Cập nhật st (hạn mức) và rep (báo cáo)."""
    for model in [m for m in cfg["models"] if m not in st["exhausted"]]:
        try:
            st["used"] += 1; rep["requests"] += 1
            text = call(model, key, payload, system=system); rep["model"] = model
            return text
        except (DailyLimit, ModelGone):
            st["exhausted"].append(model)
        except RateLimit:
            sleep(20)
            try:
                text = call(model, key, payload, system=system); rep["model"] = model
                return text
            except Exception:
                rep["note"] = "Chạm giới hạn số lần gọi mỗi phút, thử lại ở lần sau"; rep["_stop"] = True; return None
        except Fatal as e:
            rep["note"] = "Khóa API bị từ chối: %s. Xem mục Kiểm tra khóa AI ở Cấm Địa." % e; rep["_stop"] = True; return None
        except Transient as e:
            if str(e)[:3] not in ("500", "502", "503", "504"):
                rep["note"] = "Lỗi tạm thời khi gọi AI: %s" % e; rep["_stop"] = True; return None
            sleep(15)
            try:
                st["used"] += 1; rep["requests"] += 1
                text = call(model, key, payload, system=system); rep["model"] = model
                return text
            except Exception:
                continue   # mô hình này đang quá tải, thử mô hình kế tiếp
    if not rep.get("note"):
        rep["note"] = "Mọi mô hình trong ai.json đều hết hạn mức hoặc không dùng được"
    return None


def enrich(items, root, now, sleep=time.sleep):
    """Bổ sung AI cho các tin chưa xử lý. Sửa trực tiếp trên danh sách items. Trả về báo cáo cho health.json."""
    cfg = load_cfg(root)
    rep = {"enabled": bool(cfg["enabled"]), "key": False, "model": None, "requests": 0, "done": 0, "failed": 0, "note": ""}
    if not cfg["enabled"]:
        rep["note"] = "Đã tắt trong ai.json"
        return rep
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    rep["key"] = bool(key)
    if not key:
        rep["note"] = "Chưa có khóa GEMINI_API_KEY, đang chạy chế độ không-AI"
        return rep
    st = _load_state(root, now.strftime("%Y-%m-%d"))
    order = {2: 0, 1: 1, 3: 2}
    todo = [i for i in items if not i.get("ai_done") and i.get("ai_fail", 0) < 2]
    todo.sort(key=lambda i: i["published"], reverse=True)
    todo.sort(key=lambda i: order.get(i["type"], 3))
    size = max(1, int(cfg["batch"]))
    for b in range(int(cfg["max_requests_per_run"])):
        batch = todo[b * size:(b + 1) * size]
        if not batch or rep.get("_stop"):
            break
        if st["used"] >= int(cfg["daily_cap"]):
            rep["note"] = "Đã chạm hạn mức trong ngày do mình đặt (daily_cap)"
            break
        payload = [{"id": i["id"], "lang": i.get("lang", "vi"), "type": i["type"], "title": i["title"],
                    "text": (i.get("src") or i.get("summary") or "")[:600]} for i in batch]
        text = request(cfg, key, st, payload, SYSTEM, rep, sleep)
        if text is None:
            break
        try:
            results = {r.get("id"): r for r in parse(text) if isinstance(r, dict)}
        except Exception:
            results = {}
        for it in batch:
            src = it["title"] + " " + (it.get("src") or it.get("summary") or "")
            out = check(it, results.get(it["id"]), src)
            if out is None:
                it["ai_fail"] = it.get("ai_fail", 0) + 1; rep["failed"] += 1
                continue
            it["ai_done"] = True; it["ai_model"] = rep["model"]
            it["impact"], it["impact_reason"] = out["impact"], out["impact_reason"]
            if out["title_vi"]: it["title_vi"] = out["title_vi"]
            if out["summary"]: it["summary"], it["summary_by"] = out["summary"], "AI"
            it.pop("src", None); rep["done"] += 1
        sleep(float(cfg["pause_seconds"]))
    _save_state(root, st)
    rep.pop("_stop", None)
    return rep
