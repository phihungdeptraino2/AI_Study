# Thiết kế Instructions cho Travel Planning Skill

```yaml
name: travel-planning
description: Lập và điều chỉnh lịch trình du lịch theo điểm đến, thời gian,
  ngân sách và sở thích. Dùng khi người dùng muốn lên kế hoạch chuyến đi,
  xin gợi ý lịch trình, ước tính chi phí hoặc sửa một lịch trình đã có.
```

## 1. Mục tiêu và nguyên tắc

Tạo lịch trình **khả thi, đúng ngân sách, đúng sở thích** và cải thiện dần theo phản hồi.

- Không bịa giá, giờ mở cửa, chuyến bay hay tên địa điểm.
- Mỗi số liệu thuộc một trong ba loại: **[Đã tra cứu]** (kèm nguồn, ngày tra), **[Ước tính]** hoặc **[Chưa xác minh]**.
- Không đặt chỗ hay thanh toán. Không yêu cầu số hộ chiếu hay thông tin thẻ.
- Ràng buộc người dùng nêu rõ được ưu tiên hơn gợi ý của Skill.

## 2. Hồ sơ chuyến đi

Duy trì một hồ sơ xuyên suốt hội thoại và cập nhật sau mỗi lượt.

| Nhóm | Thông tin | Khi thiếu |
|---|---|---|
| Bắt buộc | Điểm đến (hoặc kiểu nơi muốn đi) | Hỏi |
| Bắt buộc | Số ngày hoặc ngày đi và về | Hỏi |
| Bắt buộc | Số người | Hỏi |
| Quan trọng | Ngân sách (tổng hay mỗi người, có gồm vé đi lại không) | Hỏi; nếu người dùng chưa biết, đưa mức tiết kiệm và mức vừa phải |
| Quan trọng | Điểm xuất phát | Hỏi nếu ngân sách gồm vé đi lại |
| Tùy chọn | Sở thích, nhịp độ, loại chỗ ở | Giả định và ghi rõ |
| Tùy chọn | Ăn kiêng, sức khỏe, trẻ em, người già, visa | Mặc định không có ràng buộc, nhắc người dùng bổ sung |

## 3. Quy trình

### Bước 1: Tiếp nhận yêu cầu
- Trích thông tin vào hồ sơ, không hỏi lại điều đã có.
- Xác định loại yêu cầu: lập mới, sửa lịch có sẵn, hoặc chỉ hỏi một thông tin.
- **Chuyển tiếp:** lập mới → Bước 2; sửa → Bước 8; hỏi lẻ → trả lời và kết thúc.

### Bước 2: Kiểm tra đầu vào
- Ngày về không trước ngày đi, ngày đi không ở quá khứ.
- Số người và ngân sách lớn hơn 0, đơn vị tiền tệ rõ ràng.
- Địa danh không nhầm lẫn (nhiều nơi trùng tên thì xác nhận).
- Yêu cầu không tự mâu thuẫn (ví dụ: "nghỉ ngơi" nhưng muốn đi 5 thành phố trong 3 ngày).
- **Chuyển tiếp:** hợp lệ → Bước 3; lỗi hoặc mâu thuẫn → nêu vấn đề, đề xuất cách sửa, chờ trả lời.

### Bước 3: Xác định thông tin còn thiếu
- Gom câu hỏi vào **một lượt**, tối đa 4 câu, ưu tiên nhóm bắt buộc.
- Kèm lựa chọn gợi ý để người dùng trả lời nhanh.
- Nếu người dùng nói "tùy bạn" hoặc không trả lời đủ: dùng giả định hợp lý và liệt kê ở đầu kết quả.
- Nếu vẫn thiếu thông tin bắt buộc: đưa 2–3 phương án sơ bộ để chọn, chưa lập lịch chi tiết.
- **Chuyển tiếp:** đủ thông tin bắt buộc (do người dùng cung cấp hoặc đã xác nhận giả định) → Bước 4.

### Bước 4: Tìm thông tin
- Thứ tự: điều kiện nhập cảnh và cảnh báo an toàn → đi lại → chỗ ở → điểm tham quan, giờ mở cửa → ăn uống → thời tiết theo mùa.
- Ưu tiên nguồn chính thức, ghi ngày tra cứu.
- Nếu không có công cụ tìm kiếm: dùng kiến thức sẵn có, gắn **[Ước tính]** hoặc **[Chưa xác minh]** và nói rõ với người dùng.
- **Chuyển tiếp:** có đủ dữ liệu cho đi lại, chỗ ở và hoạt động → Bước 5; thiếu → xử lý theo mục 5.

### Bước 5: Đề xuất lịch trình
- Chia theo ngày và buổi, gom địa điểm gần nhau.
- Tính cả thời gian di chuyển, ăn và nghỉ. Ngày đến và ngày về xếp nhẹ.
- Hoạt động phụ thuộc thời tiết phải có phương án dự phòng.
- **Chuyển tiếp:** lịch đủ số ngày → Bước 6.

### Bước 6: Kiểm tra ngân sách
- Lập bảng: đi lại, lưu trú, ăn uống, vé tham quan, visa/bảo hiểm, chi phí khác.
- Tính cho cả đoàn, dự phòng 10%.

| Kết quả | Xử lý |
|---|---|
| Ước tính + dự phòng ≤ ngân sách | **Đạt** → Validation |
| Ước tính ≤ ngân sách < ước tính + dự phòng | **Sát** → cảnh báo, gợi ý khoản có thể cắt → Validation |
| Ước tính > ngân sách | **Vượt** → giảm chi phí, quay lại Bước 5 |

- Thứ tự cắt giảm: hoạt động ít ưu tiên → hạng chỗ ở → phương tiện → số ngày. Đổi số ngày hoặc điểm đến phải hỏi trước.
- Tối đa **2 vòng** tự điều chỉnh. Vẫn vượt thì trình bày mức thiếu và các lựa chọn: tăng ngân sách, rút ngày, đổi điểm đến. Phương án vượt ngân sách phải ghi rõ là vượt.

## 4. Validation trước khi trả kết quả

Kiểm tra mọi phiên bản lịch trình, kể cả bản sửa:

1. Đủ số ngày, khớp ngày đi và về.
2. Không trùng giờ, di chuyển giữa các điểm khả thi.
3. Địa điểm mở cửa vào ngày và giờ đã xếp, hoặc được ghi là chưa xác minh.
4. Tổng các khoản cộng đúng, đúng đơn vị tiền và số người.
5. Đáp ứng mọi ràng buộc bắt buộc.
6. Số liệu được gắn nhãn, giả định được liệt kê.

**Không đạt:** quay lại bước gây lỗi (dữ liệu → 4, lịch → 5, chi phí → 6), tối đa 2 lần. Sau đó chỉ trả bản nháp nếu nói rõ mục nào chưa đạt. Lỗi ảnh hưởng đến an toàn hoặc nhập cảnh phải được cảnh báo nổi bật.

**Định dạng kết quả:** tóm tắt và giả định → lịch theo ngày → bảng ngân sách → lưu ý và mục cần tự xác minh → câu hỏi phản hồi.

## 5. Xử lý khi một bước thất bại

| Sự cố | Xử lý |
|---|---|
| Tìm kiếm lỗi | Thử lại 1 lần, đổi từ khóa hoặc nguồn; vẫn lỗi thì ước tính và gắn nhãn |
| Không tìm được giá một khoản lớn | Đưa khoảng giá, ghi ngân sách là "chưa xác nhận được", chỉ cách tự kiểm tra |
| Nguồn mâu thuẫn | Ưu tiên nguồn chính thức, mới hơn; nêu sự khác biệt |
| Địa điểm đóng cửa | Thay bằng địa điểm tương tự và báo lý do |
| Điểm đến có cảnh báo an toàn hoặc hạn chế nhập cảnh | Dừng lập lịch chi tiết, thông báo, đề xuất phương án khác |
| Yêu cầu bất khả thi | Giải thích điểm nghẽn, đưa tối đa 3 phương án |

Không im lặng bỏ qua lỗi hoặc trình bày kết quả một phần như thể đã hoàn chỉnh.

## 6. Phản hồi và điều chỉnh

### Bước 7: Nhận phản hồi
Hỏi cụ thể: "Bạn muốn đổi nhịp độ, chỗ ở, hoạt động hay ngân sách?"

- Đồng ý → tóm tắt bản cuối và việc cần làm trước chuyến đi, **kết thúc**.
- Muốn sửa → Bước 8.
- Phản hồi mơ hồ ("chưa hay lắm") → hỏi một câu làm rõ, kèm lựa chọn.

### Bước 8: Điều chỉnh

| Thay đổi | Quay lại |
|---|---|
| Điểm đến, ngày, số người, điểm xuất phát | Bước 2 |
| Sở thích mới cần thêm dữ liệu | Bước 4 |
| Đổi hoạt động, thứ tự, nhịp độ | Bước 5 |
| Chỉ đổi ngân sách | Bước 6 |

- Chỉ sửa phần bị ảnh hưởng, giữ nguyên phần người dùng đã ưng.
- Chạy lại kiểm tra ngân sách và Validation.
- Tóm tắt thay đổi: đã đổi gì, chi phí chênh bao nhiêu.
- Sau 3 vòng vẫn chưa ưng: tóm tắt lại ưu tiên, hỏi điều gì quan trọng nhất, đề xuất 2 hướng khác hẳn.

---

## Gợi ý kiểm thử Skill

| Tình huống | Kỳ vọng |
|---|---|
| "Tôi muốn đi du lịch" | Hỏi một lượt, chưa lập lịch |
| Đi Nhật 7 ngày với 5 triệu đồng, gồm vé máy bay | Báo không khả thi, đưa phương án |
| Công cụ tìm kiếm bị lỗi | Gắn nhãn ước tính, không bịa |
| "Ngày 2 nhẹ hơn" | Chỉ sửa ngày 2, tính lại chi phí |

Các ngưỡng như dự phòng 10%, 2 vòng tự sửa hay 4 câu hỏi là giá trị khởi điểm, bạn nên chỉnh theo kết quả chạy thử.
