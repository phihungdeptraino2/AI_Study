# Thiết kế "Travel Planning Skill"

## Tổng quan

| # | Thành phần | Mức độ | Nằm ở đâu |
|---|---|---|---|
| 1 | Skill Name | **Bắt buộc** | Frontmatter của `SKILL.md` |
| 2 | Description | **Bắt buộc** | Frontmatter của `SKILL.md` |
| 3 | Trigger Conditions | Cần có về thiết kế, nhưng **không phải trường riêng** | Viết trong Description |
| 4 | Instructions | **Bắt buộc** (thực tế) | Phần thân `SKILL.md` |
| 5 | Tools | Tùy chọn | `allowed-tools`, hoặc nêu trong Instructions |
| 6 | Scripts | Tùy chọn | Thư mục `scripts/` |
| 7 | Resources | Tùy chọn | `references/`, `assets/` |

Cách phân loại này theo chuẩn Agent Skills. Nền tảng khác có thể quy định khác.

```
travel-planning/
├── SKILL.md
├── scripts/
│   ├── estimate_budget
│   └── check_itinerary
├── references/
│   ├── budget-guide.md
│   ├── transport-guide.md
│   └── vietnam-destinations.md
└── assets/
    └── itinerary-template.md
```

---

## 1. Skill Name (bắt buộc)

**Vai trò:** định danh của skill, dùng để quản lý và gọi skill.

**Ví dụ:** `travel-planning`

- Chỉ dùng chữ thường, số và dấu gạch nối, tối đa 64 ký tự.
- Nên trùng với tên thư mục.
- Tránh tên mơ hồ như `helper` hay `travel-stuff`.

## 2. Description (bắt buộc)

**Vai trò:** cho agent biết skill **làm gì** và **khi nào dùng**. Đây là phần quan trọng nhất để kích hoạt đúng, vì ban đầu agent chỉ thấy tên và mô tả, chưa đọc nội dung bên trong.

**Ví dụ:**

> Lập lịch trình du lịch theo ngày, đề xuất điểm tham quan, ước tính ngân sách và gợi ý phương tiện di chuyển. Dùng khi người dùng muốn lên kế hoạch cho một chuyến đi, hỏi đi đâu, chơi gì, tốn bao nhiêu tiền hoặc đi bằng gì, kể cả khi không nói từ "du lịch".

**Chưa tốt:** "Hỗ trợ du lịch." Câu này quá chung, không nói khi nào dùng.

## 3. Trigger Conditions (nên thiết kế rõ)

**Vai trò:** xác định ranh giới kích hoạt. Khi triển khai, hãy đưa các điều kiện chính vào Description, vì phần thân skill chỉ được đọc **sau khi** đã kích hoạt.

| Tình huống | Ví dụ câu hỏi | Kích hoạt? |
|---|---|---|
| Lập lịch trình | "Lên lịch 3 ngày 2 đêm ở Đà Nẵng" | Có |
| Gợi ý địa điểm | "Tháng 3 nên đi đâu ngắm hoa?" | Có |
| Ngân sách | "Đi Thái Lan 5 ngày hết bao nhiêu?" | Có |
| Di chuyển | "Từ Hà Nội đi Sa Pa bằng gì tiện?" | Có |
| Kiến thức địa lý | "Thủ đô của Úc là gì?" | Không |
| Di chuyển hằng ngày | "Đường đi làm nào ít kẹt xe?" | Không |

Các câu "Không" cũng quan trọng, dùng để kiểm thử xem skill có kích hoạt nhầm không.

## 4. Instructions (bắt buộc)

**Vai trò:** quy trình và quy tắc mà agent làm theo sau khi skill được kích hoạt.

**Ví dụ:**

1. **Thu thập thông tin:** điểm đến, điểm xuất phát, ngày đi, số người, ngân sách, sở thích. Chỉ hỏi những gì còn thiếu và ảnh hưởng lớn đến kết quả; phần còn lại thì nêu giả định.
2. **Xác định phạm vi:** nếu người dùng chỉ hỏi phương tiện thì trả lời phương tiện, không dựng cả lịch trình.
3. **Đề xuất địa điểm:** phù hợp sở thích, mùa và thời tiết.
4. **Xếp lịch:** gom các điểm gần nhau, tối đa khoảng 3–4 hoạt động mỗi ngày, chừa thời gian nghỉ và di chuyển.
5. **Gợi ý phương tiện:** so sánh 2–3 phương án theo giá, thời gian và độ tiện.
6. **Ước tính ngân sách:** chia theo đi lại, lưu trú, ăn uống, vé tham quan và dự phòng 10–15%.
7. **Kiểm tra trước khi trả lời:** tổng tiền, giờ mở cửa, lịch có khả thi không.

**Quy tắc chung:**
- Không bịa giá vé, giờ mở cửa hay chuyến bay.
- Ghi rõ giá là ước tính hay đã tra cứu, kèm ngày tra.
- Không tự đặt vé hoặc thanh toán.
- Nhắc kiểm tra visa và hộ chiếu khi đi nước ngoài, dựa trên nguồn chính thức.

## 5. Tools (tùy chọn)

**Vai trò:** khả năng bên ngoài để lấy dữ liệu hoặc hành động. Skill không tự tạo ra tool, chỉ hướng dẫn cách dùng những tool mà môi trường cung cấp.

| Tool | Dùng để | Khi không có |
|---|---|---|
| Web search | Tra giá, giờ mở cửa, quy định visa | Nói rõ số liệu có thể đã cũ |
| Weather API | Xem dự báo để xếp hoạt động | Dựa vào khí hậu theo mùa |
| Maps API | Tính khoảng cách, thời gian di chuyển | Ước lượng và ghi chú |
| Flight/Hotel API | Lấy giá và chỗ trống | Đưa khoảng giá tham khảo |

Trường `allowed-tools` dùng để cấp quyền trước cho tool, mức hỗ trợ tùy nền tảng.

## 6. Scripts (tùy chọn)

**Vai trò:** xử lý những việc cần **chính xác và lặp lại được**, thay vì để mô hình tự tính.

| Script | Đầu vào | Đầu ra |
|---|---|---|
| `estimate_budget` | Số người, số đêm, đơn giá, tỷ lệ dự phòng | Bảng chi phí và tổng |
| `check_itinerary` | Lịch trình, giờ mở cửa, thời gian di chuyển | Danh sách xung đột |
| `convert_currency` | Số tiền, tỷ giá đã tra | Số tiền quy đổi |

Ở phiên bản đầu có thể **chưa cần script**. Hãy thêm khi thấy agent hay tính sai hoặc phải làm lại cùng một việc.

## 7. Resources (tùy chọn)

**Vai trò:** tài liệu và mẫu chỉ được đọc khi cần, giúp `SKILL.md` gọn và tiết kiệm ngữ cảnh.

| File | Nội dung | Khi nào đọc |
|---|---|---|
| `references/budget-guide.md` | Các mức chi tiết kiệm, trung bình, cao cấp | Khi ước tính chi phí |
| `references/transport-guide.md` | Ưu nhược điểm của máy bay, tàu, xe khách, xe máy | Khi gợi ý di chuyển |
| `references/vietnam-destinations.md` | Điểm đến, mùa đẹp, lưu ý | Khi đề xuất địa điểm |
| `assets/itinerary-template.md` | Mẫu trình bày: Ngày, Buổi, Hoạt động, Di chuyển, Chi phí | Khi xuất kết quả |

Trong `SKILL.md` cần ghi rõ khi nào đọc file nào. Dữ liệu dễ thay đổi như giá và tỷ giá nên tra trực tiếp, không ghi cứng.

---

## Lộ trình triển khai

1. **Bản tối thiểu:** chỉ `SKILL.md` gồm name, description và instructions.
2. **Kiểm thử:** dùng các câu ở mục 3, thêm trường hợp thiếu thông tin và ngân sách quá thấp.
3. **Mở rộng:** thêm resources, tool và script dựa trên lỗi quan sát được.
