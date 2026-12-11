# 01 - Thu Thập và Sàng Lọc

## 1. Danh mục nguồn
Mọi nguồn khai báo trong `sources.json`, mỗi nguồn có: `id`, `tên`, `url`, `bậc`, `loại tin`, `trạng thái`.

**Bậc tin cậy**
- **A - Chính thức**: cổng Chính phủ, Công báo, website bộ ngành, SJC (cho giá vàng).
- **B - Báo lớn**: các báo chính thống trong và ngoài nước.
- **C - Mạng xã hội / tổng hợp**: chỉ để biết "người ta đang nói gì", không dùng làm căn cứ xác nhận.
- **D - Chưa rõ**: không dùng.

**Điều kiện nhận nguồn mới**: có RSS hoặc cấu trúc ổn định, được phép lấy theo điều khoản, chạy thử ít nhất 7 ngày không lỗi. Chưa qua thì để trạng thái `thử nghiệm`, không đưa vào app chính.

## 2. Ba loại tin
- **Loại 1 - Thiên Hạ**: tin nóng thời sự, chính trị, chiến tranh khu vực, công nghệ.
- **Loại 2 - Pháp Lệnh**: luật, nghị định, thông tư, nghị quyết: ban hành, sửa đổi, bổ sung, thay thế, hết hiệu lực, điểm chính, dự kiến sắp tới.
- **Loại 3 - Phong Văn**: tin nhẹ, tin đang lan truyền trên báo và mạng xã hội; **cộng với một tin giá vàng SJC mỗi ngày**.

**Quy tắc phân loại**: lọc bằng quy tắc từ khóa trước (ví dụ: "nghị định", "thông tư", "có hiệu lực", "bãi bỏ" cho loại 2), AI chỉ xác nhận hoặc xử lý ca mơ hồ. Tin mơ hồ giữa hai loại thì xếp loại có mức ảnh hưởng cao hơn.

## 3. Sàng lọc
Loại bỏ: tin quảng cáo, tin giật tít không có nội dung, tin trùng, tin quá hạn lưu trữ (7 ngày), tin không đọc được nội dung.

**Khử trùng lặp**: chuẩn hóa URL (bỏ tham số theo dõi), so tiêu đề tương tự, gom các tin cùng sự kiện thành một thẻ giữ danh sách nguồn.

## 4. Giá vàng SJC
- Lấy 1 lần mỗi ngày từ nguồn SJC, đăng như một tin loại 3.
- Nếu giá lệch so với hôm trước quá ngưỡng (mặc định 3%) thì gắn cờ `cần kiểm tra`, vẫn hiển thị nhưng ghi rõ.
- Không lấy được thì hiển thị "chưa cập nhật hôm nay", **không ước lượng**.

## 5. Giới hạn khối lượng
Mỗi lần chạy chỉ gửi AI tối đa N tin đã qua lọc (N đặt trong cấu hình, theo hạn mức gói miễn phí). Tin vượt N xếp hàng cho lần sau, ưu tiên loại 2 và tin có mức ảnh hưởng cao.

## 6. Mạng xã hội trong Phong Văn (chỉ miễn phí và hợp lệ)

**Không dùng**: Facebook, TikTok, Zalo, X. Lý do: không có đường truy cập miễn phí và hợp lệ cho một app cá nhân (X tính phí theo lượng đọc; TikTok và Meta chỉ mở API dữ liệu công khai cho nhà nghiên cứu được duyệt; Zalo không có API đọc nội dung công khai của người khác). Cào dữ liệu trái TĐ-08 nên bị cấm. Cần kiểm tra lại tình trạng này định kỳ (file 06, mục 5).

**Ba đường được phép:**
1. **Thu từ chính báo**: mục tin xem nhiều, tin nóng của các báo trong nguồn bậc B.
2. **Kênh công khai làm được**: Reddit, YouTube thịnh hành, Telegram công khai, Bluesky, Mastodon, Hacker News. Mỗi kênh phải qua kiểm tra điều kiện nhận nguồn mới (mục 1) trước khi dùng. Nguồn mạng xã hội luôn là **bậc C**.
3. **Tai mắt của người dùng**: ô nhập để người dùng dán link hoặc nội dung đã thấy trên Facebook, Zalo, TikTok, X. Quy tắc:
   - Gắn nhãn **"Do người dùng cung cấp"** và độ chắc chắn mặc định `Tin đồn` cho đến khi đối chiếu được với nguồn bậc A hoặc B.
   - AI chỉ phân tích đúng nội dung được dán, không tự truy cập link.
   - Nội dung dán vào **chỉ lưu trên máy người dùng** (TĐ-09), không đưa lên repo công khai và không gửi AI trừ khi người dùng bấm yêu cầu phân tích (file 03, mục 6).
   - Hệ thống không lưu toàn văn nội dung của bên thứ ba lâu dài, chỉ lưu bản tóm tắt tự viết và link (TĐ-08).

## 7. Mỗi tin chỉ nằm ở một mục, gộp tin cùng một chuyện (cập nhật 2026-12-11)
- Một tin xuất hiện ở nhiều nguồn hoặc nhiều mục thì chỉ giữ **một thẻ**. Thứ tự ưu tiên khi trùng: Pháp Lệnh, rồi Thiên Hạ, rồi Phong Văn.
- Các tin cùng một chuyện do các báo khác nhau đưa trong vòng 36 giờ được gộp thành một thẻ, ghi "Cũng đăng: tên các báo". Tin của cùng một báo không bị gộp (có thể là bài cập nhật).
- Gộp chỉ ghi nhận số báo cùng đưa, **không tự nâng nhãn độ chắc chắn** (cần nguồn độc lập thật sự, quy tắc 02).
- Mỗi tin có điểm quan trọng theo bốn tiêu chí của chủ trang: nhiều báo cùng đưa; chính trị, chiến sự, kinh tế lớn; tiền bạc, giao thông, lương, nhà đất; luật sắp có hiệu lực. Trong từng mục, tin được xếp theo điểm rồi theo giờ đăng, tin điểm cao có nhãn "Quan trọng".
