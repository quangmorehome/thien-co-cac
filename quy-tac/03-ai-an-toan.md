# 03 - Dùng AI An Toàn (không để AI bịa)

## 1. Vai trò của AI
AI chỉ làm: tóm tắt, phân loại, chấm mức ảnh hưởng, gợi ý phân tích **từ văn bản được đưa vào**. AI không được thêm sự kiện từ "kiến thức riêng".

## 2. Prompt bắt buộc có các câu sau
- "Chỉ dùng thông tin trong văn bản dưới đây."
- "Nếu văn bản không đủ để trả lời, trả về null cho trường đó."
- "Trả về đúng JSON theo schema, không thêm chữ nào ngoài JSON."
Nhiệt độ (temperature) đặt thấp.

## 3. Đầu ra có cấu trúc
Mỗi lần gọi AI trả JSON theo schema cố định (tóm tắt, loại tin, mức ảnh hưởng, lý do, trường null nếu thiếu). Sai schema thì bỏ kết quả.

## 4. Hậu kiểm bắt buộc sau mỗi lần gọi AI
- Số, ngày, tên riêng, số hiệu trong kết quả phải có trong nguồn (xem file 02, mục 3).
- Không chứa link nào không có trong nguồn.
- Độ dài tóm tắt trong giới hạn.
- Fail: thử lại tối đa 2 lần. Vẫn fail thì dùng **tóm tắt dự phòng** (tiêu đề + câu đầu của nguồn) kèm nhãn "chưa có tóm tắt AI".

## 5. Hạn mức và chế độ không-AI
Đếm số lượt gọi mỗi ngày. Gần chạm hạn mức thì dừng AI, hệ thống chuyển sang **chế độ không-AI** (lọc bằng quy tắc, tóm tắt dự phòng). App vẫn chạy, chỉ kém thông minh hơn.

## 6. Quyền riêng tư
- Khóa API chỉ ở GitHub Secrets, không in ra log.
- Chỉ gửi AI nội dung tin công khai. **Không gửi kế hoạch hoặc ghi chú cá nhân** của người dùng trừ khi người dùng chủ động bấm yêu cầu.
- Gói miễn phí của dịch vụ AI có thể có điều khoản riêng về việc dùng dữ liệu gửi lên. Phải đọc điều khoản hiện hành trước khi gửi bất cứ thứ gì riêng tư. Mặc định là không gửi.

## 7. Dự đoán
AI được suy luận về tương lai nhưng kết quả bắt buộc mang nhãn **Dự đoán**, kèm giả định và mức khả năng (xem file 04).

## 8. Cách thực hiện hiện tại (Gemini, cập nhật 2026-12-10)
- Mã nằm ở `scripts/ai.py`, cấu hình ở `ai.json` (danh sách mô hình, cỡ lô, số lần gọi tối đa mỗi lượt chạy, hạn mức ngày tự đặt).
- Chạy trong GitHub Actions mỗi giờ, khóa lấy từ GitHub Secrets (`GEMINI_API_KEY`). Không có khóa thì tự chạy chế độ không-AI.
- Chỉ gửi tiêu đề và đoạn mô tả RSS của tin công khai. Không gửi nhật ký, tín hiệu, ghi chú hay bất kỳ dữ liệu cá nhân nào.
- Hậu kiểm tự động: đúng định dạng JSON, đúng id, mức ảnh hưởng hợp lệ, mọi con số phải có trong nguồn, tin tiếng Việt thì tên riêng phải có trong nguồn, không chứa đường link, tin loại 3 luôn là "Tham khảo", "Cần hành động" phải có căn cứ trong nguồn (hiệu lực, mức phạt, thuế, hạn...). Sai thì giữ bản dự phòng và tăng `ai_fail`; sai 2 lần thì thôi, không gọi lại.
- Hết hạn mức ngày hoặc mô hình không tồn tại: tự chuyển sang mô hình kế tiếp trong `ai.json`. Hạn mức theo phút: dừng, thử lại ở lượt sau.
- Kết quả AI được giữ qua các lượt chạy, không gọi lại cho tin đã xử lý.
- Báo cáo nằm trong `data/health.json` (mục `ai`) và hiện ở Cấm Địa.
- Chưa làm: AI đọc nhật ký cá nhân. Vì nhật ký là riêng tư, chỉ làm khi chủ trang đồng ý rõ ràng (quy tắc mục 6).

## 9. Bản tin AI: diễn biến trong ngày (cập nhật 2026-12-10)
- Mã nằm ở `scripts/digest.py`. Chạy mỗi giờ sau bước dịch và tóm tắt từng tin, ghi ra `data/digest.json`. Trang chỉ việc đọc file này nên mở vào là thấy ngay, không cần bấm nút.
- Đầu vào: tin loại 1 và 2 trong 24 giờ qua (tin tiếng Anh chỉ dùng khi đã có bản dịch), tối đa 70 tin. Cần ít nhất 5 tin. Tin loại 3 không đưa vào bản tin.
- AI chỉ làm hai việc: gom tin thành diễn biến và viết lời tổng hợp. **Dòng thời gian, giờ đăng, nguồn, link do mã tạo từ dữ liệu thật**, AI không được tự viết.
- Hậu kiểm từng diễn biến: id phải có thật, mỗi tin chỉ thuộc một diễn biến, mọi con số phải có trong các tin của diễn biến đó, tên riêng phải có trong nguồn, không có link, "Cần hành động" phải có căn cứ trong nguồn. Diễn biến sai thì bỏ riêng diễn biến đó. Không còn diễn biến nào đạt thì giữ nguyên bản tin cũ, không ghi đè (TĐ-06).
- Không gọi lại khi không có tin mới trong 3 giờ (`refresh_hours`), để tiết kiệm hạn mức miễn phí.
- Hiển thị: luôn ghi rõ "AI tổng hợp từ N tin và có thể sai", kèm giờ cập nhật; quá 3 giờ thì cảnh báo bản tin đã cũ.
- Hậu kiểm không chứng minh được việc gom nhóm và nhận định có đúng ý. Vì vậy mọi diễn biến đều kèm link bài gốc.

## 10. Bản tin tổng hợp bằng quy tắc, không cần AI (cập nhật 2026-12-11)
- Mã nằm ở `scripts/digest_local.py`. Dùng khi chưa có khóa AI hoặc AI không tạo được bản tin. Có AI thì bản tin AI (mục 9) ghi đè.
- Máy chỉ **chọn, gom và sắp xếp**: chữ trong bản tin là tiêu đề và đoạn mô tả nguyên văn của các báo, nên không thể bịa. Mức ảnh hưởng do máy chấm theo quy tắc (ngày hiệu lực, mức phạt, chủ đề, số báo cùng đưa) và trang ghi rõ như vậy.
- Độ dài bản tin theo `target_minutes` trong `ai.json` (mặc định 15 phút, tính 150 chữ mỗi phút ở tốc độ 1x).
- Đọc thành tiếng chạy hoàn toàn trên máy người dùng bằng giọng có sẵn của trình duyệt, không gửi dữ liệu đi đâu. Cần chạm một lần để bắt đầu vì trình duyệt không cho tự phát tiếng.

## 11. Giọng AI tạo sẵn (THỬ NGHIỆM, cập nhật 2026-12-11)
- Mã nằm ở `scripts/tts.py`, chuẩn hóa chữ ở `scripts/tts_text.py` và `scripts/tts_dict.json` (thêm chữ viết tắt vào file này, không cần sửa code).
- Dùng thư viện mã nguồn mở `edge-tts` để gọi giọng thần kinh tiếng Việt của Microsoft (HoaiMy nữ, NamMinh nam). **Đây là cách dùng không chính thức**, dịch vụ có thể chặn máy chủ GitHub, đổi cách gọi hoặc ngừng bất cứ lúc nào, và điều khoản sử dụng có thể không cho phép. Chỉ dùng cá nhân. Hỏng thì trang tự quay về giọng trong máy (bản tin vẫn đọc được), không ảnh hưởng gì khác.
- Chỉ gửi chữ của tin công khai (đã chuẩn hóa), không gửi dữ liệu cá nhân.
- Âm thanh không đưa vào git (tránh phình kho mã): lưu trong bộ nhớ đệm của Actions và đăng cùng trang web bằng GitHub Pages kiểu "GitHub Actions". Mỗi đoạn đặt tên theo mã băm của chữ nên chỉ tạo lại khi chữ đổi. File không còn dùng được dọn sau mỗi lượt.
- Mỗi lượt tạo tối đa `max_new_per_run` đoạn (mặc định 80), giọng nữ trước, giọng nam sau. Lỗi liên tiếp 3 lần thì dừng lượt đó.
- Trang chỉ phát file khi `digest.json` ghi rõ đoạn đó có file; file không tải được thì đoạn đó đọc bằng giọng trong máy.
- Kiểm tra bắt buộc sau khi bật: nghe thử vài tin để chắc chữ đọc đúng, và xem Cấm Địa, dòng "Giọng AI tạo sẵn".

## 12. Tóm tắt dài 7-10 dòng cho từng bài (cập nhật 2026-12-11)
- Mã nằm ở `scripts/longsum.py`, cấu hình ở mục `long` trong `ai.json`. Chạy sau cùng mỗi lượt để không chiếm hạn mức của các bước chính. Chỉ xử lý các tin xếp cao nhất mỗi mục (`top_per_type`), trong 48 giờ, ưu tiên Pháp Lệnh, rồi Thiên Hạ, rồi Phong Văn.
- Tải trang bài: kiểm tra robots.txt (cấm hoặc không đọc được thì bỏ qua), tối đa 9 trang mỗi lượt, cách nhau 1 giây, giữ tối đa 4500 ký tự đầu của phần nội dung. Lấy thêm ảnh `og:image` khi RSS không có ảnh.
- AI viết từ 7 đến 10 dòng (bài ngắn thì ít hơn, tối thiểu 3), mỗi dòng một ý. Hậu kiểm: số liệu phải có trong bài, tên riêng phải có trong bài (tin tiếng Việt), không có link, **không có dòng nào trùng bài gốc từ 10 từ liên tiếp trở lên**. Sai thì ghi `long_fail`, sai 2 lần thì thôi.
- Kết quả lưu trong `news.json` (trường `long`), giữ qua các lượt chạy, không gọi lại cho bài đã có. Không lưu toàn văn.
- Hiển thị trong ba mục: tiêu đề và ảnh của báo giữ nguyên, thay đoạn tóm tắt ngắn bằng các dòng gạch đầu dòng, kèm nhãn "Tóm tắt dài (AI)". Chưa có thì hiện tóm tắt ngắn của báo.
- Cần khóa `GEMINI_API_KEY`. Hạn mức miễn phí có thể không đủ cho mọi bài, các bài còn lại được làm dần ở các lượt sau. Tiến độ hiện ở Cấm Địa, dòng "Tóm tắt dài 7-10 dòng".

## 13. Kiểm tra khóa AI và chia tin theo mảng (cập nhật 2026-12-13)
- `scripts/ai_check.py` chạy đầu mỗi lượt: hỏi Google danh sách mô hình dùng được rồi thử một lời gọi nhỏ. Ghi `data/ai_check.json` (trạng thái, lời giải thích tiếng Việt, mã lỗi, lời nhắn đã che khóa) và `data/ai_models.json` (mô hình thật sự dùng được, ưu tiên flash-lite mới nhất bản ổn định). **Không bao giờ ghi hoặc in khóa**, chỉ ghi độ dài khóa. Kết quả hiện ở Cấm Địa, dòng "Kiểm tra khóa AI".
- Các trạng thái: no_key (GitHub chưa đưa khóa vào bước chạy), invalid_key, forbidden, quota, network, model_issue, ok. Mỗi trạng thái có hướng dẫn xử lý cụ thể bằng tiếng Việt.
- `scripts/run_all.py` gom các bước (kiểm tra khóa, thu tin, tạo giọng). File workflow chỉ gọi file này và truyền biến môi trường GEMINI_API_KEY, nên thêm bước mới không phải sửa lại workflow.
- `scripts/sectors.py`: gắn mỗi tin vào tối đa 3 mảng bằng từ khóa (định nghĩa ở `filters.json`, mục `sectors`, sửa được không cần code), thống kê (24 giờ, hôm qua, 7 ngày, số báo), đánh giá nhanh bằng quy tắc (chỉ nêu số liệu, không dự đoán), diễn biến chính của mảng. Ghi `data/sectors.json`.
- AI phân tích từng mảng (tùy chọn, cần khóa): tối đa 2 mảng mỗi lượt, chỉ dựa vào tin của mảng, hậu kiểm số liệu và tên riêng, không link, mục "cần theo dõi" chỉ gồm việc các tin đã nhắc là sắp diễn ra.
- Phân loại bằng từ khóa có sai sót; một tin có thể thuộc nhiều mảng.

## 14. Bản đọc thành tiếng: dùng tóm tắt dài, không đọc tên báo (cập nhật 2026-12-13)
- Chữ để đọc của mỗi diễn biến (trường `say` trong `digest.json`) gồm tiêu đề và **các dòng tóm tắt dài 7-10 dòng** của bài chính (hoặc của bài khác trong cùng chuyện nếu bài chính chưa có). Chưa có tóm tắt dài thì dùng tối đa 2 câu tóm tắt của báo. Trang ghi rõ số tin đã có tóm tắt dài khi bản đọc còn ngắn.
- **Không đọc tên báo.** Tên báo vẫn hiện trên trang (dòng "Báo đưa") và trong dòng thời gian có link bài gốc.
- Thứ tự mỗi lượt chạy: tóm tắt dài chạy **trước**, rồi mới dựng bản tin, nên bản tin và bản đọc luôn dùng tóm tắt của chính lượt đó. Tóm tắt dài được ưu tiên theo điểm quan trọng, vì bản tin cũng xếp theo điểm.
- Mỗi lượt xử lý tối đa 12 bài (4 lời gọi AI, mỗi lời gọi 3 bài), nên các mục đầy dần trong vài giờ đầu.
