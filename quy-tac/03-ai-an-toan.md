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
