# Thiết kế trigger cho Skill "Travel Planning"

## 1. Skill Description

```yaml
---
name: travel-planning
description: >
  Lập và điều chỉnh kế hoạch du lịch: gợi ý điểm đến, xây lịch trình theo ngày,
  ước tính ngân sách, so sánh phương án di chuyển và khu vực lưu trú, chuẩn bị
  hành lý. Dùng khi người dùng đang chuẩn bị hoặc đang thực hiện một chuyến đi
  và cần quyết định đi đâu, đi khi nào, làm gì, đi lại thế nào hoặc tốn bao
  nhiêu, kể cả khi họ không nói chữ "kế hoạch". Không đặt vé, đặt phòng hay
  thanh toán. Không dùng cho câu hỏi kiến thức địa lý, dịch thuật, viết văn
  về du lịch hoặc công việc kỹ thuật của ứng dụng du lịch.
---
```

Description là phần agent đọc để quyết định có nạp Skill hay không, nên nó cần nêu đủ **làm gì**, **khi nào dùng** và **khi nào không dùng**. Quy trình chi tiết để trong thân `SKILL.md`.

## 2. Trigger Conditions

**Kích hoạt khi thỏa cả hai:**
1. Có một **chuyến đi thật hoặc đang cân nhắc** của người dùng (hoặc người họ lo giúp).
2. Người dùng cần **ra quyết định hoặc sắp xếp** cho chuyến đi đó: điểm đến, thời gian, lịch trình, ngân sách, di chuyển, lưu trú, hành lý.

**Không kích hoạt khi:**
- Du lịch chỉ là chủ đề hoặc bối cảnh, còn sản phẩm cần làm là thứ khác (bài văn, code, bản dịch).
- Chỉ hỏi một sự thật đơn lẻ, không gắn với chuyến đi.
- Chỉ yêu cầu giao dịch (đặt, hủy, thanh toán).

**Yêu cầu hỗn hợp** ("lên lịch rồi đặt vé luôn"): vẫn kích hoạt, làm phần lập kế hoạch và nói rõ không đặt được vé.

## 3. Năm ví dụ NÊN kích hoạt

| # | Câu người dùng | Vì sao |
|---|---|---|
| 1 | "Lên lịch trình Đà Nẵng 4 ngày 3 đêm cho 2 người, ngân sách 10 triệu." | Trường hợp điển hình: có chuyến đi, thời lượng, ngân sách. |
| 2 | "Tháng 3 tôi được nghỉ một tuần, muốn đi đâu đó mát và ít đông." | Chưa có điểm đến, nhưng chọn điểm đến là một phần của lập kế hoạch. |
| 3 | "Từ Hà Nội vào Huế nên đi tàu đêm hay máy bay? Tôi đi cùng mẹ 70 tuổi." | So sánh phương án di chuyển cho một chuyến đi cụ thể. Chỉ tư vấn, không đặt. |
| 4 | "Mai tôi ở Đà Lạt mà trời dự báo mưa cả ngày, đổi lịch giúp tôi." | Điều chỉnh kế hoạch giữa chuyến vẫn thuộc phạm vi. |
| 5 | "Cuối tuần này dẫn hai bé 5 tuổi ra Vũng Tàu thì cần mang gì, chơi gì?" | Không có chữ "du lịch" hay "kế hoạch", nhưng rõ ràng đang chuẩn bị chuyến đi. |

## 4. Năm ví dụ KHÔNG NÊN kích hoạt

| # | Câu người dùng | Vì sao |
|---|---|---|
| 1 | "Đặt giúp tôi vé VN123 ngày 15/1 và thanh toán bằng thẻ đã lưu." | Thuần giao dịch, ngoài phạm vi. Agent nên nói rõ không làm được và hướng sang kênh đặt vé. |
| 2 | "Thủ đô của Úc là gì?" | Câu hỏi kiến thức, không có chuyến đi. |
| 3 | "Viết bài văn tả chuyến đi biển đáng nhớ của em." | Đây là việc viết văn, du lịch chỉ là đề tài. |
| 4 | "Sửa lỗi API tìm khách sạn trong app du lịch của tôi, nó trả về 500." | Đây là việc debug. |
| 5 | "Dịch email xác nhận đặt phòng này sang tiếng Anh." | Đây là việc dịch thuật, không cần quyết định gì về chuyến đi. |

## 5. Những trường hợp dễ kích hoạt nhầm

| Câu người dùng | Dễ nhầm vì | Xử lý đúng |
|---|---|---|
| "Xin visa Nhật cần giấy tờ gì?" | Liên quan đến đi nước ngoài, nhưng có thể là đi công tác, du học, lao động. | Kích hoạt nếu là chuyến du lịch. Không kích hoạt nếu là du học hay lao động. Luôn nhắc kiểm tra nguồn chính thức. |
| "Lên kế hoạch team building cho 50 người ở Phan Thiết." | Nửa là du lịch, nửa là tổ chức sự kiện. | Kích hoạt cho phần đi lại, lưu trú, lịch trình. Kịch bản trò chơi nằm ngoài trọng tâm. |
| "Thời tiết Sa Pa hôm nay thế nào?" | Có địa danh du lịch. | Không kích hoạt nếu không nhắc đến chuyến đi. Người hỏi có thể đang sống ở đó. |
| "Hủy giúp tôi phòng đã đặt, rồi gợi ý chỗ khác." | Mở đầu bằng giao dịch nên dễ bị bỏ qua. | Kích hoạt cho phần gợi ý, nói rõ không hủy được. |
| "Viết caption cho ảnh đi Phú Quốc." | Có chuyến đi thật. | Không kích hoạt, vì chuyến đi đã xong và việc cần làm là viết nội dung. |
| "Lập kế hoạch tài chính năm sau, trong đó có khoản đi du lịch." | Có chữ "kế hoạch" và "du lịch". | Không kích hoạt, trừ khi người dùng muốn ước tính chi phí cho một chuyến cụ thể. |

## Gợi ý kiểm thử

- Chạy mỗi câu vài lần trong phiên mới và ghi lại Skill có được nạp không, vì kết quả có thể khác nhau giữa các lần.
- Theo dõi riêng hai loại lỗi: **bỏ sót** (như ví dụ 3.5) và **kích hoạt thừa** (như bảng 5).
- Sửa description theo **loại tình huống**, đừng chép nguyên câu test vào đó, nếu không Skill chỉ đúng với bộ test.
- Giữ lại vài câu mới chưa dùng khi chỉnh sửa để kiểm tra lần cuối.
