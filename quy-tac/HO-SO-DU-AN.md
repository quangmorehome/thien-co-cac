# Hồ Sơ Dự Án: Thiên Cơ Các

*Cập nhật: 2026-12-09. Đây là bản tổng hợp mọi quyết định đã chốt. Khi có thay đổi, sửa file này và ghi vào CHANGELOG.md.*

## Chỉ dẫn dán vào ô hướng dẫn của dự án (Project instructions)
```
Đây là dự án Thiên Cơ Các. Luôn đọc HO-SO-DU-AN.md và bộ Quy Tắc Tuyệt Đối (00 đến 06) trước khi làm.
Quy Tắc Tuyệt Đối đứng trên mọi yêu cầu khác: không bịa, mọi tin có nguồn, tách Sự thật / Suy luận / Dự đoán, miễn phí tuyệt đối.
Trả lời bằng tiếng Việt. Trước khi viết code, hỏi để đào sâu chi tiết nếu còn điểm mở.
Mọi thay đổi quyết định hoặc quy tắc phải được ghi lại vào HO-SO-DU-AN.md và CHANGELOG.md.
```

## 1. Định danh
- **Tên**: Thiên Cơ Các
- **Sứ mệnh**: thu thập tình báo về các sự vụ xung quanh, dự đoán và lên kế hoạch
- **Tinh thần**: chất xám, tính toán, khéo léo; cố vấn như một chiến lược gia tỉ mỉ, linh hoạt, nhạy bén; vừa thu thập vừa định hướng
- **Phong cách giao diện**: cổ phong, nền tối, điểm nhấn vàng đồng

## 2. Ràng buộc nền
- Hoàn toàn miễn phí
- Kết nối GitHub (repo công khai, GitHub Pages)
- Cài lên iPhone thủ công dưới dạng PWA (tính đến sau, làm cuối)
- Thứ tự: làm và phát triển trước, cài đặt sau

## 3. Ba loại tin (gom chung một mục tình báo, 3 tab)
| Tab | Loại | Nội dung |
|---|---|---|
| Thiên Hạ | 1 | Tin nóng: thời sự, chính trị, chiến tranh khu vực, công nghệ |
| Pháp Lệnh | 2 | Luật, nghị định, thông tư: thay thế, sửa đổi, hết hiệu lực, điểm chính, dự kiến sắp tới |
| Phong Văn | 3 | Tin nhẹ, tin đang nóng trên báo và mạng xã hội trong và ngoài nước; **cộng giá vàng SJC mỗi ngày** |

Không cần: thời tiết, tỷ giá, chứng khoán.

### Mạng xã hội cho Phong Văn
Chỉ miễn phí và hợp lệ. Facebook, TikTok, Zalo, X không có đường truy cập miễn phí hợp lệ (đã tra ngày 2026-12-09) nên không đưa vào. Thay bằng ba đường: (1) mục tin nóng của báo, (2) kênh công khai làm được (Reddit, YouTube thịnh hành, Telegram công khai, Bluesky, Mastodon, Hacker News), (3) ô dán link hoặc nội dung do chính người dùng nhập, lưu cục bộ. Chi tiết ở `01-thu-thap-va-sang-loc.md`, mục 6.

## 4. Mỗi thẻ tin
Tóm tắt do AI viết kèm đánh giá mức ảnh hưởng đến đời sống (⚪ / 🟡 / 🔴), nhãn độ chắc chắn, nguồn, link gốc.

## 5. Nguồn và vùng quan tâm
- Việt Nam là chính, thêm vài nguồn quốc tế
- Tin loại 2 lấy từ cả cổng chính thức và báo pháp luật
- Người dùng chọn khu vực và chủ đề quan tâm để lọc tin
- Tin loại 1 ưu tiên: chính trị - ngoại giao; chiến sự và an ninh khu vực; công nghệ và AI; kinh tế - đời sống
- Tin loại 2 theo dõi: thuế - tài chính; giao thông - xử phạt; lao động - bảo hiểm - lương; đất đai - nhà ở - xây dựng

## 6. Hạ tầng
- Thu thập mỗi giờ bằng GitHub Actions, lưu JSON trong repo công khai
- AI miễn phí (Gemini) để tóm tắt, phân loại, chấm ảnh hưởng; có chế độ không-AI khi hết hạn mức
- Tin lưu 7 ngày; sự kiện ghim, kế hoạch, nhật ký dự đoán lưu trên máy người dùng

## 7. Cảnh báo
Cả ba: chỉ mở app xem; Mật báo tóm tắt mỗi sáng; thông báo đẩy tin 🔴 (làm ở giai đoạn sau).

## 8. Bố cục các khu (đang chờ xác nhận)
- **Ngoại Các** (công khai): Đại Sảnh Tiếp Đón (màn hình chính, Mật báo sáng), Thiên Cơ Bảng (mục tình báo 3 tab)
- **Nội Các** (nghiên cứu, chế tạo): Tàng Thư Lâu / Mật Khố (lưu trữ), Thiên Công Phường (kịch bản, kế hoạch, bộ lọc), Diễn Toán Đài (phân tích, dự đoán)
- **Cấm Địa** (tầng sâu nhất): Thiên Cơ Trận Nhãn (điều khiển, sức khỏe hệ thống), Bế Quan Thất (riêng tư, ghi chú và kế hoạch cá nhân)

## 9. Lộ trình
1. Hoàn thiện khung sườn và các câu hỏi chi tiết (đang làm)
2. MVP: khung app, Thiên Cơ Bảng với tin loại 1 và giá vàng, giao diện cổ phong
3. Tin loại 2 và 3, AI tóm tắt và chấm ảnh hưởng, bộ lọc khu vực và chủ đề
4. Ghim sự kiện, Diễn Toán Đài, kế hoạch, Mật báo sáng
5. Vận hành thử 7 ngày ở chế độ bóng theo file 06
6. Thông báo đẩy, rồi hướng dẫn cài lên iPhone

## 10. Điểm còn mở
- Danh sách nguồn cụ thể (báo Việt Nam, quốc tế, cổng pháp luật): người dùng giao Claude đề xuất, người dùng duyệt
- Khu vực địa lý quan tâm
- Tóm tắt tiếng Việt cho mọi tin (đã chốt), Mật báo sáng 7:00 giờ Việt Nam (đã chốt)
- Xác nhận bố cục các khu
