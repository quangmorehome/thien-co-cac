"""Một lệnh chạy toàn bộ: kiểm tra khóa AI, thu thập và tạo bản tin, tạo giọng AI (thử nghiệm).
File workflow chỉ cần gọi file này, nên sau này thêm bước mới không phải sửa lại collect.yml."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def main():
    import ai_check
    try:
        ai_check.main()
    except Exception as e:  # kiểm tra lỗi không được làm hỏng việc thu tin
        print("Kiểm tra khóa AI bị lỗi, bỏ qua:", str(e)[:120])
    import collect
    collect.main()
    try:
        import gold
        gold.main()
    except Exception as e:
        print("Giá vàng bỏ qua:", str(e)[:120])
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "edge-tts"], check=False, timeout=240)
        import tts
        tts.build()
    except Exception as e:
        print("Giọng AI bỏ qua:", str(e)[:120])


if __name__ == "__main__":
    main()
