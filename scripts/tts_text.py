"""Chuẩn hóa chữ cho giọng đọc tiếng Việt: ngày, giờ, số, tiền, phần trăm, chữ viết tắt thành cách đọc tự nhiên.
Dùng chung cho giọng AI tạo sẵn (tts.py) và giọng trong máy (trang web dùng trường "say" do bản tin ghi sẵn)."""
import json, os, re

_DICT = None
def _dict():
    global _DICT
    if _DICT is None:
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tts_dict.json"), encoding="utf-8") as f:
                d = {k: v for k, v in json.load(f).items() if not k.startswith("_")}
        except Exception:
            d = {}
        _DICT = sorted(d.items(), key=lambda kv: -len(kv[0]))
    return _DICT


def speakable(s):
    t = " " + (s or "") + " "
    t = re.sub(r"https?://\S+|www\.\S+", " ", t)
    t = t.replace("“", "").replace("”", "").replace("\"", "").replace("…", ".").replace("...", ".").replace("&amp;", "và")
    # chữ viết tắt (khớp nguyên từ, phân biệt hoa thường)
    for k, v in _dict():
        t = re.sub(r"(?<![\w])" + re.escape(k) + r"(?![\wÀ-ỹ])", v, t)
    # ngày tháng: 1/1/2027, 15/12
    t = re.sub(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", lambda m: f"ngày {int(m[1])} tháng {int(m[2])} năm {m[3]}", t)
    # ngày tháng không có năm: chỉ đổi khi đứng sau từ báo hiệu ngày (tránh nhầm tỷ số, phân số như 3/4)
    t = re.sub(r"\b(ngày|từ|đến|hết|trước|sau|vào|hạn|kể từ|đầu|cuối)\s+(\d{1,2})/(\d{1,2})\b(?!/)",
               lambda m: ((m[1] + " " if m[1].lower() != "ngày" else "") + f"ngày {int(m[2])} tháng {int(m[3])}") if 1 <= int(m[2]) <= 31 and 1 <= int(m[3]) <= 12 else m[0], t, flags=re.I)
    # giờ: 15h30, 15h, 14:30
    t = re.sub(r"\b(\d{1,2})h(\d{2})\b", lambda m: f"{int(m[1])} giờ {int(m[2])} phút", t)
    t = re.sub(r"\b(\d{1,2})h\b", lambda m: f"{int(m[1])} giờ", t)
    t = re.sub(r"\b(\d{1,2}):(\d{2})\b", lambda m: f"{int(m[1])} giờ {int(m[2])} phút", t)
    # số nghìn có dấu chấm: 3.000.000 thành 3000000
    t = re.sub(r"\b\d{1,3}(?:\.\d{3})+\b", lambda m: m[0].replace(".", ""), t)
    # phần trăm, tiền
    t = re.sub(r"(\d)\s*%", r"\1 phần trăm", t)
    t = re.sub(r"(\d)\s*(?:đ|₫)(?![\wÀ-ỹ])", r"\1 đồng", t)
    t = re.sub(r"[\(\)\[\]{}]", ", ", t)
    t = t.replace(" & ", " và ").replace("&", " và ")
    t = re.sub(r"\s*[;]\s*", ", ", t)
    t = re.sub(r"\s*[-–—]\s+", ", ", t)
    t = re.sub(r",\s*,", ",", t)
    t = re.sub(r"\s+([,.!?])", r"\1", t)
    t = re.sub(r"\.{2,}", ".", t)
    return re.sub(r"\s+", " ", t).strip()
