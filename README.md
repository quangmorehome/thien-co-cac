# Thiên Cơ Các (MVP)

Bản đầu: khung app cổ phong, 3 khu, Thiên Cơ Bảng với 3 tab tin, bộ thu thập chạy mỗi giờ trên GitHub Actions. Quy tắc nằm trong `quy-tac/` và đứng trên mọi đoạn code.

## Đưa lên GitHub (miễn phí)
1. Tạo repo **công khai** trên GitHub, tải toàn bộ nội dung thư mục này lên (nhớ cả thư mục ẩn `.github`).
2. Vào **Settings → Pages**, chọn nguồn là nhánh `main`, thư mục gốc `/ (root)`.
3. Vào tab **Actions**, chọn workflow "Thu thập tin", bấm **Run workflow** để chạy lần đầu. Nếu GitHub hỏi bật Actions thì bấm bật.
4. Sau vài phút, mở địa chỉ GitHub Pages của repo. Vào Cấm Địa → Thiên Cơ Trận Nhãn để xem nguồn nào ok, nguồn nào lỗi.

## Việc đầu tiên cần làm sau lần chạy đầu
URL các nguồn trong `sources.json` được viết theo trí nhớ, chưa kiểm tra. Nguồn nào báo lỗi thì sửa hoặc xóa. Mọi nguồn đang ở trạng thái `thu-nghiem` (quy tắc 01).

## Đã có
- Thu thập RSS, lọc trường bắt buộc và ngày hợp lệ, khử trùng theo tiêu đề, giữ 7 ngày
- Lỗi nguồn không phá lần chạy; không ghi đè dữ liệu tốt bằng rỗng; ghi nguyên tử
- `data/health.json` và màn Trận Nhãn; cảnh báo khi dữ liệu cũ hơn 3 giờ
- Nhãn độ chắc chắn theo bậc nguồn; mọi thẻ có nguồn và link gốc
- Giao diện đọc nội dung ngoài bằng cách an toàn (không chèn HTML thô)

## Chưa có (làm ở các giai đoạn sau)
- AI tóm tắt tiếng Việt, dịch tin tiếng Anh, chấm mức ảnh hưởng (hiện hiển thị "chưa chấm")
- Giá vàng SJC (cần xác minh nguồn trước), nguồn bậc A cho tin luật, kiểm tra link sống
- Bộ lọc khu vực và chủ đề, ghim sự kiện, Diễn Toán Đài, Mật báo 7:00, thông báo đẩy
- Mạng xã hội và ô dán nội dung (quy tắc 01, mục 6)
- Nâng nhãn "Đã xác nhận" tự động (cần kiểm tra nguồn độc lập)

## Lưu ý vận hành (quy tắc 05)
- Mỗi giờ có thể sinh một commit dữ liệu, lịch sử repo sẽ phình dần. Cân nhắc chuyển dữ liệu sang nhánh riêng sau.
- GitHub có thể tự tắt workflow theo lịch ở repo công khai khi lâu không có hoạt động. Nếu app báo "dữ liệu cũ" nhiều ngày, vào Actions bật lại.
- Phiên bản các action (`checkout@v4`, `setup-python@v5`) nên kiểm tra lại với tài liệu GitHub hiện hành.
- Đổi file giao diện xong thì tăng số trong `sw.js` (`tcc-v1`) nếu thấy app trên điện thoại vẫn hiện bản cũ.
