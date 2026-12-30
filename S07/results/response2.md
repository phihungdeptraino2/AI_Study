# Xử lý lỗi kích hoạt sai ở v1.1

Lỗi nằm ở điều kiện kích hoạt (chủ yếu là phần `description` trong `SKILL.md`), nên mục tiêu là **khôi phục trigger trước, cải tiến sau**.

## 1. Đánh giá mức độ (làm ngay)

- Thu thập các câu yêu cầu bị sai, và phân hai loại:
  - **Kích hoạt nhầm:** "Đổi giúp 500 USD sang VND" mà Travel Skill lại chạy.
  - **Bỏ sót:** "Cuối tuần này đi Huế chơi gì?" mà Skill không chạy. Người dùng ít báo lỗi loại này, nên phải chủ động test.
- Chạy cùng các câu đó trên v1.0 để xác nhận lỗi do v1.1, không phải do model thay đổi.
- Xếp mức: gây hành động nguy hiểm hoặc lộ dữ liệu là S1; chiếm chỗ Skill khác hoặc trả lời lệch thường xuyên là S2; hiếm và vô hại là S3.

## 2. Ngăn chặn

| Tình huống | Cách làm |
|---|---|
| S1 hoặc S2, v1.1 chỉ đổi trigger | Đưa stable về v1.0 |
| S1 hoặc S2, v1.1 còn có tính năng cần giữ | Phát hành **v1.1.1**: tính năng của 1.1 với trigger của 1.0, sau khi test lại |
| S3 | Giữ v1.1, ghi vào "Lỗi còn tồn tại", sửa ở bản patch |

Nếu v1.1.1 chưa test kịp thì rollback về v1.0 trước. Trigger cũ cũng có thể không khớp với tính năng mới của 1.1, nên cần test cả hai.

Báo cho nhóm: bản nào lỗi, đang dùng bản nào, cần mở phiên làm việc mới.

## 3. Tìm nguyên nhân

So sánh trigger của 1.0 và 1.1, thường gặp:

- Mô tả quá rộng, ví dụ "mọi câu hỏi liên quan đến du lịch hoặc địa điểm".
- Thiếu phần loại trừ (dịch thuật, đổi tiền, hỏi địa lý đơn thuần).
- Trùng phạm vi với Skill khác.
- Mô tả quá hẹp, chỉ khớp vài từ khóa.

Cũng cần hỏi: **vì sao test không bắt được?** Thường do bộ test chỉ có ví dụ nên kích hoạt.

## 4. Sửa

Viết bộ test trigger trước khi sửa, gồm ba nhóm:

| Nhóm | Ví dụ | Kỳ vọng |
|---|---|---|
| Nên kích hoạt | "Lên kế hoạch đi Nhật 5 ngày" | Có |
| Không nên kích hoạt | "Thủ đô của Úc là gì?" | Không |
| Ranh giới | "Đà Lạt tháng 12 lạnh không?" | Nhóm thống nhất trước |

- Đưa mọi câu lỗi thực tế vào bộ test.
- Chỉ sửa trigger, không gộp thay đổi khác.
- Chạy mỗi câu nhiều lần, có cài cùng các Skill khác như môi trường thật.
- Đừng chỉ nhồi đúng các câu lỗi vào mô tả. Giữ riêng một số câu chưa dùng khi sửa để kiểm tra lại.

**Ngưỡng đề xuất:** 0 lỗi ở các câu quan trọng, tỷ lệ đúng từ 95%, và không kém v1.0 ở câu nào đã đúng trước đó.

## 5. Phát hành lại

Sửa trigger là sửa lỗi nên tăng **PATCH**: `1.1.1`, hoặc `1.1.2` nếu 1.1.1 đã dùng làm bản tạm. Nếu nhóm chủ ý đổi phạm vi của Skill thì đó là MINOR hoặc MAJOR.

Phát hành beta, theo dõi vài ngày, rồi đưa lên stable.

## 6. Ghi lại và phòng ngừa

**Changelog mẫu:**

> **Fixed:** trigger của 1.1.0 kích hoạt nhầm với câu hỏi ngoài phạm vi.
> **Nguyên nhân:** mô tả quá rộng, thiếu test âm tính.
> **Ảnh hưởng:** không dùng 1.1.0.
> **Kiểm thử:** số câu đã chạy, tỷ lệ đúng, model đã dùng.

**Quy định thêm:**
- Mọi thay đổi trigger phải chạy đủ ba nhóm test.
- Reviewer xem riêng phần khác biệt của `description`.
- Đánh dấu 1.1.0 là "không khuyến nghị", không sửa đè lên nó.
