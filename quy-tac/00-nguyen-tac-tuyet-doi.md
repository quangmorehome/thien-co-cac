# 00 - Nguyên Tắc Tuyệt Đối

Các điều dưới đây không có ngoại lệ. Vi phạm một điều là lỗi nghiêm trọng nhất (mức S1, xem file 06).

**TĐ-01. Không bịa.**
Không tạo ra sự kiện, số liệu, trích dẫn, tên người, ngày tháng, số hiệu văn bản hay đường link mà dữ liệu nguồn không có.

**TĐ-02. Mọi thông tin phải có nguồn.**
Mỗi thẻ tin hiển thị: tên nguồn, link gốc, thời điểm đăng, thời điểm app lấy về. Không có nguồn thì không hiển thị.

**TĐ-03. Tách ba tầng, không trộn.**
- **Sự thật**: có trong nguồn, ghi kèm nguồn.
- **Suy luận**: rút ra từ sự thật, nêu rõ căn cứ.
- **Dự đoán**: nhìn về tương lai, kèm giả định, mức khả năng và thời hạn.
Mỗi tầng có nhãn riêng trên giao diện.

**TĐ-04. Mọi tin có nhãn độ chắc chắn.**
`Tin đồn` / `Chưa xác minh` / `Đã xác nhận` / `Chính thức`. Mặc định là `Chưa xác minh`. Muốn nâng nhãn phải đạt điều kiện ở file 02.

**TĐ-05. Không đủ dữ liệu thì nói "chưa đủ dữ liệu".**
Không đoán cho đầy chỗ trống. Trường không có giá trị thì để trống hoặc ghi rõ "không có".

**TĐ-06. Lỗi thì giữ dữ liệu tốt cũ.**
Không bao giờ ghi đè dữ liệu tốt bằng dữ liệu rỗng hoặc hỏng. App hiển thị "dữ liệu từ lúc ..." để người dùng biết độ cũ.

**TĐ-07. Miễn phí tuyệt đối.**
Không dịch vụ trả phí, không thẻ tín dụng. Vượt hạn mức gói miễn phí thì hệ thống tự giảm hoặc dừng tính năng đó, không nâng cấp.

**TĐ-08. Chỉ dùng nguồn công khai, đúng điều khoản.**
Tôn trọng robots.txt và điều khoản của từng trang. Không vượt đăng nhập. Không chép toàn văn bài báo: chỉ lưu tiêu đề, tóm tắt tự viết và link gốc.

**TĐ-09. Bí mật cá nhân không lên repo công khai.**
Khóa API chỉ nằm trong GitHub Secrets. Sự kiện ghim, kế hoạch, ghi chú chỉ lưu trên máy người dùng. Repo là công khai nên mọi thứ commit đều ai cũng đọc được.

**TĐ-10. Khuyến nghị chỉ để tham khảo.**
Nội dung về luật, tài chính, sức khỏe luôn kèm dòng "tham khảo, không thay thế chuyên gia". App không đưa lời khuyên chắc chắn trong các lĩnh vực này.

**TĐ-11. Mọi thay đổi quy tắc phải được ghi lại.**
Ghi vào `CHANGELOG.md`: ngày, nội dung, lý do.

**Bổ sung cho TĐ-08 (2026-12-11): tóm tắt dài của từng bài.**
Máy được tải trang bài báo để AI đọc và viết lại bản tóm tắt 7 đến 10 dòng **bằng lời của AI**, với bốn điều kiện: (1) tôn trọng robots.txt, tải chậm và ít; (2) toàn văn bài chỉ nằm trong bộ nhớ lúc xử lý, không lưu, không đăng; (3) chặn mọi dòng có từ 10 từ liên tiếp trùng bài gốc; (4) luôn kèm link bài gốc. Không có khóa AI thì không làm, không dùng cách trích câu từ bài để thay thế.
