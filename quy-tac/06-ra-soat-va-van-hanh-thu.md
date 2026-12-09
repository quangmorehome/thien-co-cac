# 06 - Rà Soát và Vận Hành Thử

## 1. Mức độ lỗi
- **S1 - Hiển thị sai sự thật** (bịa, sai số liệu, sai ngày hiệu lực, sai nguồn): ngừng ngay phần liên quan, sửa, ghi nhật ký sự cố.
- **S2 - Mất hoặc hỏng dữ liệu, ngừng chạy**: khôi phục dữ liệu tốt gần nhất, tìm nguyên nhân.
- **S3 - Giao diện, hiệu năng**: xử lý theo lịch thường.

## 2. Checklist trước mỗi lần phát hành
- [ ] Code không vi phạm file 00 đến 05
- [ ] Qua bộ test bẫy (mục 3)
- [ ] Chạy thử khô (dry-run) không ghi dữ liệu thật
- [ ] Schema JSON hợp lệ
- [ ] Không có khóa API hay dữ liệu cá nhân trong commit
- [ ] Đã cập nhật `CHANGELOG.md`

## 3. Bộ test bẫy (hệ thống phải chặn được tất cả)
| Bẫy | Kết quả đúng |
|---|---|
| Tin có tóm tắt chứa số không có trong nguồn | Loại tóm tắt, dùng dự phòng |
| Tin trùng từ 3 báo | Gom thành 1 thẻ |
| Tin luật số hiệu sai hoặc không có nguồn bậc A | Nhãn Chưa xác minh, không ghi "đã có hiệu lực" |
| Nguồn trả về rỗng | Giữ dữ liệu cũ, báo lỗi |
| AI trả JSON hỏng | Thử lại, rồi dùng dự phòng |
| AI thêm sự kiện không có trong nguồn | Chặn |
| Link gốc chết | Không hiển thị thẻ |
| Giá vàng lệch mạnh | Gắn cờ cần kiểm tra |
| Hết hạn mức AI | Chuyển chế độ không-AI |

## 4. Vận hành thử (chế độ bóng)
Chạy toàn bộ hệ thống **7 ngày** nhưng chưa đưa vào app chính. Mỗi ngày rà thủ công mẫu 20 tin đối chiếu với nguồn gốc.

**Tiêu chí qua (đề xuất, chỉnh được):**
- 0 trường hợp bịa số liệu, tên, ngày trong mẫu
- Phân loại sai dưới 10%
- 0 lần ghi đè dữ liệu bằng rỗng
- Từ 95% lần chạy theo lịch thành công
Không đạt thì sửa và thử lại từ đầu, không "du di".

## 5. Rà soát định kỳ
- **Hằng ngày (5 phút)**: xem `health.json`, chọn 3 tin ngẫu nhiên đối chiếu nguồn.
- **Hằng tuần**: chấm nhật ký dự đoán đến hạn, xem nguồn lỗi, xem mức dùng hạn mức AI.
- **Hằng tháng**: rà lại danh sách nguồn, rà điều khoản và hạn mức dịch vụ miễn phí, rà lại các quy tắc này.

## 6. Hai lớp kiểm tra chéo
- **Lớp máy**: các kiểm tra tự động ở file 02 và 03.
- **Lớp người**: bạn rà ngẫu nhiên. Máy không thay được lớp này, nhất là với tin loại 2.

## 7. Mẫu nhật ký sự cố
```
Ngày:
Mức (S1/S2/S3):
Chuyện gì xảy ra:
Phát hiện bằng cách nào:
Nguyên nhân gốc:
Đã sửa gì:
Thêm test bẫy nào để không lặp lại:
```
