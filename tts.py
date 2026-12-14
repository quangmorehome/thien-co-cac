"""Thiên Cơ Các - giọng AI tạo sẵn (THỬ NGHIỆM). Đọc data/digest.json, tạo file âm thanh cho từng diễn biến bằng giọng thần kinh
tiếng Việt của Microsoft (HoaiMy nữ, NamMinh nam) qua thư viện mã nguồn mở edge-tts, rồi ghi tham chiếu vào digest.json.
LƯU Ý: edge-tts dùng dịch vụ đọc của trình duyệt Edge theo cách KHÔNG chính thức, có thể bị chặn hoặc đổi bất cứ lúc nào.
Hỏng thì trang tự quay về giọng trong máy. Chỉ gửi chữ của tin công khai. File âm thanh không đưa vào git, chỉ nằm trong bản đăng trang."""
import asyncio, hashlib, json, os, time
from tts_text import speakable

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICES = {"nu": ("vi-VN-HoaiMyNeural", "HoaiMy"), "nam": ("vi-VN-NamMinhNeural", "NamMinh")}
FIXED = {"intro": "Đây là bản tin tổng hợp của Thiên Cơ Các.",
         "sec1": "Mục Thiên Hạ: tin nóng trong nước và thế giới.",
         "sec2": "Mục Pháp Lệnh: luật và quy định mới.",
         "sec3": "Mục Phong Văn: tin nhẹ và chuyện được nhiều người quan tâm.",
         "imp": "Tin quan trọng.",
         "outro": "Hết bản tin. Chi tiết từng tin và đường dẫn bài gốc có trên trang."}


def seg_id(text):
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:12]


def cfg_of(root):
    c = {"enabled": True, "voices": ["nu", "nam"], "max_new_per_run": 80, "rate": "+0%", "retries": 2, "pause": 0.3}
    try:
        with open(os.path.join(root, "ai.json"), encoding="utf-8") as f:
            c.update(json.load(f).get("audio", {}))
    except Exception:
        pass
    return c


def default_synth(text, voice, path, rate):
    import edge_tts
    async def go():
        await edge_tts.Communicate(text, voice, rate=rate).save(path)
    asyncio.run(go())


def build(root=ROOT, synth=default_synth, sleep=time.sleep):
    c = cfg_of(root)
    rep = {"status": "skipped", "new": 0, "have": 0, "failed": 0, "note": ""}
    dpath = os.path.join(root, "data", "digest.json")
    if not c["enabled"]:
        rep["note"] = "Đã tắt trong ai.json"; return finish(root, rep)
    try:
        with open(dpath, encoding="utf-8") as f:
            d = json.load(f)
    except Exception:
        rep["note"] = "Chưa có bản tin"; return finish(root, rep)
    stories = d.get("stories") or []
    if not stories:
        rep["note"] = "Bản tin trống"; return finish(root, rep)
    jobs = [("intro", FIXED["intro"]), ("outro", FIXED["outro"]), ("imp", FIXED["imp"]), ("sec1", FIXED["sec1"]), ("sec2", FIXED["sec2"]), ("sec3", FIXED["sec3"])]
    for s in stories:
        s["aid"] = seg_id(speakable(s.get("say") or s["title"] + ". " + s["summary"]))
    fixed = {k: seg_id(t) for k, t in FIXED.items()}
    texts = {seg_id(t): t for _, t in jobs}
    texts.update({s["aid"]: (s.get("say") or s["title"] + ". " + s["summary"]) for s in stories})
    order = [fixed["intro"], fixed["imp"], fixed["outro"], fixed["sec1"], fixed["sec2"], fixed["sec3"]] + [s["aid"] for s in stories]
    budget = int(c["max_new_per_run"]); err = ""
    for v in c["voices"]:
        if v not in VOICES: continue
        os.makedirs(os.path.join(root, "audio", v), exist_ok=True)
        for i in order:
            p = os.path.join(root, "audio", v, i + ".mp3")
            if os.path.exists(p) and os.path.getsize(p) > 1000: continue
            if budget <= 0: break
            ok = False
            for k in range(int(c["retries"]) + 1):
                try:
                    synth(speakable(texts[i]), VOICES[v][0], p + ".tmp", c["rate"])
                    if os.path.getsize(p + ".tmp") > 1000:
                        os.replace(p + ".tmp", p); ok = True; break
                except Exception as e:
                    err = str(e)[:120]; sleep(1.5)
            if os.path.exists(p + ".tmp"): os.remove(p + ".tmp")
            if ok: rep["new"] += 1; budget -= 1
            else:
                rep["failed"] += 1
                if rep["failed"] >= 3: break   # dịch vụ đang chặn hoặc lỗi, thôi, đừng thử mãi
            sleep(float(c["pause"]))
        if rep["failed"] >= 3: break
    have = {}
    for v in c["voices"]:
        if v in VOICES:
            dv = os.path.join(root, "audio", v); have[v] = {f[:-4] for f in os.listdir(dv) if f.endswith(".mp3")} if os.path.isdir(dv) else set()
    for s in stories:
        s["audio"] = [v for v in have if s["aid"] in have[v]]
    d["audio"] = {"base": "audio/", "voices": {v: VOICES[v][1] for v in have}, "fixed": {k: fixed[k] for k in FIXED}, "fixed_ok": [v for v in have if all(fixed[k] in have[v] for k in FIXED)]}
    keep = set(fixed.values()) | {s["aid"] for s in stories}
    for v in have:  # dọn file không còn dùng để kho lưu trữ nhỏ gọn
        for i in have[v] - keep: os.remove(os.path.join(root, "audio", v, i + ".mp3"))
    rep["have"] = sum(len(s["audio"]) for s in stories)
    with open(dpath + ".tmp", "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(dpath + ".tmp", dpath)
    anyfile = any(have.values())
    full = all(len(s["audio"]) == len(have) for s in stories) and bool(have)
    rep["status"] = "ok" if full and not rep["failed"] else "partial" if anyfile else "failed"
    if rep["failed"]: rep["note"] = "Một số đoạn chưa tạo được (%s). Trang dùng giọng trong máy cho các đoạn đó." % (err or "dịch vụ giọng không trả lời")
    return finish(root, rep)


def finish(root, rep):
    hp = os.path.join(root, "data", "health.json")
    try:
        with open(hp, encoding="utf-8") as f: h = json.load(f)
        h.setdefault("ai", {})["audio"] = rep
        with open(hp + ".tmp", "w", encoding="utf-8") as f: json.dump(h, f, ensure_ascii=False, indent=1)
        os.replace(hp + ".tmp", hp)
    except Exception:
        pass
    print("giọng AI:", rep)
    return rep


if __name__ == "__main__":
    build()
