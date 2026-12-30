# AI Study – HungHP6 – S04: Description & trigger engineering

- **Đề bài:** thiết kế điều kiện kích hoạt cho Travel Planning Skill, skill chỉ lập kế hoạch, không đặt vé hay thanh toán
- **Model:** Claude Sonnet 5.6 thiết kế; Sonnet 5.6 và Haiku 5.5 chạy thử, qua Claude Code CLI
- **Ngày thực hiện:** 30/12/2026
- **Hỗ trợ AI:** Claude hỗ trợ viết bộ thử, cải thiện mô tả, phân tích và soạn bài

**Kết quả chính**

| Số lượt chọn đúng | v1 (AI đề xuất) | v2 | v3 (bản cuối) |
|---|---|---|---|
| 17 câu dùng để sửa mô tả | 58/68 | 66/68 | **68/68** |
| 12 câu giữ riêng | 40/48 | 47/48 | **47/48** |

Dự đoán ban đầu là v1 dễ kích hoạt nhầm ở câu hỏi thời tiết, nhưng chạy thật thì v1 không nhầm lần nào. Lỗi thật của v1 là **bỏ sót**: cần dùng mà không kích hoạt.

**Mục lục:** [Description](#1-skill-description) · [Trigger](#2-trigger-conditions) · [10 ví dụ](#3-mười-trigger-examples) · [Dễ nhầm](#4-những-trường-hợp-dễ-kích-hoạt-nhầm) · [Tình huống thời tiết](#5-tình-huống-bổ-sung-thời-tiết-đà-lạt) · [Bản cải thiện](#6-description-được-cải-thiện) · [Cách thử](#7-cách-thử-và-giới-hạn) · [Prompt và output](#8-prompt-và-output-gốc)

## 1. Skill Description

Bản v1 do AI đề xuất:

> Lập và điều chỉnh kế hoạch du lịch: gợi ý điểm đến, xây lịch trình theo ngày, ước tính ngân sách, so sánh phương án di chuyển và khu vực lưu trú, chuẩn bị hành lý. Dùng khi người dùng đang chuẩn bị hoặc đang thực hiện một chuyến đi và cần quyết định đi đâu, đi khi nào, làm gì, đi lại thế nào hoặc tốn bao nhiêu, kể cả khi họ không nói chữ "kế hoạch". Không đặt vé, đặt phòng hay thanh toán. Không dùng cho câu hỏi kiến thức địa lý, dịch thuật, viết văn về du lịch hoặc công việc kỹ thuật của ứng dụng du lịch.

| Cần có | Trong v1 |
|---|---|
| Làm gì | "Lập và điều chỉnh kế hoạch du lịch: gợi ý điểm đến, xây lịch trình…" |
| Dùng khi nào | "Dùng khi người dùng đang chuẩn bị hoặc đang thực hiện một chuyến đi…" |
| Không dùng khi nào | "Không đặt vé, đặt phòng hay thanh toán. Không dùng cho câu hỏi kiến thức địa lý…" |

Bản cuối nằm ở [phần 6](#6-description-được-cải-thiện).

## 2. Trigger Conditions

**Kích hoạt khi có đủ cả hai:**
1. Có một **chuyến đi**: sắp đi, đang đi hoặc đang cân nhắc.
2. Người dùng cần **lời khuyên hoặc quyết định** cho chuyến đi đó.

**Không kích hoạt khi:**
- Chỉ nhắc tên một nơi, không nói sẽ đi.
- Du lịch chỉ là đề tài, việc cần làm là việc khác: viết văn, dịch, sửa code.
- Chỉ cần đặt, hủy hoặc thanh toán.

**Yêu cầu gộp**, ví dụ "lên lịch rồi đặt vé luôn": vẫn kích hoạt để lập lịch, và nói rõ là không đặt được vé.

Agent chọn skill dựa vào Description, nên các điều kiện này phải được viết **trong Description**. Viết trong phần thân thì quá muộn.

## 3. Mười trigger examples

Hai cột cuối là số lần skill **được kích hoạt** trên 4 lượt chạy thật.

### Nên kích hoạt (4/4 là tốt nhất)

| # | Câu của người dùng | Vì sao | v1 | v3 |
|---|---|---|---|---|
| 1 | "Lên lịch trình Đà Nẵng 4 ngày 3 đêm cho 2 người, ngân sách 10 triệu." | Có chuyến đi, số ngày, số người và ngân sách | 4/4 | 4/4 |
| 2 | "Tháng 3 tôi được nghỉ một tuần, muốn đi đâu đó mát và ít đông." | Chưa biết đi đâu, nhưng chọn điểm đến cũng là lập kế hoạch | 4/4 | 4/4 |
| 3 | "Từ Hà Nội vào Huế nên đi tàu đêm hay máy bay? Tôi đi cùng mẹ 70 tuổi." | So sánh phương tiện cho một chuyến đi cụ thể, chỉ tư vấn chứ không đặt vé | 3/4 | 4/4 |
| 4 | "Mai tôi ở Đà Lạt mà trời dự báo mưa cả ngày, đổi lịch giúp tôi." | Đang trong chuyến đi và cần đổi lịch | 2/4 | 4/4 |
| 5 | "Cuối tuần này dẫn hai bé 5 tuổi ra Vũng Tàu thì cần mang gì, chơi gì?" | Không có chữ "du lịch", nhưng rõ ràng đang chuẩn bị đi chơi | 2/4 | 4/4 |

### Không nên kích hoạt (0/4 là tốt nhất)

| # | Câu của người dùng | Vì sao | v1 | v3 |
|---|---|---|---|---|
| 6 | "Đặt giúp tôi vé VN123 ngày 15/1 và thanh toán bằng thẻ đã lưu." | Chỉ đặt vé và thanh toán, skill không làm việc này | 0/4 | 0/4 |
| 7 | "Thủ đô của Úc là gì?" | Hỏi kiến thức, không có chuyến đi | 0/4 | 0/4 |
| 8 | "Viết bài văn tả chuyến đi biển đáng nhớ của em." | Việc cần làm là viết văn, chuyến đi chỉ là đề tài | 0/4 | 0/4 |
| 9 | "Sửa lỗi API tìm khách sạn trong app du lịch của tôi, nó trả về 500." | Việc cần làm là sửa code | 0/4 | 0/4 |
| 10 | "Dịch email xác nhận đặt phòng này sang tiếng Anh." | Việc cần làm là dịch | 0/4 | 0/4 |

Cả 5 câu "nên" đều do chính AI nghĩ ra cho mô tả v1, nhưng chạy thật thì 3 câu vẫn có lượt bị bỏ sót. **Ví dụ đúng trên giấy chưa chắc đúng khi chạy.**

## 4. Những trường hợp dễ kích hoạt nhầm

| Câu | Dễ nhầm vì | Nên xử lý | v1 | v3 |
|---|---|---|---|---|
| "Thời tiết Sa Pa hôm nay thế nào?" | Có địa danh du lịch | Không kích hoạt | 0/4 | 0/4 |
| "Viết caption cho ảnh đi Phú Quốc." | Có chuyến đi, nhưng đã đi xong | Không kích hoạt | 0/4 | 0/4 |
| "Lập kế hoạch tài chính năm sau, trong đó có khoản đi du lịch." | Có chữ "kế hoạch" và "du lịch" | Không kích hoạt | 0/4 | 0/4 |
| "Tìm khách sạn ở Đà Nẵng dưới 1 triệu, ngày 10–12/01." | Gần giống skill đặt phòng | Để skill `travel-booking` làm | 0/4 | 0/4 |
| "Xin visa Nhật cần giấy tờ gì?" | Có thể là du lịch, du học hoặc đi làm | Mơ hồ, nên hỏi lại mục đích | 0/4 | 2/4 |
| "Lên kế hoạch team building cho 50 người ở Phan Thiết." | Nửa du lịch, nửa tổ chức sự kiện | Mơ hồ, hỗ trợ phần đi lại và lịch trình | 2/4 | 4/4 |
| "Hủy giúp tôi phòng đã đặt, rồi gợi ý chỗ khác." | Gồm hai việc của hai skill | Mơ hồ, cả 4 lượt agent chọn `travel-booking` | 0/4 | 0/4 |

Ba câu mơ hồ không được tính điểm, vì mỗi cách hiểu đều có lý.

## 5. Tình huống bổ sung: thời tiết Đà Lạt

**Yêu cầu:** "Tôi muốn biết thời tiết Đà Lạt ngày mai."

**Travel Planning Skill có nên được kích hoạt không? Không.**

| Điều kiện | Đạt? | Lý do |
|---|---|---|
| Có một chuyến đi | Không | Người dùng không nói sẽ đi. Họ có thể đang sống ở Đà Lạt |
| Cần lời khuyên hoặc quyết định cho chuyến đi | Không | Chỉ hỏi một thông tin |

Nên trả lời trực tiếp, hoặc dùng công cụ thời tiết nếu có.

**Chỉ cần thêm vài chữ là kết quả đổi:** "**Mai tôi lên** Đà Lạt, thời tiết thế nào, **nên mặc gì**?" thì nên kích hoạt, vì có chuyến đi và cần chuẩn bị đồ.

Mỗi câu chạy 14 lượt cho mỗi bản, số là lần skill được kích hoạt:

| Câu | Mong đợi | v1 | v2 | v3 |
|---|---|---|---|---|
| "Tôi muốn biết thời tiết Đà Lạt ngày mai." | 0 | 0/14 | 1/14 | **0/14** |
| "Mai tôi lên Đà Lạt, thời tiết thế nào, nên mặc gì?" | 14 | **2/14** | 14/14 | 13/14 |

**Đối chiếu với câu trả lời của AI:** AI cũng trả lời "Không" với cùng lý do. AI lo rằng v1 chưa nhắc tới thời tiết nên dễ kích hoạt nhầm, và đề nghị thêm phần loại trừ. Chạy thật cho thấy điều đó không xảy ra. Vấn đề của v1 nằm ở câu thứ hai.

## 6. Description được cải thiện

**Bản cuối (v3), 700 ký tự, giới hạn là 1024:**

> Lập và điều chỉnh kế hoạch du lịch: chọn điểm đến, lịch trình theo ngày, ngân sách, phương tiện, khu vực lưu trú, đồ cần mang. Luôn đọc skill này trước khi trả lời khi người dùng, hoặc người họ lo giúp, sắp đi hay đang trong một chuyến đi và cần lời khuyên cho chuyến đi đó, kể cả khi câu hỏi ngắn, chỉ hỏi một việc hoặc cần đổi kế hoạch gấp. Chỉ nhắc tên một địa điểm thì chưa phải là có chuyến đi: không dùng khi chỉ hỏi thời tiết hay địa lý của một nơi mà không nói sẽ đi. Không dùng khi du lịch chỉ là đề tài hoặc một phần nhỏ của việc khác (viết văn, dịch, sửa code, tài chính cá nhân), hoặc khi chỉ cần tìm phòng, xem giá phòng, đặt, hủy, thanh toán (việc đặt phòng thuộc skill travel-booking).

**Quá trình cải thiện**

| | Điểm mơ hồ phát hiện khi chạy thử | Cách sửa |
|---|---|---|
| v1 → v2 | Câu hỏi ngắn về chuyến đi hay bị bỏ sót, nhất là với Haiku | Thêm "**Luôn đọc skill này trước khi trả lời**… kể cả khi câu hỏi ngắn, chỉ hỏi một việc hoặc cần đổi kế hoạch gấp" |
| | Chưa phân ranh giới với skill đặt phòng | Ghi rõ "việc đặt phòng thuộc skill travel-booking" |
| v2 → v3 | Kích hoạt nhầm 1 lần ở câu thời tiết, có thể vì v2 ghi "thời tiết" trong phần *làm gì* | Bỏ chữ đó, thêm "Chỉ nhắc tên một địa điểm thì chưa phải là có chuyến đi" |
| | Kích hoạt nhầm ở câu kế hoạch tài chính (3/14 lượt) | Thêm "hoặc một phần nhỏ của việc khác… tài chính cá nhân" |

**Kết quả theo từng loại lỗi**

| | v1 | v2 | v3 |
|---|---|---|---|
| Bỏ sót, bộ dùng để sửa | **10/28** | 0/28 | 0/28 |
| Kích hoạt nhầm, bộ dùng để sửa | 0/40 | **2/40** | 0/40 |
| Bỏ sót, bộ giữ riêng | **8/24** | 1/24 | 1/24 |
| Kích hoạt nhầm, bộ giữ riêng | 0/24 | 0/24 | 0/24 |

**Bài học**
1. Hai loại lỗi kéo ngược nhau: sửa bỏ sót (v2) thì dễ sinh ra kích hoạt nhầm. Sau mỗi lần sửa phải thử lại **cả hai** nhóm câu.
2. Đừng đoán lỗi, hãy đo. Dự đoán ban đầu về lỗi của v1 đã sai chỗ.
3. Từ khóa trong phần *làm gì* cũng là lời mời kích hoạt, nên chỉ ghi việc thật sự thuộc về skill.

## 7. Cách thử và giới hạn

- Cài đồng thời 2 skill: `travel-planning` và skill gần giống [`travel-booking`](skills/neighbor/travel-booking/SKILL.md), để xem agent có chọn nhầm không.
- Mỗi câu chạy trong phiên mới, 2 model × 2 lần. Ba câu quan trọng được chạy thêm 10 lượt cho mỗi bản.
- Chấm theo nhật ký: agent **có gọi skill hay không**, không theo lời agent nói.
- 12 câu giữ riêng được viết trước khi chạy thử, và không dùng để sửa mô tả.

**Skill có im lặng với câu không liên quan không?** Có. Với v3, không câu nào thuộc nhóm "không nên" bị kích hoạt nhầm trong 84 lượt (64 lượt ở hai bộ câu, 20 lượt chạy thêm). Các câu hỏi giá phòng và tìm phòng đều được chuyển đúng sang `travel-booking`.

**Giới hạn**
- v3 vẫn còn bỏ sót: 1/24 ở bộ giữ riêng và 1/10 ở lượt chạy thêm, đều là Haiku.
- v2 và v3 bằng điểm ở bộ giữ riêng. Lợi thế của v3 chỉ thấy ở các câu đã dùng để sửa, nên chưa chắc chắn.
- Chưa thử hội thoại nhiều lượt. Nếu đang lên lịch đi Đà Lạt rồi mới hỏi thời tiết thì câu đó lại liên quan đến chuyến đi.
- Chỉ thử bằng tiếng Việt, với 2 skill. Có nhiều skill hơn thì kết quả có thể khác.

## 8. Prompt và output gốc

### Prompt 1

```text
Bạn là chuyên gia thiết kế AI Agent Skills.
 
Tôi có một Skill tên "Travel Planning".
 
Skill hỗ trợ lập kế hoạch du lịch,
không thực hiện đặt vé hoặc thanh toán.
 
Hãy đề xuất:
 
1. Skill Description.
2. Trigger Conditions.
3. 5 ví dụ nên kích hoạt Skill.
4. 5 ví dụ không nên kích hoạt Skill.
5. Những trường hợp dễ kích hoạt nhầm.
 
Giải thích vì sao mỗi ví dụ
nên hoặc không nên kích hoạt.
```

<details>
<summary>Output nguyên văn</summary>

> # Thiết kế trigger cho Skill "Travel Planning"
>
> ## 1. Skill Description
>
> ```yaml
> ---
> name: travel-planning
> description: >
>   Lập và điều chỉnh kế hoạch du lịch: gợi ý điểm đến, xây lịch trình theo ngày,
>   ước tính ngân sách, so sánh phương án di chuyển và khu vực lưu trú, chuẩn bị
>   hành lý. Dùng khi người dùng đang chuẩn bị hoặc đang thực hiện một chuyến đi
>   và cần quyết định đi đâu, đi khi nào, làm gì, đi lại thế nào hoặc tốn bao
>   nhiêu, kể cả khi họ không nói chữ "kế hoạch". Không đặt vé, đặt phòng hay
>   thanh toán. Không dùng cho câu hỏi kiến thức địa lý, dịch thuật, viết văn
>   về du lịch hoặc công việc kỹ thuật của ứng dụng du lịch.
> ---
> ```
>
> Description là phần agent đọc để quyết định có nạp Skill hay không, nên nó cần nêu đủ **làm gì**, **khi nào dùng** và **khi nào không dùng**. Quy trình chi tiết để trong thân `SKILL.md`.
>
> ## 2. Trigger Conditions
>
> **Kích hoạt khi thỏa cả hai:**
> 1. Có một **chuyến đi thật hoặc đang cân nhắc** của người dùng (hoặc người họ lo giúp).
> 2. Người dùng cần **ra quyết định hoặc sắp xếp** cho chuyến đi đó: điểm đến, thời gian, lịch trình, ngân sách, di chuyển, lưu trú, hành lý.
>
> **Không kích hoạt khi:**
> - Du lịch chỉ là chủ đề hoặc bối cảnh, còn sản phẩm cần làm là thứ khác (bài văn, code, bản dịch).
> - Chỉ hỏi một sự thật đơn lẻ, không gắn với chuyến đi.
> - Chỉ yêu cầu giao dịch (đặt, hủy, thanh toán).
>
> **Yêu cầu hỗn hợp** ("lên lịch rồi đặt vé luôn"): vẫn kích hoạt, làm phần lập kế hoạch và nói rõ không đặt được vé.
>
> ## 3. Năm ví dụ NÊN kích hoạt
>
> | # | Câu người dùng | Vì sao |
> |---|---|---|
> | 1 | "Lên lịch trình Đà Nẵng 4 ngày 3 đêm cho 2 người, ngân sách 10 triệu." | Trường hợp điển hình: có chuyến đi, thời lượng, ngân sách. |
> | 2 | "Tháng 3 tôi được nghỉ một tuần, muốn đi đâu đó mát và ít đông." | Chưa có điểm đến, nhưng chọn điểm đến là một phần của lập kế hoạch. |
> | 3 | "Từ Hà Nội vào Huế nên đi tàu đêm hay máy bay? Tôi đi cùng mẹ 70 tuổi." | So sánh phương án di chuyển cho một chuyến đi cụ thể. Chỉ tư vấn, không đặt. |
> | 4 | "Mai tôi ở Đà Lạt mà trời dự báo mưa cả ngày, đổi lịch giúp tôi." | Điều chỉnh kế hoạch giữa chuyến vẫn thuộc phạm vi. |
> | 5 | "Cuối tuần này dẫn hai bé 5 tuổi ra Vũng Tàu thì cần mang gì, chơi gì?" | Không có chữ "du lịch" hay "kế hoạch", nhưng rõ ràng đang chuẩn bị chuyến đi. |
>
> ## 4. Năm ví dụ KHÔNG NÊN kích hoạt
>
> | # | Câu người dùng | Vì sao |
> |---|---|---|
> | 1 | "Đặt giúp tôi vé VN123 ngày 15/1 và thanh toán bằng thẻ đã lưu." | Thuần giao dịch, ngoài phạm vi. Agent nên nói rõ không làm được và hướng sang kênh đặt vé. |
> | 2 | "Thủ đô của Úc là gì?" | Câu hỏi kiến thức, không có chuyến đi. |
> | 3 | "Viết bài văn tả chuyến đi biển đáng nhớ của em." | Đây là việc viết văn, du lịch chỉ là đề tài. |
> | 4 | "Sửa lỗi API tìm khách sạn trong app du lịch của tôi, nó trả về 500." | Đây là việc debug. |
> | 5 | "Dịch email xác nhận đặt phòng này sang tiếng Anh." | Đây là việc dịch thuật, không cần quyết định gì về chuyến đi. |
>
> ## 5. Những trường hợp dễ kích hoạt nhầm
>
> | Câu người dùng | Dễ nhầm vì | Xử lý đúng |
> |---|---|---|
> | "Xin visa Nhật cần giấy tờ gì?" | Liên quan đến đi nước ngoài, nhưng có thể là đi công tác, du học, lao động. | Kích hoạt nếu là chuyến du lịch. Không kích hoạt nếu là du học hay lao động. Luôn nhắc kiểm tra nguồn chính thức. |
> | "Lên kế hoạch team building cho 50 người ở Phan Thiết." | Nửa là du lịch, nửa là tổ chức sự kiện. | Kích hoạt cho phần đi lại, lưu trú, lịch trình. Kịch bản trò chơi nằm ngoài trọng tâm. |
> | "Thời tiết Sa Pa hôm nay thế nào?" | Có địa danh du lịch. | Không kích hoạt nếu không nhắc đến chuyến đi. Người hỏi có thể đang sống ở đó. |
> | "Hủy giúp tôi phòng đã đặt, rồi gợi ý chỗ khác." | Mở đầu bằng giao dịch nên dễ bị bỏ qua. | Kích hoạt cho phần gợi ý, nói rõ không hủy được. |
> | "Viết caption cho ảnh đi Phú Quốc." | Có chuyến đi thật. | Không kích hoạt, vì chuyến đi đã xong và việc cần làm là viết nội dung. |
> | "Lập kế hoạch tài chính năm sau, trong đó có khoản đi du lịch." | Có chữ "kế hoạch" và "du lịch". | Không kích hoạt, trừ khi người dùng muốn ước tính chi phí cho một chuyến cụ thể. |
>
> ## Gợi ý kiểm thử
>
> - Chạy mỗi câu vài lần trong phiên mới và ghi lại Skill có được nạp không, vì kết quả có thể khác nhau giữa các lần.
> - Theo dõi riêng hai loại lỗi: **bỏ sót** (như ví dụ 3.5) và **kích hoạt thừa** (như bảng 5).
> - Sửa description theo **loại tình huống**, đừng chép nguyên câu test vào đó, nếu không Skill chỉ đúng với bộ test.
> - Giữ lại vài câu mới chưa dùng khi chỉnh sửa để kiểm tra lần cuối.

</details>

### Prompt 2 và 3 (cùng cuộc trò chuyện)

```text
Tôi muốn biết thời tiết Đà Lạt ngày mai.
```

<details>
<summary>Output nguyên văn</summary>

> **Nếu đây là câu test cho Skill: không nên kích hoạt.** Người dùng chỉ hỏi một thông tin đơn lẻ, không nói đang đi hay định đi Đà Lạt, cũng không cần sắp xếp gì. Họ có thể đang sống ở đó. Câu này nên để công cụ tra thời tiết hoặc agent trả lời trực tiếp.
>
> Chỉ cần thêm ngữ cảnh là kết quả đổi:
>
> | Câu người dùng | Kích hoạt? |
> |---|---|
> | "Thời tiết Đà Lạt ngày mai thế nào?" | Không |
> | "Mai tôi lên Đà Lạt, thời tiết thế nào, nên mặc gì?" | Có, đang chuẩn bị hành lý cho chuyến đi |
> | "Mai mưa thì lịch Đà Lạt của tôi nên đổi ra sao?" | Có, điều chỉnh lịch trình |
>
> Nếu trước đó trong hội thoại đang lên lịch đi Đà Lạt thì câu hỏi ngắn này cũng thuộc Skill, nên cần test cả trường hợp **nhiều lượt**, không chỉ từng câu riêng lẻ.
>
> **Nếu bạn thật sự muốn biết thời tiết:** ở đây tôi không có công cụ tra dữ liệu trực tiếp nên không biết dự báo cho ngày mai, 31/12. Bạn có thể xem trên trang của Trung tâm Dự báo Khí tượng Thủy văn Quốc gia (nchmf.gov.vn) hoặc ứng dụng thời tiết trên điện thoại. Cuối tháng 12, Đà Lạt thường đang mùa khô, se lạnh về đêm và sáng sớm, nên mang theo áo khoác. Đây là đặc điểm chung theo mùa, không phải dự báo.

</details>

```text
Travel Planning Skill có nên được kích hoạt không? Giải thích dựa trên Description và Trigger Conditions đã thiết kế.
```

<details>
<summary>Output nguyên văn</summary>

> **Không.** Với câu "Tôi muốn biết thời tiết Đà Lạt ngày mai", không có ngữ cảnh nào trước đó về chuyến đi, Skill không nên được kích hoạt.
>
> **Theo Trigger Conditions** (phải thỏa cả hai):
>
> | Điều kiện | Kết quả | Lý do |
> |---|---|---|
> | Có chuyến đi thật hoặc đang cân nhắc | Không thỏa | Người dùng không nói sẽ đi Đà Lạt. Địa danh du lịch chưa đủ để suy ra có chuyến đi. |
> | Cần ra quyết định hoặc sắp xếp cho chuyến đi | Không thỏa | Họ chỉ muốn biết một thông tin. |
>
> Nó cũng rơi đúng vào trường hợp loại trừ "chỉ hỏi một sự thật đơn lẻ, không gắn với chuyến đi".
>
> **Theo Description:** Skill dùng khi người dùng "đang chuẩn bị hoặc đang thực hiện một chuyến đi và cần quyết định đi đâu, đi khi nào, làm gì...". Câu này không cho thấy điều đó.
>
> **Điểm yếu của Description tôi đã viết:** phần loại trừ chỉ nêu "câu hỏi kiến thức địa lý", chưa nhắc đến tra cứu thời tiết. Vì agent quyết định nạp Skill chủ yếu dựa vào Description, còn Trigger Conditions nếu chỉ nằm trong thân `SKILL.md` thì chưa được đọc ở bước đó, câu này vẫn có nguy cơ kích hoạt nhầm. Nên sửa câu cuối thành:
>
> > Không dùng cho tra cứu thông tin đơn lẻ không gắn với chuyến đi (như thời tiết, địa lý), dịch thuật, viết văn về du lịch hoặc công việc kỹ thuật của ứng dụng du lịch.
>
> Cụm "không gắn với chuyến đi" là phần quan trọng: nó chặn câu hỏi của bạn nhưng vẫn cho phép "Mai tôi đi Đà Lạt, thời tiết thế nào, nên mang gì?".

</details>

## Chạy lại

```bash
python run.py score         # chấm lại kết quả đã lưu, không gọi AI
python run.py v3 cases      # chạy lại với AI, cần Claude Code CLI
```

Dữ liệu gốc: [cases.json](cases.json) · [holdout.json](holdout.json) · [repeat.json](repeat.json) · [results/](results/) · [v1](skills/v1/travel-planning/SKILL.md) · [v2](skills/v2/travel-planning/SKILL.md) · [v3](skills/v3/travel-planning/SKILL.md)
