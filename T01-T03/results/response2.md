# Kiến trúc MCP cho AI Travel Booking Assistant

## 1. Tổng quan

```
┌──────────────────────── MCP HOST (ứng dụng du lịch) ────────────────────────┐
│  Giao diện chat + màn hình xác nhận                                         │
│        │                                                                    │
│  AI Agent (vòng lặp điều phối) ◄──► LLM                                     │
│        │                                                                    │
│  Policy Gate (chặn hành động ghi)                                           │
│        │                                                                    │
│  MCP Client                                                                 │
└────────┼────────────────────────────────────────────────────────────────────┘
         │  JSON-RPC 2.0 (Streamable HTTP hoặc stdio)
┌────────▼──────────────────── MCP SERVER (Travel) ───────────────────────────┐
│  Tools: search_hotels · get_hotel_details · check_availability              │
│         create_booking · cancel_booking                                     │
└────────┼────────────────────────────────────────────────────────────────────┘
         │  REST / gRPC nội bộ
┌────────▼──────────────────────── BUSINESS APIs ─────────────────────────────┐
│  Search · Hotel Content · Inventory & Pricing · Booking · Payment           │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 2. Phân biệt 5 thành phần

| Thành phần | Là gì | Trách nhiệm | Không nên làm |
|---|---|---|---|
| **MCP Host** | Ứng dụng người dùng tương tác | Quản lý hội thoại, gọi LLM, tạo MCP Client, hiển thị xác nhận, áp chính sách an toàn | Chứa nghiệp vụ đặt phòng |
| **MCP Client** | Thành phần trong Host, mỗi client nối với một server | Lấy danh sách tool (`tools/list`), gửi lời gọi (`tools/call`), nhận kết quả | Tự quyết định gọi tool nào |
| **MCP Server** | Dịch vụ công bố năng lực theo chuẩn MCP | Khai báo tool, validate input, kiểm tra quyền, gọi Business APIs, chuẩn hóa lỗi | Điều khiển hội thoại |
| **Tools** | Các thao tác mà Server công bố | Định nghĩa hợp đồng: tên, mô tả, `inputSchema`, `outputSchema` | Phơi bày nguyên xi mọi endpoint nội bộ |
| **Business APIs** | Hệ thống nghiệp vụ hiện có | Tồn kho, giá, đơn đặt, thanh toán; là nguồn dữ liệu chuẩn | Tin rằng AI đã kiểm tra hộ |

**LLM không phải thành phần của giao thức MCP.** LLM chỉ *đề xuất* lời gọi tool. Host quyết định có thực thi không, và Client là nơi gửi đi.

### Tool ánh xạ sang Business API

| Tool | Business API | Loại | Cần xác nhận |
|---|---|---|---|
| `search_hotels` | Search, Pricing | Đọc | Không |
| `get_hotel_details` | Hotel Content | Đọc | Không |
| `check_availability` | Inventory & Pricing | Đọc (sinh `quote_id`) | Không |
| `create_booking` | Booking, Inventory, Payment | Ghi | **Có** |
| `cancel_booking` (`preview`) | Booking | Đọc (sinh `preview_id`) | Không |
| `cancel_booking` (`execute`) | Booking, Payment | Ghi, phá hủy | **Có** |

### Đưa schema đã thiết kế vào MCP

- Input schema thành `inputSchema`, output thành `outputSchema`.
- Kết quả thành công nằm trong `structuredContent`.
- Lỗi nghiệp vụ (`SOLD_OUT`, `QUOTE_EXPIRED`) trả về với `isError: true` để model đọc và xử lý. Lỗi giao thức (tool không tồn tại, request sai cấu trúc) là lỗi JSON-RPC.
- Nên inline các `$ref` tới `common.json`. Output của `cancel_booking` (dùng `oneOf`) nên được bọc trong gốc `type: object` để tương thích tốt hơn.
- Có thể gắn `readOnlyHint`, `destructiveHint` cho tool. Đây chỉ là **gợi ý**, không phải cơ chế bảo mật. `cancel_booking` gộp cả preview và execute nên phải đánh dấu là phá hủy.

## 3. Luồng xử lý

> "Tìm khách sạn tại Đà Lạt dưới 700.000 VNĐ/đêm và tạo booking."

### Bước 0: Khởi tạo (trước khi người dùng chat)
**Client ↔ Server.** Client kết nối, thỏa thuận phiên bản và năng lực, rồi gọi `tools/list`. Host đưa danh sách tool vào ngữ cảnh của LLM.

*Cách bắt tay khác nhau giữa các phiên bản đặc tả: các bản đến 2025-11-25 dùng `initialize`, bản 2026-07-28 chuyển sang mô hình stateless. Hãy kiểm tra phiên bản mà SDK của bạn hỗ trợ.*

### Bước 1: Hiểu yêu cầu và hỏi phần còn thiếu
**Agent + LLM.** Đã có điểm đến và ngân sách, nhưng thiếu ngày nhận phòng, ngày trả phòng và số khách. **Chưa gọi tool.**

> "Bạn ở từ ngày nào đến ngày nào, mấy người lớn, có trẻ em không?"

Người dùng: *"15 đến 17/1/2027, 2 người lớn."*

Câu "tạo booking" ở đầu **chỉ là ý định, chưa phải xác nhận**, vì người dùng chưa biết khách sạn, giá hay chính sách hủy.

### Bước 2: Tìm khách sạn
**LLM** đề xuất, **Client** gửi, **Server** validate và gọi Search API.

`search_hotels`: Đà Lạt, 15/01 đến 17/01/2027, 2 người lớn, tối đa 700.000 VND.

Nếu không có kết quả, Agent báo lại và hỏi có muốn nới ngân sách không. Agent không tự tăng.

### Bước 3: Người dùng chọn khách sạn
**Host** hiển thị vài lựa chọn. Người dùng chọn một. Nếu họ hỏi về tiện nghi hoặc giờ nhận phòng thì gọi `get_hotel_details`.

Nếu người dùng nói "chọn giúp tôi", Agent được đề xuất kèm lý do, nhưng vẫn phải qua bước xác nhận.

### Bước 4: Kiểm tra phòng và giá thật
`check_availability` trả về `quote_id`, tổng giá, chính sách hủy và thời hạn.

**Agent phải kiểm tra lại ngân sách**, vì giá ở bước tìm kiếm chỉ để tham khảo. Ví dụ tổng 1.300.000 VND đã gồm thuế phí, cho 2 đêm, tức 650.000 VND/đêm: đạt. Nếu vượt 700.000 VND thì phải nói rõ và không tự đặt.

### Bước 5: Thu thập thông tin khách
**Agent** hỏi họ tên, email, số điện thoại. Host có thể điền sẵn từ hồ sơ, nhưng người dùng phải được thấy và sửa.

### Bước 6: ⚠️ Xác nhận (bắt buộc)
**Policy Gate trong Host** chặn `create_booking` và hiển thị:

| Mục | Nội dung ví dụ |
|---|---|
| Khách sạn, phòng | (tên khách sạn), phòng Deluxe đôi |
| Ngày | 15/01 đến 17/01/2027 (2 đêm) |
| Khách | 2 người lớn, thông tin người nhận phòng |
| Tổng tiền | 1.300.000 VND, đã gồm thuế phí |
| Chính sách hủy | Hạn hủy miễn phí và mức phí sau hạn |
| Hết hạn báo giá | Thời điểm cụ thể |

Người dùng bấm **"Xác nhận đặt"**. Ứng dụng ghi nhận việc chấp thuận `quote_id` này với backend qua **kênh riêng mà LLM không gọi được**. Nhờ vậy model không thể tự xác nhận thay người dùng.

### Bước 7: Tạo booking
1. **Client** gửi `create_booking`. Host gắn `idempotency_key` trong metadata của request.
2. **Server** kiểm tra danh tính, input, `quote_id`.
3. **Booking API** kiểm tra xác nhận, tồn kho, giá, rồi tạo đơn.

### Bước 8: Trả kết quả
**Agent** diễn đạt đúng theo `status`:

| `status` | Cách nói |
|---|---|
| `confirmed` | Đặt phòng thành công, kèm `booking_id` |
| `pending_payment` | Chưa hoàn tất, cần thanh toán qua `payment_url` |
| `pending_hotel_confirmation` | Đang chờ khách sạn xác nhận |

### Khi có lỗi

| Tình huống | Xử lý |
|---|---|
| `QUOTE_EXPIRED`, `PRICE_CHANGED` | Gọi lại `check_availability` và **xác nhận lại** |
| `SOLD_OUT` | Đề xuất phương án khác, không tự đặt thay thế |
| `BOOKING_STATUS_UNKNOWN` | Báo đang xác minh, thử lại chỉ với cùng `idempotency_key` |

## 4. Khi nào cần user confirmation?

| Cần | Không cần |
|---|---|
| `create_booking` | Tìm kiếm, xem chi tiết, kiểm tra phòng |
| `cancel_booking` với `execute` | `cancel_booking` với `preview` |
| Giá, ngày, phòng hoặc số khách thay đổi sau khi đã xác nhận (xác nhận lại) | Hỏi đáp dựa trên dữ liệu đã có |

## 5. MCP khác AI Agent thế nào?

| Tiêu chí | MCP | AI Agent |
|---|---|---|
| Bản chất | **Giao thức** kết nối | **Hệ thống** dùng LLM để đạt mục tiêu |
| Trả lời câu hỏi | "Kết nối và gọi công cụ bằng cách nào?" | "Bước tiếp theo nên làm gì?" |
| Lập kế hoạch | Không | Có |
| Nhớ hội thoại | Không phải việc của MCP | Agent quản lý |
| Chọn tool | Chỉ cung cấp danh sách và mô tả | LLM trong Agent chọn |
| Phụ thuộc lẫn nhau | Dùng được cho ứng dụng không phải agent | Dùng được mà không cần MCP (gọi API trực tiếp) |

Trong ví dụ trên, **Agent** nhận ra thiếu ngày, quyết định tìm trước rồi kiểm tra phòng, so giá với ngân sách và dừng lại để xin xác nhận. **MCP** chỉ đảm bảo các lời gọi đó đi đến đúng server theo một chuẩn chung.

## 6. Lưu ý bảo mật

- **Xác thực:** với server từ xa, dùng OAuth. Server lấy danh tính từ token, không nhận `user_id` từ tham số do model sinh. Không chuyển tiếp nguyên token của client xuống Business APIs.
- **Phòng thủ nhiều lớp:** Host chặn để bảo vệ trải nghiệm, còn Server và Business API vẫn phải tự kiểm tra, vì có thể có client khác gọi vào.
- **Dữ liệu từ tool là không đáng tin:** mô tả khách sạn có thể chứa prompt injection.
- **Nhật ký:** ghi lại lời gọi tool và xác nhận để truy vết, che thông tin cá nhân.

**Khi nào chưa cần MCP?** Nếu chỉ có một ứng dụng dùng 5 tool này, gọi tool trực tiếp (function calling) sẽ đơn giản hơn. MCP đáng dùng khi nhiều Host (web, app, trợ lý nội bộ, đối tác) cần dùng chung bộ công cụ.
