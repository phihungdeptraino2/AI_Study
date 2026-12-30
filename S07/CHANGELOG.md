# Changelog: travel-planning

Người phụ trách: `phihungdeptraino2`. Phiên bản theo dạng MAJOR.MINOR.PATCH. Bản đã phát hành không sửa đè.

Số liệu kiểm thử: 24 câu × 2 model (Haiku 5.5, Sonnet 5.6) × 2 lần, chạy cùng skill `travel-booking`.

## [1.1.0] - 2026-12-30 - ĐÃ THU HỒI, không dùng

**Changed**
- Mở rộng Trigger Conditions: kích hoạt khi người dùng nhắc tới điểm đến, thời tiết, chỗ ở, món ăn hoặc chi phí đi lại, kể cả khi chưa nói có chuyến đi.
- Bỏ phần loại trừ câu hỏi thời tiết và địa lý, bỏ câu phân ranh giới với `travel-booking`.

- **Lý do:** muốn skill trả lời được nhiều câu hỏi du lịch hơn.
- **Kiểm thử:** kích hoạt đúng 48/48, **kích hoạt nhầm 27/48**.
- **Lỗi đã biết:** kích hoạt cả với "Ngày mai Hà Nội có mưa không?", "Phở bò và phở gà khác nhau thế nào?".
- **Ảnh hưởng:** ai đang dùng 1.1.0 cần quay về 1.0.0 và mở phiên mới.
- **Rollback về:** 1.0.0

## [1.0.0] - 2026-12-30

**Added**
- Bản đầu tiên: lập và điều chỉnh lịch trình, ngân sách, phương tiện, khu vực lưu trú, đồ cần mang.

- **Kiểm thử:** kích hoạt đúng 46/48, kích hoạt nhầm 0/48.
- **Giới hạn đã biết:** đôi khi bỏ sót câu hỏi ngắn, đều ở Haiku.
