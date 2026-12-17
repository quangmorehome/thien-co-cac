"""Thiên Cơ Các - kiểm tra khóa AI mỗi lượt chạy và báo NGUYÊN NHÂN bằng tiếng Việt (hiện ở Cấm Địa).
Không bao giờ ghi hay in khóa; chỉ ghi độ dài khóa, mã lỗi và lời giải thích đã che khóa.
Hỏi Google danh sách mô hình đang dùng được rồi lưu vào data/ai_models.json để các bước AI chọn đúng tên mô hình."""
import json, os, re
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import ai

LIST_URL = "https://generativelanguage.googleapis.com/v1beta/models?pageSize=200"
EXCLUDE = re.compile(r"embed|image|tts|live|audio|vision|robot|computer|imagen|veo|exp|learnlm|gemma|aqa|native", re.I)
HELP = {
    "no_key": "GitHub chưa đưa khóa vào bước chạy (khóa đang trống). Hãy kiểm tra ba điều: (1) tên secret phải đúng là GEMINI_API_KEY, viết hoa, có gạch dưới; (2) phải thêm ở Settings, Secrets and variables, Actions, mục Repository secrets (không phải Variables, không phải Dependabot); (3) file .github/workflows/collect.yml phải có dòng GEMINI_API_KEY.",
    "invalid_key": "Google từ chối khóa: khóa sai, thiếu hoặc thừa ký tự, hoặc đã bị xóa. Hãy tạo khóa mới ở aistudio.google.com rồi sửa secret GEMINI_API_KEY (dán lại, không để thừa dấu cách hay xuống dòng).",
    "forbidden": "Khóa đúng định dạng nhưng chưa được phép dùng Gemini API. Hãy tạo khóa mới ở aistudio.google.com (trong một dự án đã bật Gemini API) rồi cất lại.",
    "quota": "Khóa hoạt động nhưng đã hết hạn mức miễn phí, hoặc khu vực của bạn chưa được cấp hạn mức miễn phí. Chờ sang ngày mới hoặc tạo khóa ở dự án khác.",
    "network": "Máy chủ GitHub chưa kết nối được tới Google lúc này. Thử lại ở lượt chạy sau.",
    "model_issue": "Khóa đúng nhưng mô hình thử chưa gọi được. Máy sẽ tự thử các mô hình khác ở lượt sau.",
    "ok": "Khóa hoạt động. AI sẽ chạy ở các lượt thu thập tiếp theo.",
}


def ver(n):
    m = re.search(r"gemini-(\d+(?:\.\d+)?)", n)
    return float(m.group(1)) if m else 0.0


def rank(models):
    """Chọn các mô hình gọi được generateContent, ưu tiên bản flash-lite, mới nhất, ổn định (không preview)."""
    names = [m["name"].split("/", 1)[-1] for m in models if "generateContent" in m.get("supportedGenerationMethods", [])]
    ok = [n for n in names if n.startswith("gemini-") and not EXCLUDE.search(n) and "pro" not in n]
    key = lambda n: ("preview" in n, -ver(n), n)
    return (sorted([n for n in ok if "flash-lite" in n], key=key) + sorted([n for n in ok if "flash" in n and "flash-lite" not in n], key=key))[:6]


def get(req):
    with urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def classify(code, msg):
    low = (msg or "").lower()
    if code == 400 and ("api key not valid" in low or "api_key_invalid" in low): return "invalid_key"
    if code in (401, 403): return "forbidden" if "permission" in low or "not been used" in low or "disabled" in low or code == 403 else "invalid_key"
    if code == 429: return "quota"
    return "model_issue"


def run(root, now=None):
    now = now or datetime.now(timezone.utc)
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    out = {"updated": now.isoformat(), "key_present": bool(key), "key_length": len(key), "status": "", "message": "", "detail": "", "http": None, "models": [], "tested": None}
    def fin(status, detail="", http=None):
        out.update(status=status, message=HELP[status], detail=detail, http=http)
        if status == "invalid_key" and len(key) not in range(30, 60): out["message"] += " (Khóa của bạn dài %d ký tự, khóa Google thường khoảng 39 ký tự, có thể bị thiếu hoặc thừa.)" % len(key)
        with open(os.path.join(root, "data", "ai_check.json"), "w", encoding="utf-8") as f: json.dump(out, f, ensure_ascii=False, indent=1)
        print("Kiểm tra khóa AI:", status, http or "", detail[:100])
        return out
    if not key: return fin("no_key")
    hdr = {"x-goog-api-key": key, "Content-Type": "application/json"}
    try:
        models = rank(get(Request(LIST_URL, headers=hdr)).get("models", []))
    except HTTPError as e:
        msg = e.read().decode("utf-8", "ignore") if hasattr(e, "read") else ""
        return fin(classify(e.code, msg), ai.short(msg), e.code)
    except (URLError, TimeoutError, OSError):
        return fin("network")
    out["models"] = models
    if models:
        with open(os.path.join(root, "data", "ai_models.json"), "w", encoding="utf-8") as f: json.dump({"updated": now.isoformat(), "models": models}, f, ensure_ascii=False)
    for m in models[:3]:
        try:
            body = {"contents": [{"role": "user", "parts": [{"text": "Trả lời đúng một chữ: ok"}]}], "generationConfig": {"maxOutputTokens": 16, "temperature": 0}}
            r = get(Request(ai.API.format(model=m), data=json.dumps(body).encode(), headers=hdr))
            if r.get("candidates"):
                out["tested"] = m; return fin("ok", "mô hình %s trả lời được" % m, 200)
        except HTTPError as e:
            msg = e.read().decode("utf-8", "ignore") if hasattr(e, "read") else ""
            st = classify(e.code, msg)
            if st in ("quota", "invalid_key", "forbidden"): return fin(st, ai.short(msg), e.code)
        except (URLError, TimeoutError, OSError):
            return fin("network")
    return fin("model_issue", "danh sách mô hình: " + (", ".join(models) or "trống"))


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(os.path.join(root, "data"), exist_ok=True)
    return run(root)


if __name__ == "__main__":
    main()
