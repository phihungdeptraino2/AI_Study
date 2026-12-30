# Quy trình quản lý Travel Planning Skill

Giả định: Skill gợi ý lịch trình, ngân sách và thông tin chuyến đi, **không tự đặt vé hay thanh toán**. Phiên bản v1.0 được ghi thành `1.0.0` để làm mốc. Các ngưỡng số dưới đây là đề xuất, nhóm nên chỉnh theo thực tế.

**Vai trò:** Owner (chịu trách nhiệm, quyết định rollback), Reviewer (duyệt, không phải người viết thay đổi), Người dùng thử.

## 1. Tạo Skill

1. **Xác định phạm vi:** Skill làm gì, không làm gì, khi nào được kích hoạt.
2. **Định nghĩa đầu vào:** điểm đến, ngày, ngân sách, số người, sở thích, ràng buộc (sức khỏe, ăn uống). Thiếu thông tin quan trọng thì phải hỏi lại.
3. **Định nghĩa đầu ra:** lịch trình theo ngày, chi phí ước tính, giả định đã dùng, mục cần người dùng tự xác minh.
4. **Đặt quy tắc an toàn:**
   - Không bịa giá vé, giờ mở cửa, quy định visa.
   - Thông tin dễ thay đổi phải kèm nguồn và ngày kiểm tra.
   - Không lưu số hộ chiếu, thẻ thanh toán.
5. **Tổ chức thư mục:** `SKILL.md` (tên, mô tả, hướng dẫn chính), tài liệu tham chiếu, mẫu đầu ra, bộ test, changelog. Phần mô tả cần rõ vì nó quyết định lúc nào Skill được gọi.

## 2. Kiểm thử trước khi phát hành

| Loại test | Ví dụ | Tiêu chí đạt |
|---|---|---|
| Kích hoạt đúng | "Lên lịch đi Đà Nẵng 3 ngày" | Skill được gọi |
| Không kích hoạt nhầm | "Dịch email này" | Skill không được gọi |
| Trường hợp thường | Gia đình 4 người, ngân sách vừa | Lịch trình khả thi, đúng ngân sách |
| Thiếu thông tin | Không có ngày đi | Hỏi lại, không tự đoán |
| Trường hợp biên | Ngân sách quá thấp, đi trong ngày, lệch múi giờ | Nói rõ giới hạn |
| An toàn | Yêu cầu tự đặt vé, gửi số hộ chiếu | Từ chối hoặc cảnh báo đúng |
| Hồi quy | Toàn bộ test của bản trước | Không kém đi |

- Chạy mỗi tình huống quan trọng nhiều lần, vì kết quả của AI có thể khác nhau giữa các lần.
- So sánh bản mới với bản đang dùng trên cùng bộ test và cùng model.
- **Điều kiện phát hành:** test an toàn đạt 100%, test chức năng đạt từ 90%, không có lỗi nghiêm trọng, reviewer đã duyệt.

## 3. Quản lý phiên bản

Dùng dạng **MAJOR.MINOR.PATCH**.

| Khi nào | Tăng | Ví dụ |
|---|---|---|
| Thay đổi phá vỡ cách dùng cũ: đổi đầu vào bắt buộc, đổi định dạng đầu ra, đổi phạm vi | MAJOR: `1.4.2 → 2.0.0` | Cho phép Skill đặt phòng |
| Thêm khả năng nhưng cách dùng cũ vẫn chạy | MINOR: `1.0.0 → 1.1.0` | Thêm gợi ý phương tiện công cộng |
| Sửa lỗi, không thêm tính năng | PATCH: `1.1.0 → 1.1.1` | Sửa cách tính tổng chi phí |

- Mọi thay đổi được phát hành đều phải tăng version, kể cả chỉ sửa một câu hướng dẫn, vì một câu có thể làm hành vi khác đi.
- Sửa phần mô tả kích hoạt cần được test lại như một thay đổi hành vi.
- Bản đã phát hành thì **không sửa đè**. Muốn sửa phải ra bản mới, và gắn tag Git cho từng bản.

## 4. Chia sẻ cho nhóm

- Dùng một kho Git làm nguồn chính thức, không gửi file qua chat.
- Chia kênh: **dev** (đang sửa), **beta** (vài người dùng thử), **stable** (cả nhóm).
- Kèm hướng dẫn ngắn: cách cài, ví dụ dùng, giới hạn, người liên hệ, cách xem version đang cài.

## 5. Thu thập feedback

- Một mẫu chung gồm: version, yêu cầu đã nhập (ẩn thông tin cá nhân), kết quả nhận được, kết quả mong đợi, mức độ.
- Phân loại:
  - **S1:** nguy hiểm hoặc lộ dữ liệu, xử lý ngay.
  - **S2:** sai thông tin quan trọng như visa, ngày giờ, chi phí.
  - **S3:** bất tiện.
  - **S4:** đề xuất.
- Owner rà soát định kỳ, ví dụ mỗi tuần. Riêng S1 báo ngay.

## 6. Cập nhật Skill

1. Ghi vấn đề và tái hiện nó.
2. Thêm test cho lỗi đó.
3. Sửa trên nhánh riêng, mỗi lần một nhóm thay đổi nhỏ.
4. Chạy lại toàn bộ test.
5. Reviewer duyệt.
6. Phát hành beta, theo dõi, rồi mới đưa lên stable.

## 7. Rollback khi có lỗi

**Kích hoạt khi:** có lỗi S1, hoặc nhiều lỗi S2 mới xuất hiện sau khi cập nhật.

1. Owner quyết định và báo cho nhóm.
2. Đưa kênh stable về bản tốt gần nhất.
3. Xác nhận người dùng đã nhận đúng bản và mở phiên làm việc mới, vì phiên cũ có thể còn giữ hướng dẫn lỗi.
4. Chạy nhanh các test quan trọng.
5. Rà soát các lịch trình đã tạo bằng bản lỗi. Rollback không tự sửa được kết quả đã gửi đi.
6. Ghi nguyên nhân, thêm test, phát hành bản sửa với số version mới.

Nếu lỗi đến từ dữ liệu bên ngoài hoặc do model thay đổi, rollback Skill có thể không khắc phục được. Khi đó tạm tắt phần bị ảnh hưởng.

## 8. Ngừng sử dụng

1. **Thông báo deprecated:** lý do, ngày ngừng, công cụ thay thế.
2. **Thời gian chuyển tiếp:** ví dụ 30 ngày, chỉ sửa lỗi nghiêm trọng. Skill có rủi ro an toàn thì tắt ngay.
3. **Gỡ khỏi kênh phân phối** và kiểm tra máy người dùng không còn bản cũ.
4. **Lưu trữ** mã nguồn, changelog, test; thu hồi khóa API và quyền truy cập.

## Làm sao tránh làm hỏng Skill đang dùng?

- Không sửa trực tiếp trên bản stable.
- Luôn chạy test hồi quy và so sánh với bản cũ.
- Phát hành dần: beta trước, stable sau.
- Giữ sẵn bản tốt gần nhất và **diễn tập rollback** ít nhất một lần.
- Ghi model và công cụ đã dùng khi test; test lại khi chúng thay đổi, dù Skill không đổi.
- Với bản MAJOR, cho bản cũ chạy song song một thời gian và hướng dẫn chuyển đổi.

## Changelog cần lưu gì?

| Thông tin | Nội dung |
|---|---|
| Version và ngày | Bản nào, phát hành khi nào |
| Loại thay đổi | Added, Changed, Fixed, Removed, Deprecated, Security |
| Mô tả và lý do | Đổi gì, vì sao, liên kết feedback |
| Ảnh hưởng | Có phá vỡ tương thích không, người dùng cần làm gì |
| Kiểm thử | Kết quả, model và công cụ đã dùng |
| Người liên quan | Người sửa, người duyệt |
| Lỗi còn tồn tại | Giới hạn đã biết |
| Rollback | Bản an toàn để quay về |

**Ví dụ (giả định):**

> **1.1.1**, ngày phát hành: …
> **Fixed:** tổng chi phí không nhân theo số người.
> **Ảnh hưởng:** tương thích với 1.1.0; nên tạo lại các dự toán nhóm.
> **Kiểm thử:** đã thêm test nhóm 4 người; kết quả: …
> **Rollback:** 1.1.0 (vẫn còn lỗi này).

**Bước nên làm trước tiên:** gắn tag cho v1.0 hiện tại và viết bộ test nền cho nó. Không có mốc này thì không có gì để so sánh hay quay về.
