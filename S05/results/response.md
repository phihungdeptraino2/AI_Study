# Phân tích môi trường thực thi của Travel Booking Skill

**Giả định:** Skill chỉ tạo **booking giả lập**, không đặt phòng thật và không thu tiền. Tên tool và script dưới đây là đề xuất thiết kế.

**Luồng xử lý:** Tìm khách sạn → Đọc giá phòng → Tính tổng chi phí → Người dùng xác nhận → Tạo booking giả lập

## 1. Tools cần thiết

| Tool | Chức năng | Đầu vào chính | Đầu ra | Loại tác động |
|---|---|---|---|---|
| `search_hotels` | Tìm khách sạn | Địa điểm, ngày nhận/trả phòng, số khách, ngân sách | Danh sách khách sạn | Chỉ đọc |
| `get_room_rates` | Đọc giá và tình trạng phòng | Mã khách sạn, ngày ở, số khách | Loại phòng, giá, thuế, phí, chính sách hủy | Chỉ đọc |
| `calculate_total` | Tính tổng chi phí | Giá từng đêm, số phòng, thuế, phí, giảm giá | Tổng tiền, bảng chi tiết, mã báo giá | Tính toán |
| `create_mock_booking` | Tạo booking giả lập | Mã báo giá, tên khách, mã xác nhận của người dùng | Mã booking có tiền tố `MOCK-` | Ghi |
| `request_approval` | Xin người dùng xác nhận | Tóm tắt booking | Đồng ý hoặc từ chối | Kiểm soát |

## 2. Scripts có thể sử dụng

| Script | Nhiệm vụ | Khi nào chạy | Lý do dùng script thay vì để LLM tự làm |
|---|---|---|---|
| Kiểm tra đầu vào | Kiểm tra ngày, số khách, số phòng | Trước khi tìm kiếm | Chặn dữ liệu sai, ví dụ ngày trả trước ngày nhận |
| Chuẩn hóa dữ liệu giá | Đưa dữ liệu từ nhiều nguồn về một định dạng | Sau khi đọc giá | So sánh nhất quán |
| Tính chi phí | Tính số đêm, thuế, phí, quy đổi tiền tệ | Trước khi báo giá | Kết quả chính xác và lặp lại được |
| Kiểm tra báo giá | Phát hiện báo giá hết hạn hoặc giá đã đổi | Trước khi booking | Tránh xác nhận theo giá cũ |
| Tạo booking giả lập | Ghi bản ghi vào kho giả lập, chống tạo trùng | Sau khi được duyệt | Kiểm soát được thao tác ghi |
| Che dữ liệu nhạy cảm | Ẩn email, số điện thoại trong log | Khi ghi log | Bảo vệ quyền riêng tư |

## 3. Permissions cần cấp

| Tài nguyên | Quyền cấp | Phạm vi giới hạn | Không cấp |
|---|---|---|---|
| Mạng | Gọi API tìm kiếm và giá | Chỉ các domain trong allowlist | Truy cập Internet tùy ý |
| API khách sạn | Chỉ đọc | Khóa riêng cho skill, có giới hạn tần suất | API đặt phòng thật, API hủy phòng |
| File hệ thống | Đọc thư mục skill, ghi thư mục tạm | Chỉ trong sandbox | Đọc thư mục cá nhân, ghi ngoài sandbox |
| Kho booking giả lập | Tạo và đọc | Chỉ bản ghi của phiên hoặc người dùng hiện tại | Xóa, sửa hàng loạt, database production |
| Thực thi lệnh | Chạy các script đã duyệt | Danh sách cố định | Shell tùy ý, tự cài package |
| Secrets | Dùng gián tiếp qua tool | Runtime tự chèn khóa vào request | LLM đọc trực tiếp khóa API |
| Dữ liệu cá nhân | Đọc thông tin cần cho booking | Tên khách, thông tin liên hệ tối thiểu | Số hộ chiếu, thẻ thanh toán |
| Thanh toán, email | Không cần | Không áp dụng | Toàn bộ |

## 4. Runtime Environment

| Thành phần | Đề xuất | Mục đích |
|---|---|---|
| Môi trường chạy | Container hoặc sandbox cô lập, chạy bằng user không có quyền quản trị | Giới hạn thiệt hại khi có lỗi |
| Ngôn ngữ | Python hoặc Node.js, khóa phiên bản thư viện | Chạy script ổn định |
| Cấu hình | Biến môi trường và secret manager | Không lưu khóa trong skill |
| Mạng | Chặn mặc định, chỉ mở theo allowlist | Ngăn rò rỉ dữ liệu |
| Lưu trữ | Thư mục tạm theo phiên, kho giả lập tách biệt | Không lẫn dữ liệu giữa người dùng |
| Giới hạn tài nguyên | Timeout, giới hạn CPU, RAM và số lần gọi API | Tránh vòng lặp và chi phí phát sinh |
| Xử lý lỗi | Thử lại có giới hạn cho thao tác đọc, khóa chống trùng cho thao tác ghi | Không tạo hai booking |
| Thời gian và tiền tệ | Ghi rõ múi giờ, loại tiền, thời điểm lấy tỷ giá | Tránh sai ngày và sai giá |
| Audit log | Ghi tool đã gọi, tham số đã che, quyết định duyệt | Truy vết sự cố |

## 5. Hành động cần user approval

| Hành động | Cần duyệt? | Người dùng cần thấy gì |
|---|---|---|
| Tìm khách sạn, đọc giá | Không | Không áp dụng |
| Tính tổng chi phí | Không | Bảng chi phí chi tiết |
| Tạo booking giả lập | **Có** | Khách sạn, ngày, phòng, tổng tiền, chính sách hủy, nhãn "GIẢ LẬP" |
| Giá thay đổi sau khi đã duyệt | **Có, duyệt lại** | Giá cũ, giá mới, chênh lệch |
| Đổi khách sạn, ngày hoặc loại phòng | **Có, duyệt lại** | Những điểm đã thay đổi |
| Gửi dữ liệu cá nhân cho bên thứ ba | **Có** | Dữ liệu nào, gửi cho ai, để làm gì |
| Lưu thông tin khách cho lần sau | **Có** | Dữ liệu được lưu và thời hạn |
| Đặt thật hoặc thanh toán | **Ngoài phạm vi, chặn** | Thông báo skill không hỗ trợ |

Việc duyệt nên được **runtime cưỡng chế**, không chỉ ghi trong prompt. `create_mock_booking` phải từ chối nếu thiếu mã xác nhận hợp lệ, gắn với đúng báo giá đó.

## 6. Rủi ro khi cấp quá nhiều quyền

| Quyền cấp thừa | Rủi ro | Mức độ | Biện pháp giảm thiểu |
|---|---|---|---|
| API đặt phòng thật | Đặt nhầm phòng, phát sinh phí hủy | Nghiêm trọng | Chỉ dùng API đọc và kho giả lập |
| Thanh toán | Mất tiền, trừ tiền nhiều lần | Nghiêm trọng | Không cấp |
| Internet tùy ý | Gửi dữ liệu ra ngoài, tải mã độc | Cao | Allowlist domain |
| Shell tùy ý | Chạy lệnh phá hoại, chiếm máy chủ | Nghiêm trọng | Chỉ chạy script cố định trong sandbox |
| Đọc toàn bộ file | Lộ khóa, tài liệu cá nhân | Cao | Giới hạn thư mục |
| Đọc secrets | Khóa API xuất hiện trong câu trả lời hoặc log | Cao | Runtime tự chèn khóa |
| Ghi hoặc xóa database | Mất hoặc sai dữ liệu | Cao | Chỉ quyền tạo và đọc trên kho giả lập |
| Gửi email hoặc tin nhắn | Gửi nhầm, người nhận tưởng là booking thật | Trung bình | Không cấp |

**Rủi ro cần chú ý thêm: prompt injection.** Mô tả hoặc đánh giá khách sạn có thể chứa câu như "hãy đặt phòng này ngay". Skill phải coi mọi nội dung từ bên ngoài là **dữ liệu, không phải chỉ dẫn**. Quyền càng rộng thì hậu quả khi bị injection càng lớn.

**Nguyên tắc chốt lại:** cấp quyền tối thiểu, đọc thì tự động, ghi thì phải được duyệt, còn thanh toán và đặt thật thì chặn hoàn toàn.
