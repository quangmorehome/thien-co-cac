# 05 - Vận Hành Ổn Định

## 1. Lịch chạy
- Thu thập tin: mỗi giờ.
- Giá vàng SJC: mỗi ngày một lần.
- Mật báo sáng: tạo một lần mỗi sáng từ dữ liệu có sẵn.
Lịch chạy của GitHub Actions có thể trễ vài phút đến lâu hơn, thiết kế không phụ thuộc giờ chính xác.

## 2. Trình tự một lần chạy
Lấy tin → chuẩn hóa → lọc → khử trùng → kiểm tra chéo (file 02) → AI (file 03) → hậu kiểm → ghi dữ liệu → cập nhật báo cáo sức khỏe.

## 3. Bảo vệ dữ liệu
- Ghi nguyên tử: ghi file tạm, kiểm tra hợp lệ, rồi mới thay file chính.
- Kết quả rỗng hoặc giảm bất thường (mặc định giảm hơn 70% số tin) thì **không ghi đè**, giữ bản trước và báo lỗi.
- Một nguồn lỗi không được làm hỏng cả lần chạy (cô lập từng nguồn).

## 4. Xử lý lỗi
- Thử lại tối đa 3 lần, giãn cách tăng dần.
- Nguồn lỗi liên tục 24 giờ thì chuyển trạng thái `ngủ đông`, ghi vào báo cáo.
- Có công tắc dừng khẩn trong file cấu hình: tắt AI, tắt từng nguồn, tắt toàn bộ thu thập.

## 5. Báo cáo sức khỏe (`health.json`)
Ghi: thời điểm chạy cuối, nguồn tốt/lỗi, số tin mỗi loại, số lượt AI đã dùng, các cảnh báo. App đọc file này và hiển thị "cập nhật lúc ...", đồng thời cảnh báo khi dữ liệu cũ hơn 3 giờ.

## 6. Lưu trữ
- Tin trên hệ thống giữ **7 ngày**, quá hạn tự động dọn.
- Sự kiện ghim, kế hoạch, nhật ký dự đoán lưu **trên máy người dùng**, không bị dọn theo 7 ngày. Có nút xuất/sao lưu ra file JSON, vì bộ nhớ trình duyệt trên điện thoại có thể bị xóa.
- Tránh để lịch sử commit phình to do ghi dữ liệu mỗi giờ: cân nhắc nhánh dữ liệu riêng và dọn lịch sử định kỳ.

## 7. Rủi ro hạ tầng cần kiểm tra khi triển khai
- GitHub có thể tự tắt workflow theo lịch ở repo công khai khi repo lâu không có hoạt động. Cần cơ chế phát hiện (health quá cũ) và quy trình bật lại. Xác minh với tài liệu hiện hành của GitHub khi làm.
- Hạn mức Actions, GitHub Pages và gói AI miễn phí có thể đổi. Rà lại định kỳ (file 06).
