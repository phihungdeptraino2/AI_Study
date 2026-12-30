---
name: travel-planning
description: Lập và điều chỉnh lịch trình du lịch theo điểm đến, số ngày, ngân sách và sở thích. Luôn đọc skill này trước khi trả lời khi người dùng muốn lên lịch một chuyến đi, ước tính chi phí chuyến đi, hoặc sửa một lịch trình đã có, kể cả khi yêu cầu ngắn hay còn thiếu thông tin. Không dùng để đặt vé, đặt phòng, thanh toán, hay hỏi thời tiết của một nơi mà không nói sẽ đi.
---

# Travel Planning

Làm theo thứ tự. Chỉ sang bước sau khi đạt điều kiện của bước trước.

1. **Tiếp nhận.** Ghi lại điểm đến, nơi xuất phát, số ngày, số người, ngân sách, sở thích. Yêu cầu sửa lịch đã có thì sang bước 8.
2. **Kiểm tra đầu vào.** Số ngày, số người, ngân sách phải lớn hơn 0, ngày đi không ở quá khứ, các yêu cầu không mâu thuẫn. Sai thì nêu chỗ sai, hỏi lại và dừng.
3. **Tìm chỗ còn thiếu.** Bắt buộc có: điểm đến, nơi xuất phát, số ngày, số người, ngân sách. Thiếu thì hỏi **một lượt**, tối đa 4 câu, rồi **dừng chờ trả lời, chưa lập lịch**. Người dùng nói "tùy bạn" thì được tự chọn và phải ghi rõ là giả định.
4. **Tra cứu** bằng `search_places`. Đủ địa điểm thì sang bước 5. Lỗi thì xem "Khi có lỗi".
5. **Lập lịch.** Gom nơi gần nhau vào cùng ngày, không xếp một nơi hai lần, không quá số địa điểm mỗi ngày mà người dùng muốn (mặc định 4).
6. **Kiểm tra bằng `check_plan`** (xem "Vòng kiểm tra"). Đạt thì trả kết quả.
7. **Trả kết quả và hỏi phản hồi:** giả định, lịch từng ngày, bảng chi phí và tổng tiền lấy từ `check_plan`, rồi hỏi "Bạn muốn đổi gì không?". Người dùng đồng ý thì kết thúc.
8. **Điều chỉnh theo phản hồi.** Mơ hồ thì hỏi một câu. Rõ thì làm luôn:
   - Đổi điểm đến, ngày, số người: về bước 2. Cần loại địa điểm mới: về bước 4. Đổi nhịp độ, bớt hoặc đổi chỗ: về bước 5. Đổi ngân sách: về bước 6.
   - Chỉ sửa phần liên quan. Bớt địa điểm thì **chỉ bỏ, không thay bằng nơi khác**.
   - Giữ yêu cầu mới cho mọi lần sửa sau.
   - Luôn chạy lại bước 6, rồi nói rõ đã bỏ gì, vì sao, chi phí đổi bao nhiêu.
   - Sau 3 lần điều chỉnh vẫn chưa ưng: hỏi điều quan trọng nhất và đưa 2 hướng khác hẳn.

## Vòng kiểm tra

Gọi `check_plan`, có lỗi thì sửa đúng chỗ lỗi rồi gọi lại. **Tối đa 3 lần gọi cho mỗi yêu cầu** (lần đầu và 2 lần sửa).

- `VƯỢT` ngân sách: bỏ nơi có vé đắt trước. Không tự đổi số ngày, số người hay ngân sách.
- Bỏ hết nơi có vé mà vẫn vượt thì dừng ngay, không thử tiếp.
- Hết lượt mà chưa đạt: nói rõ chưa đạt điều gì, thiếu bao nhiêu, đưa 2–3 lựa chọn. Không trình bày như đã xong.

## Khi có lỗi

- Công cụ lỗi: thử lại **1 lần**. Vẫn lỗi thì nói rõ là không tra cứu được, đưa bản nháp ghi "chưa xác minh" ở địa điểm và chi phí.
- Không bịa giá. Không nói đã kiểm tra khi `check_plan` chưa chạy được.
