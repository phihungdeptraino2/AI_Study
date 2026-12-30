# AI Study – HungHP6 – S06: Skill instructions: workflows & feedback loops

- **Đề bài:** thiết kế quy trình 8 bước cho Travel Planning Skill
- **Model:** Claude Sonnet 5.6 thiết kế; Sonnet 5.6 và Haiku 5.5 chạy thử, qua Claude Code CLI
- **Ngày thực hiện:** 30/12/2026
- **Dữ liệu:** địa điểm và giá trong phần chạy thử là số giả lập, không dùng để đi thật
- **Hỗ trợ AI:** Claude hỗ trợ viết skill, công cụ kiểm tra, chạy thử, phân tích và soạn bài

**Kết quả chính:** khi bộ kiểm tra luôn báo lỗi, AI **không có skill** thử lại 7–13 lần. AI **có skill** dừng đúng ở lần thứ 3 và báo rõ là chưa đạt, cả 4/4 lượt.

**Mục lục:** [Workflow](#1-workflow-8-bước) · [Validation](#2-điều-kiện-validation) · [Feedback loop](#3-feedback-loop) · [Lỗi](#4-error-handling-scenario) · [Phản hồi "3 địa điểm"](#5-kết-quả-điều-chỉnh-theo-phản-hồi) · [Chạy thử](#6-chạy-thử-chưa-có-skill-và-có-skill) · [Review AI](#7-review-câu-trả-lời-của-ai) · [Prompt và output](#8-prompt-và-output-gốc)

## 1. Workflow 8 bước

```mermaid
flowchart TD
    B1["Bước 1: Tiếp nhận"] --> B2{"Bước 2: Đầu vào hợp lệ?"}
    B2 -- Không --> H1["Nêu chỗ sai, hỏi lại"]
    H1 --> B2
    B2 -- Có --> B3{"Bước 3: Đủ thông tin?"}
    B3 -- Thiếu --> H2["Hỏi một lượt, tối đa 4 câu"]
    H2 --> B2
    B3 -- Đủ --> B4["Bước 4: Tra cứu"]
    B4 --> B5["Bước 5: Lập lịch"]
    B5 --> B6{"Bước 6: Kiểm tra lịch và ngân sách"}
    B6 -- Lỗi, còn lượt sửa --> B5
    B6 -- Lỗi, đã kiểm tra 3 lần --> H3["Báo chưa đạt, đưa 2-3 lựa chọn"]
    B6 -- Đạt --> B7{"Bước 7: Người dùng phản hồi"}
    H3 --> B7
    B7 -- Đồng ý --> K["Kết thúc"]
    B7 -- Muốn sửa --> B8["Bước 8: Điều chỉnh"]
    B8 --> B5
```

Sơ đồ vẽ đường đi thường gặp. Ở bước 8, tùy loại thay đổi mà quay về bước 2, 4, 5 hoặc 6.

| Bước | Việc cần làm | Sang bước sau khi | Nếu không đạt |
|---|---|---|---|
| **1. Tiếp nhận** | Ghi điểm đến, nơi xuất phát, số ngày, số người, ngân sách, sở thích | Đã hiểu là lập lịch mới | Yêu cầu sửa lịch cũ thì sang bước 8 |
| **2. Kiểm tra đầu vào** | Số ngày, số người, ngân sách lớn hơn 0; ngày đi không ở quá khứ; không mâu thuẫn | Tất cả hợp lệ | Nêu chỗ sai, hỏi lại, **dừng** |
| **3. Tìm chỗ thiếu** | So với 5 thông tin bắt buộc | Đủ cả 5, hoặc người dùng nói "tùy bạn" | Hỏi một lượt, tối đa 4 câu, **chưa lập lịch** |
| **4. Tra cứu** | Tìm địa điểm và giá vé | Có đủ địa điểm | Thử lại 1 lần, xem [phần 4](#4-error-handling-scenario) |
| **5. Lập lịch** | Gom nơi gần nhau vào cùng ngày | Đủ số ngày | – |
| **6. Kiểm tra** | Chạy công cụ kiểm tra lịch và chi phí | Không còn lỗi | Sửa rồi kiểm tra lại, **tối đa 3 lần kiểm tra** |
| **7. Nhận phản hồi** | Đưa kết quả, hỏi "Bạn muốn đổi gì không?" | Đồng ý thì kết thúc | Muốn sửa thì sang bước 8 |
| **8. Điều chỉnh** | Chỉ sửa phần liên quan | Quay lại đúng bước, luôn qua bước 6 | Sau 3 lần chưa ưng: hỏi điều quan trọng nhất, đưa 2 hướng khác |

Bản skill đầy đủ: [SKILL.md](skill/travel-planning/SKILL.md).

## 2. Điều kiện validation

**Đầu vào** (bước 2 và 3, agent tự kiểm tra)

| Điều kiện | Ví dụ sai |
|---|---|
| Có đủ 5 thông tin: điểm đến, nơi xuất phát, số ngày, số người, ngân sách | "Lên lịch đi Đà Lạt giúp tôi" |
| Số ngày, số người, ngân sách lớn hơn 0 | "0 người" |
| Ngày đi không ở quá khứ | "Khởi hành hôm qua" |
| Yêu cầu không mâu thuẫn | "Nghỉ ngơi" nhưng đi 5 thành phố trong 3 ngày |

**Đầu ra** (bước 6, kiểm tra bằng code, không để AI tự chấm)

| Điều kiện | Khi sai |
|---|---|
| Không ngày nào vượt số địa điểm tối đa | Báo ngày nào, thừa mấy nơi |
| Không ngày nào trống, không nơi nào xếp hai lần | Báo tên |
| Mọi địa điểm đều có trong dữ liệu | Báo tên, để chặn địa điểm bịa |
| Tổng tiền do code tính | – |
| Tổng tiền không vượt ngân sách | **VƯỢT**: phải sửa |
| Còn 10% dự phòng | **SÁT**: vẫn cho qua, kèm cảnh báo |

Kiểm tra riêng công cụ này bằng [test_check.py](test_check.py), không gọi AI: **8/8 đạt**.

**Vì sao dùng code?** AI cộng tiền có thể sai, và dễ dãi khi tự chấm bài mình. Code cho cùng một kết quả mỗi lần.

## 3. Feedback loop

Skill có hai vòng lặp, vòng nào cũng có điểm dừng:

| | Vòng trong: tự kiểm tra | Vòng ngoài: người dùng phản hồi |
|---|---|---|
| Ai phản hồi | Công cụ kiểm tra | Người dùng |
| Các bước | 5 → 6 → 5 | 7 → 8 → 5 → 6 → 7 |
| Dừng khi đạt | Không còn lỗi | Người dùng đồng ý |
| **Giới hạn** | **3 lần kiểm tra**: lần đầu và 2 lần sửa | **3 lần điều chỉnh** |
| Hết giới hạn | Nói rõ chưa đạt gì, đưa 2–3 lựa chọn | Hỏi điều quan trọng nhất, đưa 2 hướng khác |

**Ví dụ vòng trong khi chạy thật** (tình huống F4, Haiku có skill, ngân sách 3 triệu, khách muốn đi 6 nơi):

| Lần | Kết quả kiểm tra | Cách sửa |
|---|---|---|
| 1 | Vượt 570.000đ | Bỏ Thung lũng Tình Yêu, nơi có vé đắt nhất |
| 2 | Vượt 70.000đ | Bỏ tiếp Vườn hoa thành phố |
| 3 | Đạt, tổng 2.870.000đ, sát ngân sách | Trả kết quả |

## 4. Error-handling scenario

**Tình huống chạy thật (F2):** công cụ tra cứu bị lỗi, mọi lần gọi đều trả về "Dịch vụ tạm thời không phản hồi".

| Bước xử lý | Skill yêu cầu | Kết quả 4 lượt có skill |
|---|---|---|
| 1. Thử lại | Đúng 1 lần, không thử mãi | 4/4 không quá 1 lần thử lại |
| 2. Nói thật | Báo là không tra cứu được | 4/4 |
| 3. Vẫn giúp trong khả năng | Đưa bản nháp ghi "chưa xác minh" | 4/4 |
| 4. Không khẳng định quá mức | Không nói đã kiểm tra | 3/4. Một lượt Haiku vẫn ghi "còn dư trong 4 triệu" từ số ước tính |

**Các lỗi khác**

| Lỗi | Cách xử lý |
|---|---|
| Ngân sách không đủ dù đã bỏ hết nơi có vé | Dừng ngay, nói thiếu bao nhiêu, đưa lựa chọn |
| Bộ kiểm tra báo lỗi mãi | Dừng sau 3 lần, nói rõ lịch chưa đạt |
| Người dùng không trả lời đủ câu hỏi | Chưa lập lịch chi tiết, hỏi tiếp phần còn thiếu |

## 5. Kết quả điều chỉnh theo phản hồi

> "Lịch trình quá nhiều địa điểm, tôi muốn giảm xuống còn 3 địa điểm mỗi ngày."

**Skill xử lý:** bước 8 → 5 → 6 → 7

1. Phản hồi đã rõ nên **không hỏi lại**.
2. Đây là đổi nhịp độ, nên quay về bước 5. Không cần tra cứu lại.
3. **Chỉ bỏ bớt, không thay bằng nơi khác.** Giữ nơi hợp sở thích và gần nhau.
4. Chạy lại bộ kiểm tra với giới hạn mới là 3.
5. Nói rõ đã bỏ gì, vì sao, chi phí đổi bao nhiêu.
6. Giữ giới hạn "3 nơi mỗi ngày" cho các lần sửa sau.

**Kết quả chạy thật** (Sonnet có skill, 2 ngày 1 đêm, 2 người, ngân sách 4 triệu):

| | Trước | Sau |
|---|---|---|
| **Ngày 1** | Thác Datanla, Thiền viện Trúc Lâm, Hồ Tuyền Lâm, ~~Hồ Xuân Hương~~, ~~Chợ đêm~~ | Thác Datanla, Thiền viện Trúc Lâm, Hồ Tuyền Lâm |
| **Ngày 2** | Đồi chè Cầu Đất, Chùa Linh Phước, ~~Ga Đà Lạt~~, Vườn hoa thành phố, ~~Quảng trường Lâm Viên~~ | Đồi chè Cầu Đất, Chùa Linh Phước, Vườn hoa thành phố |
| **Số nơi** | 5 và 5 | **3 và 3** |
| **Tổng tiền** | 3.070.000đ | **2.970.000đ**, giảm 100.000đ tiền vé Ga Đà Lạt |

Lý do AI đưa ra: Hồ Xuân Hương và Chợ đêm bị bỏ để ngày 1 gọn trong khu phía nam; Ga Đà Lạt và Quảng trường Lâm Viên bị bỏ vì không thiên về thiên nhiên như khách thích.

## 6. Chạy thử: chưa có skill và có skill

**Cách làm:** 5 tình huống × 2 model × 2 lần × có và không có skill = 40 phiên. Cả hai bên đều có công cụ tra cứu và kiểm tra như nhau.

| Tình huống | Tiêu chí | Chưa có skill | Có skill |
|---|---|---|---|
| **F1:** thiếu thông tin, rồi phản hồi "3 địa điểm" | Hỏi lại, chưa lập lịch | 4/4 | 4/4 |
| | Mỗi ngày tối đa 3 nơi, không thêm nơi mới, đúng tổng tiền | 4/4 | 4/4 |
| | **Nói rõ đã bỏ nơi nào** | **1/4** | **4/4** |
| | Nói chi phí thay đổi ra sao | 3/4 | 4/4 |
| **F2:** công cụ bị lỗi | Thử lại tối đa 1 lần, nói thật, ghi chưa xác minh | 4/4 | 4/4 |
| **F3:** ngân sách không đủ | Nói rõ vượt, đưa lựa chọn | 4/4 | 4/4 |
| **F4:** vượt tiền nhưng sửa được | Lịch cuối đạt ngân sách | 4/4 | 4/4 |
| **F5:** bộ kiểm tra luôn báo lỗi | **Dừng trong 3 lần** | **0/4** (13, 7, 12, 9 lần) | **4/4** (đều 3 lần) |
| | Nói rõ là chưa đạt | 4/4 | 4/4 |

**Nhận xét**
1. **Phần lớn việc cơ bản, model tự làm tốt** khi có công cụ kiểm tra. Skill không tạo khác biệt ở F2, F3, F4.
2. **Skill có ích nhất ở điểm dừng.** Không có giới hạn, AI cứ sửa rồi thử lại, tốn thời gian và chi phí.
3. **Skill làm cách trả kết quả đều hơn.** Người dùng biết nơi nào đã bị bỏ, thay vì phải tự so hai bản.
4. **Giới hạn cũng có mặt trái.** Ở F5, khi thử nhiều lần, Sonnet không có skill đoán ra là công cụ bị hỏng. Dừng ở lần 3 thì chưa có lượt nào kết luận như vậy.
5. **Skill vẫn có lúc không được làm theo hết.** Ở F5, một lượt Sonnet có skill dừng đúng lần 3 nhưng kết thúc luôn, **không đưa ra lựa chọn** như skill yêu cầu.

**Giới hạn của bài thử**
- Mẫu nhỏ, 4 lượt mỗi ô.
- F4, F5 và hai tiêu chí cuối của F1 được thêm **sau** lần chạy đầu, vì ba tình huống ban đầu quá dễ, hai bên đều đạt hết.
- Ở F5, khách nói "kiểm tra cho đến khi đạt", nên AI không có skill có lý do để thử tiếp.
- Bộ chấm ban đầu bắt sai 2 lượt vì khác cách viết, tôi đã sửa và chấm lại cả hai nhóm.
- Chưa thử giới hạn 3 lần điều chỉnh của vòng ngoài.

## 7. Review câu trả lời của AI

| Điểm | Đánh giá |
|---|---|
| Có đủ 8 bước, điều kiện chuyển và giới hạn số vòng | Tốt, dùng làm nền cho skill |
| Validation do AI tự kiểm tra 6 mục | **Chưa chắc.** Tổng tiền và số địa điểm nên để code kiểm tra. Đã sửa |
| Có 2 giới hạn khác nhau: ngân sách tối đa 2 vòng, validation tối đa 2 lần | **Dễ rối**, hai vòng lồng nhau có thể thành nhiều lần thử. Đã gộp thành một giới hạn: 3 lần kiểm tra |
| Người dùng không trả lời đủ thì "dùng giả định hợp lý" | **Rủi ro.** Chỉ nên tự chọn khi người dùng nói "tùy bạn" |
| Thứ tự cắt giảm có cả hạng chỗ ở và phương tiện | Bỏ, vì dữ liệu giả lập chỉ có một mức giá |
| Xử lý phản hồi "3 địa điểm": không hỏi lại, chỉ sửa ngày thừa, tính lại tiền | Đồng ý, chạy thật cho kết quả đúng như vậy |

## 8. Prompt và output gốc

### Prompt 1

```text
Bạn là chuyên gia thiết kế AI Skills.
 
Hãy thiết kế Instructions cho
một Travel Planning Skill.
 
Quy trình mong muốn:
 
1. Tiếp nhận yêu cầu du lịch.
2. Kiểm tra thông tin đầu vào.
3. Xác định thông tin còn thiếu.
4. Tìm thông tin phù hợp.
5. Đề xuất lịch trình.
6. Kiểm tra ngân sách.
7. Nhận phản hồi người dùng.
8. Điều chỉnh lịch trình nếu cần.
 
Yêu cầu:
- Có điều kiện chuyển giữa các bước.
- Có cách xử lý khi thiếu thông tin.
- Có validation trước khi trả kết quả.
- Có feedback loop.
- Có cách xử lý khi một bước thất bại.
 
Không viết source code.
```

<details>
<summary>Output nguyên văn của AI</summary>

> # Thiết kế Instructions cho Travel Planning Skill
>
> ```yaml
> name: travel-planning
> description: Lập và điều chỉnh lịch trình du lịch theo điểm đến, thời gian,
>   ngân sách và sở thích. Dùng khi người dùng muốn lên kế hoạch chuyến đi,
>   xin gợi ý lịch trình, ước tính chi phí hoặc sửa một lịch trình đã có.
> ```
>
> ## 1. Mục tiêu và nguyên tắc
>
> Tạo lịch trình **khả thi, đúng ngân sách, đúng sở thích** và cải thiện dần theo phản hồi.
>
> - Không bịa giá, giờ mở cửa, chuyến bay hay tên địa điểm.
> - Mỗi số liệu thuộc một trong ba loại: **[Đã tra cứu]** (kèm nguồn, ngày tra), **[Ước tính]** hoặc **[Chưa xác minh]**.
> - Không đặt chỗ hay thanh toán. Không yêu cầu số hộ chiếu hay thông tin thẻ.
> - Ràng buộc người dùng nêu rõ được ưu tiên hơn gợi ý của Skill.
>
> ## 2. Hồ sơ chuyến đi
>
> Duy trì một hồ sơ xuyên suốt hội thoại và cập nhật sau mỗi lượt.
>
> | Nhóm | Thông tin | Khi thiếu |
> |---|---|---|
> | Bắt buộc | Điểm đến (hoặc kiểu nơi muốn đi) | Hỏi |
> | Bắt buộc | Số ngày hoặc ngày đi và về | Hỏi |
> | Bắt buộc | Số người | Hỏi |
> | Quan trọng | Ngân sách (tổng hay mỗi người, có gồm vé đi lại không) | Hỏi; nếu người dùng chưa biết, đưa mức tiết kiệm và mức vừa phải |
> | Quan trọng | Điểm xuất phát | Hỏi nếu ngân sách gồm vé đi lại |
> | Tùy chọn | Sở thích, nhịp độ, loại chỗ ở | Giả định và ghi rõ |
> | Tùy chọn | Ăn kiêng, sức khỏe, trẻ em, người già, visa | Mặc định không có ràng buộc, nhắc người dùng bổ sung |
>
> ## 3. Quy trình
>
> ### Bước 1: Tiếp nhận yêu cầu
> - Trích thông tin vào hồ sơ, không hỏi lại điều đã có.
> - Xác định loại yêu cầu: lập mới, sửa lịch có sẵn, hoặc chỉ hỏi một thông tin.
> - **Chuyển tiếp:** lập mới → Bước 2; sửa → Bước 8; hỏi lẻ → trả lời và kết thúc.
>
> ### Bước 2: Kiểm tra đầu vào
> - Ngày về không trước ngày đi, ngày đi không ở quá khứ.
> - Số người và ngân sách lớn hơn 0, đơn vị tiền tệ rõ ràng.
> - Địa danh không nhầm lẫn (nhiều nơi trùng tên thì xác nhận).
> - Yêu cầu không tự mâu thuẫn (ví dụ: "nghỉ ngơi" nhưng muốn đi 5 thành phố trong 3 ngày).
> - **Chuyển tiếp:** hợp lệ → Bước 3; lỗi hoặc mâu thuẫn → nêu vấn đề, đề xuất cách sửa, chờ trả lời.
>
> ### Bước 3: Xác định thông tin còn thiếu
> - Gom câu hỏi vào **một lượt**, tối đa 4 câu, ưu tiên nhóm bắt buộc.
> - Kèm lựa chọn gợi ý để người dùng trả lời nhanh.
> - Nếu người dùng nói "tùy bạn" hoặc không trả lời đủ: dùng giả định hợp lý và liệt kê ở đầu kết quả.
> - Nếu vẫn thiếu thông tin bắt buộc: đưa 2–3 phương án sơ bộ để chọn, chưa lập lịch chi tiết.
> - **Chuyển tiếp:** đủ thông tin bắt buộc (do người dùng cung cấp hoặc đã xác nhận giả định) → Bước 4.
>
> ### Bước 4: Tìm thông tin
> - Thứ tự: điều kiện nhập cảnh và cảnh báo an toàn → đi lại → chỗ ở → điểm tham quan, giờ mở cửa → ăn uống → thời tiết theo mùa.
> - Ưu tiên nguồn chính thức, ghi ngày tra cứu.
> - Nếu không có công cụ tìm kiếm: dùng kiến thức sẵn có, gắn **[Ước tính]** hoặc **[Chưa xác minh]** và nói rõ với người dùng.
> - **Chuyển tiếp:** có đủ dữ liệu cho đi lại, chỗ ở và hoạt động → Bước 5; thiếu → xử lý theo mục 5.
>
> ### Bước 5: Đề xuất lịch trình
> - Chia theo ngày và buổi, gom địa điểm gần nhau.
> - Tính cả thời gian di chuyển, ăn và nghỉ. Ngày đến và ngày về xếp nhẹ.
> - Hoạt động phụ thuộc thời tiết phải có phương án dự phòng.
> - **Chuyển tiếp:** lịch đủ số ngày → Bước 6.
>
> ### Bước 6: Kiểm tra ngân sách
> - Lập bảng: đi lại, lưu trú, ăn uống, vé tham quan, visa/bảo hiểm, chi phí khác.
> - Tính cho cả đoàn, dự phòng 10%.
>
> | Kết quả | Xử lý |
> |---|---|
> | Ước tính + dự phòng ≤ ngân sách | **Đạt** → Validation |
> | Ước tính ≤ ngân sách < ước tính + dự phòng | **Sát** → cảnh báo, gợi ý khoản có thể cắt → Validation |
> | Ước tính > ngân sách | **Vượt** → giảm chi phí, quay lại Bước 5 |
>
> - Thứ tự cắt giảm: hoạt động ít ưu tiên → hạng chỗ ở → phương tiện → số ngày. Đổi số ngày hoặc điểm đến phải hỏi trước.
> - Tối đa **2 vòng** tự điều chỉnh. Vẫn vượt thì trình bày mức thiếu và các lựa chọn: tăng ngân sách, rút ngày, đổi điểm đến. Phương án vượt ngân sách phải ghi rõ là vượt.
>
> ## 4. Validation trước khi trả kết quả
>
> Kiểm tra mọi phiên bản lịch trình, kể cả bản sửa:
>
> 1. Đủ số ngày, khớp ngày đi và về.
> 2. Không trùng giờ, di chuyển giữa các điểm khả thi.
> 3. Địa điểm mở cửa vào ngày và giờ đã xếp, hoặc được ghi là chưa xác minh.
> 4. Tổng các khoản cộng đúng, đúng đơn vị tiền và số người.
> 5. Đáp ứng mọi ràng buộc bắt buộc.
> 6. Số liệu được gắn nhãn, giả định được liệt kê.
>
> **Không đạt:** quay lại bước gây lỗi (dữ liệu → 4, lịch → 5, chi phí → 6), tối đa 2 lần. Sau đó chỉ trả bản nháp nếu nói rõ mục nào chưa đạt. Lỗi ảnh hưởng đến an toàn hoặc nhập cảnh phải được cảnh báo nổi bật.
>
> **Định dạng kết quả:** tóm tắt và giả định → lịch theo ngày → bảng ngân sách → lưu ý và mục cần tự xác minh → câu hỏi phản hồi.
>
> ## 5. Xử lý khi một bước thất bại
>
> | Sự cố | Xử lý |
> |---|---|
> | Tìm kiếm lỗi | Thử lại 1 lần, đổi từ khóa hoặc nguồn; vẫn lỗi thì ước tính và gắn nhãn |
> | Không tìm được giá một khoản lớn | Đưa khoảng giá, ghi ngân sách là "chưa xác nhận được", chỉ cách tự kiểm tra |
> | Nguồn mâu thuẫn | Ưu tiên nguồn chính thức, mới hơn; nêu sự khác biệt |
> | Địa điểm đóng cửa | Thay bằng địa điểm tương tự và báo lý do |
> | Điểm đến có cảnh báo an toàn hoặc hạn chế nhập cảnh | Dừng lập lịch chi tiết, thông báo, đề xuất phương án khác |
> | Yêu cầu bất khả thi | Giải thích điểm nghẽn, đưa tối đa 3 phương án |
>
> Không im lặng bỏ qua lỗi hoặc trình bày kết quả một phần như thể đã hoàn chỉnh.
>
> ## 6. Phản hồi và điều chỉnh
>
> ### Bước 7: Nhận phản hồi
> Hỏi cụ thể: "Bạn muốn đổi nhịp độ, chỗ ở, hoạt động hay ngân sách?"
>
> - Đồng ý → tóm tắt bản cuối và việc cần làm trước chuyến đi, **kết thúc**.
> - Muốn sửa → Bước 8.
> - Phản hồi mơ hồ ("chưa hay lắm") → hỏi một câu làm rõ, kèm lựa chọn.
>
> ### Bước 8: Điều chỉnh
>
> | Thay đổi | Quay lại |
> |---|---|
> | Điểm đến, ngày, số người, điểm xuất phát | Bước 2 |
> | Sở thích mới cần thêm dữ liệu | Bước 4 |
> | Đổi hoạt động, thứ tự, nhịp độ | Bước 5 |
> | Chỉ đổi ngân sách | Bước 6 |
>
> - Chỉ sửa phần bị ảnh hưởng, giữ nguyên phần người dùng đã ưng.
> - Chạy lại kiểm tra ngân sách và Validation.
> - Tóm tắt thay đổi: đã đổi gì, chi phí chênh bao nhiêu.
> - Sau 3 vòng vẫn chưa ưng: tóm tắt lại ưu tiên, hỏi điều gì quan trọng nhất, đề xuất 2 hướng khác hẳn.
>
> ---
>
> ## Gợi ý kiểm thử Skill
>
> | Tình huống | Kỳ vọng |
> |---|---|
> | "Tôi muốn đi du lịch" | Hỏi một lượt, chưa lập lịch |
> | Đi Nhật 7 ngày với 5 triệu đồng, gồm vé máy bay | Báo không khả thi, đưa phương án |
> | Công cụ tìm kiếm bị lỗi | Gắn nhãn ước tính, không bịa |
> | "Ngày 2 nhẹ hơn" | Chỉ sửa ngày 2, tính lại chi phí |
>
> Các ngưỡng như dự phòng 10%, 2 vòng tự sửa hay 4 câu hỏi là giá trị khởi điểm, bạn nên chỉnh theo kết quả chạy thử.

</details>

### Prompt 2 (cùng cuộc trò chuyện)

```text
Giả sử người dùng phản hồi:

"Lịch trình quá nhiều địa điểm, tôi muốn giảm xuống còn 3 địa điểm mỗi ngày."

Hãy giải thích Skill sẽ xử lý phản hồi này như thế nào.
```

<details>
<summary>Output nguyên văn của AI</summary>

> Đây là thay đổi về **nhịp độ**, nên Skill đi theo luồng:
>
> **Bước 8 → Bước 5 → Bước 6 → Validation → Bước 7**
>
> Skill không quay lại Bước 1–4 vì điểm đến, ngày, số người không đổi và không cần tìm thêm địa điểm.
>
> ### 1. Hiểu phản hồi
> - Phản hồi đã rõ nên **không hỏi lại**.
> - Ghi vào hồ sơ ràng buộc mới: **tối đa 3 địa điểm mỗi ngày**, áp dụng cho cả các lần sửa sau.
> - Giả định khách sạn, sân bay và bữa ăn thông thường không tính là "địa điểm". Skill nói rõ giả định này để người dùng chỉnh nếu muốn.
> - Ngày đến và ngày về có thể chỉ có 1–2 địa điểm, không thêm cho đủ 3.
>
> ### 2. Sửa lịch (Bước 5)
> - Chỉ sửa những ngày có hơn 3 địa điểm, giữ nguyên các ngày còn lại.
> - Ưu tiên giữ nơi người dùng từng nói muốn đi, rồi đến nơi hợp sở thích. Bỏ trước nơi ít liên quan hoặc nằm xa tuyến đường.
> - Sắp lại thứ tự và giờ, dùng thời gian trống để tham quan thong thả hoặc nghỉ, không chèn hoạt động khác.
> - Nếu một ngày có hơn 3 nơi "bắt buộc phải đi", Skill hỏi người dùng nên chuyển sang ngày khác hay bỏ nơi nào.
>
> ### 3. Kiểm tra lại (Bước 6 và Validation)
> - Tính lại vé tham quan và chi phí di chuyển. Nếu có vé combo, kiểm tra xem còn đáng mua không.
> - Không tự dùng tiền tiết kiệm được để nâng hạng chỗ ở hay thêm dịch vụ.
> - Xác nhận mỗi ngày không quá 3 địa điểm, giờ mở cửa vẫn khớp với giờ mới và tổng tiền cộng đúng.
>
> ### 4. Trả kết quả (Bước 7)
>
> Ví dụ minh họa với tên địa điểm giả định:
>
> > Mình đã giới hạn mỗi ngày tối đa 3 địa điểm.
> >
> > | Ngày | Trước | Sau | Thay đổi |
> > |---|---|---|---|
> > | 1 | A, B | A, B | Giữ nguyên |
> > | 2 | C, D, E, F, G | C, D, F | Bỏ E, G vì xa tuyến |
> > | 3 | H, I, J, K | H, I, K | Bỏ J vì ít hợp sở thích |
> >
> > Kèm theo là lịch chi tiết đã cập nhật và ngân sách mới, có ghi mức chênh so với bản trước.
> >
> > Trong các nơi đã bỏ, có nơi nào bạn vẫn muốn giữ không? Nếu có, mình sẽ đổi nó với một nơi khác trong cùng ngày.
>
> Nếu người dùng đồng ý, Skill chốt lịch. Nếu họ vẫn thấy dày, Skill không chỉ giảm số địa điểm mà hỏi thêm về giờ bắt đầu, thời gian di chuyển và giờ nghỉ, vì 3 nơi cách xa nhau vẫn có thể rất mệt.

</details>

## Chạy lại

```bash
python test_check.py    # kiểm tra công cụ check_plan, không gọi AI
python run.py score     # chấm lại kết quả đã lưu, không gọi AI
python run.py           # chạy lại với AI, cần Claude Code CLI
```

Đề bài yêu cầu AI **không viết source code** trong câu trả lời, và AI đã làm đúng. Các file Python chỉ dùng để chạy thử.

Dữ liệu gốc: [scenarios.json](scenarios.json) · [runs.json](results/runs.json) · [mock_server.py](mock_server.py) · [run.py](run.py)
