# AI Study – HungHP6 – S01: Agent Skill anatomy

- **Đề bài:** thiết kế một Travel Planning Skill ở mức mô tả, không tạo skill thật, không viết source code
- **Model:** Claude Sonnet 5.6, chạy qua Claude Code CLI trong một phiên mới
- **Ngày thực hiện:** 29/12/2026
- **Cách kiểm chứng:** đối chiếu câu trả lời của AI với [đặc tả Agent Skills](https://agentskills.io/specification) và [hướng dẫn viết skill của Anthropic](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- **Hỗ trợ AI:** Claude hỗ trợ chạy prompt, đối chiếu và soạn bài

**Skill là gì?** Là một thư mục chứa hướng dẫn để AI agent làm tốt một loại việc. File chính luôn tên là `SKILL.md`.

## 1. Bảng 7 thành phần

| Thành phần | Vai trò | Ví dụ cho Travel Planning Skill | Bắt buộc? |
|---|---|---|---|
| **Name** | Định danh của skill | `travel-planning` | **Bắt buộc** |
| **Description** | Cho agent biết skill làm gì và dùng khi nào, để chọn đúng skill | "Lập lịch trình du lịch theo ngày… Dùng khi người dùng muốn lên kế hoạch cho một chuyến đi…" ([bản đầy đủ](#description)) | **Bắt buộc** |
| **Trigger** | Điều kiện để skill được kích hoạt | Có: "Đi Đà Lạt 2 ngày hết bao nhiêu?" Không: "Đường nào đi làm ít kẹt xe?" | Không phải trường riêng, **phải viết trong Description** |
| **Instructions** | Các bước và quy tắc agent làm theo sau khi kích hoạt | "Nếu thiếu ngày đi, số người hoặc ngân sách thì hỏi lại trước khi lập lịch" | Cần có: là phần thân của `SKILL.md` |
| **Tools** | Khả năng do môi trường cung cấp, để lấy dữ liệu hoặc hành động | Tìm kiếm web để tra giờ mở cửa; bản đồ để tính khoảng cách | Tùy chọn |
| **Scripts** | Chương trình đi kèm skill, làm việc cần chính xác và lặp lại giống nhau | Script cộng chi phí và so với ngân sách | Tùy chọn |
| **Resources** | Tài liệu và mẫu đi kèm, chỉ đọc khi cần | Bảng so sánh phương tiện; mẫu trình bày lịch trình | Tùy chọn |

## 2. Thiết kế chi tiết

### Cấu trúc thư mục

```text
travel-planning/                  ← tên thư mục trùng với Name
├── SKILL.md                      ← Name, Description (gồm Trigger), Instructions
├── scripts/                      ← tính ngân sách, kiểm tra lịch trùng giờ
├── references/                   ← hướng dẫn phương tiện, điểm đến theo mùa
└── assets/                       ← mẫu trình bày lịch trình
```

### Name

`travel-planning`

| Quy tắc trong đặc tả | Đạt? |
|---|---|
| 1–64 ký tự | Có, 15 ký tự |
| Chỉ có chữ thường, số, dấu gạch nối | Có |
| Không bắt đầu hoặc kết thúc bằng `-`, không có `--` | Có |
| Trùng tên thư mục chứa nó | Có, `travel-planning/` |

Tên sai: `Travel Planning` (chữ hoa, dấu cách), `travel--planning` (hai gạch liền nhau).

### Description

> Lập lịch trình du lịch theo ngày, đề xuất địa điểm tham quan, ước tính ngân sách và gợi ý phương tiện di chuyển. Dùng khi người dùng muốn lên kế hoạch cho một chuyến đi, hoặc hỏi nên đi đâu, chơi gì, tốn bao nhiêu, đi bằng gì, kể cả khi không nói từ "du lịch". Không dùng cho việc đặt vé, thanh toán hay đường đi làm hằng ngày.

- **Làm gì:** câu đầu.
- **Dùng khi nào:** câu thứ hai, có sẵn những cách hỏi thường gặp.
- **Không dùng khi nào:** câu cuối.
- Dài 327 ký tự, trong giới hạn 1024.

Mô tả chưa tốt: "Hỗ trợ du lịch." Câu này không nói skill làm gì cụ thể và dùng khi nào.

### Trigger Conditions

| Câu của người dùng | Kích hoạt? | Lý do |
|---|---|---|
| "Lên lịch 2 ngày ở Đà Lạt giúp mình" | Có | Lập lịch trình |
| "Tháng 3 nên đi đâu ngắm hoa?" | Có | Đề xuất địa điểm |
| "Đi Phú Quốc 4 ngày hết bao nhiêu?" | Có | Ước tính ngân sách, dù không nói "du lịch" |
| "Từ Hà Nội đi Sa Pa bằng gì tiện?" | Có | Gợi ý phương tiện |
| "Đường nào đi làm ít kẹt xe?" | Không | Đi lại hằng ngày |
| "Đặt giúp mình vé máy bay này" | Không | Ngoài phạm vi của skill |

### Instructions

1. Kiểm tra thông tin: điểm đến, nơi xuất phát, ngày đi, số người, ngân sách.
2. Thiếu hoặc mâu thuẫn thì hỏi lại, không tự đoán.
3. Người dùng chỉ hỏi một phần, ví dụ phương tiện, thì chỉ trả lời phần đó.
4. Chọn địa điểm theo sở thích và mùa, gom các điểm gần nhau vào cùng buổi.
5. Ước tính chi phí theo từng khoản, ghi rõ đâu là số ước tính.
6. Kiểm tra lại tổng tiền và lịch trước khi trả lời.

Quy tắc chung: không bịa giá hay giờ mở cửa, không tự đặt vé hoặc thanh toán.

### Tools, Scripts, Resources

| Thành phần | Có gì | Dùng ở bước nào |
|---|---|---|
| Tools | Tìm kiếm web, bản đồ, thời tiết | Bước 4, 5. Không có thì nói rõ là chưa kiểm tra |
| Scripts | Tính tổng chi phí; tìm hoạt động trùng giờ | Bước 6 |
| Resources | `references/`: phương tiện, điểm đến theo mùa. `assets/`: mẫu lịch trình | Bước 4, và khi trình bày kết quả |

## 3. Phân biệt Instructions, Tools và Scripts

| | Instructions | Tools | Scripts |
|---|---|---|---|
| Là gì | Lời hướng dẫn | Khả năng có sẵn bên ngoài | Chương trình viết sẵn |
| Trả lời câu hỏi | **Làm thế nào?** | **Dùng cái gì để làm?** | **Việc nào cần máy tính chính xác?** |
| Ai cung cấp | Người viết skill | Môi trường chạy agent | Người viết skill |
| Nằm ở đâu | Thân `SKILL.md` | Ngoài skill, skill chỉ nhắc tới | Thư mục `scripts/` |
| Kết quả | Có thể khác nhau mỗi lần, vì AI tự hiểu | Tùy tool và dữ liệu lúc gọi | Cùng đầu vào thì cùng đầu ra, nếu không phụ thuộc dữ liệu ngoài |
| Ví dụ | "Tổng chi phí không vượt ngân sách" | Tìm kiếm web tra giá vé | Script cộng các khoản và báo vượt bao nhiêu |

**Ví dụ gộp:** với yêu cầu "2 người đi Đà Lạt 2 ngày, 3 triệu", *Instructions* bảo agent phải ước tính chi phí, *Tools* giúp tra giá, *Scripts* cộng tổng và so với 3 triệu.

**So sánh với nấu ăn:** Instructions là công thức, Tools là bếp và dao có sẵn trong nhà, Scripts là máy đong tự động đi kèm công thức, Resources là sổ tay tra cứu.

**Các cặp dễ nhầm khác:**

| Cặp | Khác nhau |
|---|---|
| Description và Instructions | Description luôn được nạp để *chọn* skill. Instructions chỉ được đọc *sau khi* đã chọn |
| Description và Trigger | Trigger là ý "dùng khi nào", được viết *bên trong* Description |
| Scripts và Resources | Script để *chạy*, Resource để *đọc* hoặc dùng làm mẫu |
| Tools và Scripts | Tool có sẵn trong môi trường, script đi kèm skill. Agent cần một tool chạy lệnh để chạy script |

## 4. Tại sao cần Description và Trigger Conditions?

Agent nạp skill theo 3 tầng:

| Tầng | Nạp khi nào | Nội dung |
|---|---|---|
| 1 | Lúc khởi động, cho **mọi** skill | Name và Description |
| 2 | Khi skill được chọn | Toàn bộ `SKILL.md` |
| 3 | Khi cần tới | Scripts, Resources |

1. **Description là thứ gần như duy nhất agent thấy khi chọn skill.** Hướng dẫn bên trong hay đến đâu mà mô tả mơ hồ thì skill cũng khó được dùng.
2. **Trigger rõ giúp tránh hai lỗi:** *bỏ sót* (cần mà không kích hoạt) và *kích hoạt nhầm* (không liên quan mà vẫn chạy).
3. **Trigger phải nằm trong Description.** Viết ở phần thân thì quá muộn, vì phần thân chỉ được đọc sau khi skill đã được chọn.
4. **Tiết kiệm context.** Có nhiều skill thì agent chỉ cần nạp vài dòng mô tả, không phải đọc hết.

## 5. Prompt, output và chỗ đã sửa

### Prompt

```text
Bạn là chuyên gia thiết kế AI Agent Skills.

Hãy giúp tôi thiết kế cấu trúc của một
"Travel Planning Skill".

Skill này hỗ trợ:
- Lập lịch trình du lịch.
- Đề xuất địa điểm tham quan.
- Ước tính ngân sách.
- Gợi ý phương tiện di chuyển.

Hãy giải thích:

1. Skill Name
2. Description
3. Trigger Conditions
4. Instructions
5. Tools
6. Scripts
7. Resources

Với mỗi thành phần:
- Giải thích vai trò.
- Đưa ra ví dụ cụ thể.
- Cho biết thành phần nào bắt buộc
  và thành phần nào tùy chọn.

Không viết source code.
```

<details>
<summary>Output nguyên văn của AI</summary>

> # Thiết kế "Travel Planning Skill"
>
> ## Tổng quan
>
> | # | Thành phần | Mức độ | Nằm ở đâu |
> |---|---|---|---|
> | 1 | Skill Name | **Bắt buộc** | Frontmatter của `SKILL.md` |
> | 2 | Description | **Bắt buộc** | Frontmatter của `SKILL.md` |
> | 3 | Trigger Conditions | Cần có về thiết kế, nhưng **không phải trường riêng** | Viết trong Description |
> | 4 | Instructions | **Bắt buộc** (thực tế) | Phần thân `SKILL.md` |
> | 5 | Tools | Tùy chọn | `allowed-tools`, hoặc nêu trong Instructions |
> | 6 | Scripts | Tùy chọn | Thư mục `scripts/` |
> | 7 | Resources | Tùy chọn | `references/`, `assets/` |
>
> Cách phân loại này theo chuẩn Agent Skills. Nền tảng khác có thể quy định khác.
>
> ```
> travel-planning/
> ├── SKILL.md
> ├── scripts/
> │   ├── estimate_budget
> │   └── check_itinerary
> ├── references/
> │   ├── budget-guide.md
> │   ├── transport-guide.md
> │   └── vietnam-destinations.md
> └── assets/
>     └── itinerary-template.md
> ```
>
> ---
>
> ## 1. Skill Name (bắt buộc)
>
> **Vai trò:** định danh của skill, dùng để quản lý và gọi skill.
>
> **Ví dụ:** `travel-planning`
>
> - Chỉ dùng chữ thường, số và dấu gạch nối, tối đa 64 ký tự.
> - Nên trùng với tên thư mục.
> - Tránh tên mơ hồ như `helper` hay `travel-stuff`.
>
> ## 2. Description (bắt buộc)
>
> **Vai trò:** cho agent biết skill **làm gì** và **khi nào dùng**. Đây là phần quan trọng nhất để kích hoạt đúng, vì ban đầu agent chỉ thấy tên và mô tả, chưa đọc nội dung bên trong.
>
> **Ví dụ:**
>
> > Lập lịch trình du lịch theo ngày, đề xuất điểm tham quan, ước tính ngân sách và gợi ý phương tiện di chuyển. Dùng khi người dùng muốn lên kế hoạch cho một chuyến đi, hỏi đi đâu, chơi gì, tốn bao nhiêu tiền hoặc đi bằng gì, kể cả khi không nói từ "du lịch".
>
> **Chưa tốt:** "Hỗ trợ du lịch." Câu này quá chung, không nói khi nào dùng.
>
> ## 3. Trigger Conditions (nên thiết kế rõ)
>
> **Vai trò:** xác định ranh giới kích hoạt. Khi triển khai, hãy đưa các điều kiện chính vào Description, vì phần thân skill chỉ được đọc **sau khi** đã kích hoạt.
>
> | Tình huống | Ví dụ câu hỏi | Kích hoạt? |
> |---|---|---|
> | Lập lịch trình | "Lên lịch 3 ngày 2 đêm ở Đà Nẵng" | Có |
> | Gợi ý địa điểm | "Tháng 3 nên đi đâu ngắm hoa?" | Có |
> | Ngân sách | "Đi Thái Lan 5 ngày hết bao nhiêu?" | Có |
> | Di chuyển | "Từ Hà Nội đi Sa Pa bằng gì tiện?" | Có |
> | Kiến thức địa lý | "Thủ đô của Úc là gì?" | Không |
> | Di chuyển hằng ngày | "Đường đi làm nào ít kẹt xe?" | Không |
>
> Các câu "Không" cũng quan trọng, dùng để kiểm thử xem skill có kích hoạt nhầm không.
>
> ## 4. Instructions (bắt buộc)
>
> **Vai trò:** quy trình và quy tắc mà agent làm theo sau khi skill được kích hoạt.
>
> **Ví dụ:**
>
> 1. **Thu thập thông tin:** điểm đến, điểm xuất phát, ngày đi, số người, ngân sách, sở thích. Chỉ hỏi những gì còn thiếu và ảnh hưởng lớn đến kết quả; phần còn lại thì nêu giả định.
> 2. **Xác định phạm vi:** nếu người dùng chỉ hỏi phương tiện thì trả lời phương tiện, không dựng cả lịch trình.
> 3. **Đề xuất địa điểm:** phù hợp sở thích, mùa và thời tiết.
> 4. **Xếp lịch:** gom các điểm gần nhau, tối đa khoảng 3–4 hoạt động mỗi ngày, chừa thời gian nghỉ và di chuyển.
> 5. **Gợi ý phương tiện:** so sánh 2–3 phương án theo giá, thời gian và độ tiện.
> 6. **Ước tính ngân sách:** chia theo đi lại, lưu trú, ăn uống, vé tham quan và dự phòng 10–15%.
> 7. **Kiểm tra trước khi trả lời:** tổng tiền, giờ mở cửa, lịch có khả thi không.
>
> **Quy tắc chung:**
> - Không bịa giá vé, giờ mở cửa hay chuyến bay.
> - Ghi rõ giá là ước tính hay đã tra cứu, kèm ngày tra.
> - Không tự đặt vé hoặc thanh toán.
> - Nhắc kiểm tra visa và hộ chiếu khi đi nước ngoài, dựa trên nguồn chính thức.
>
> ## 5. Tools (tùy chọn)
>
> **Vai trò:** khả năng bên ngoài để lấy dữ liệu hoặc hành động. Skill không tự tạo ra tool, chỉ hướng dẫn cách dùng những tool mà môi trường cung cấp.
>
> | Tool | Dùng để | Khi không có |
> |---|---|---|
> | Web search | Tra giá, giờ mở cửa, quy định visa | Nói rõ số liệu có thể đã cũ |
> | Weather API | Xem dự báo để xếp hoạt động | Dựa vào khí hậu theo mùa |
> | Maps API | Tính khoảng cách, thời gian di chuyển | Ước lượng và ghi chú |
> | Flight/Hotel API | Lấy giá và chỗ trống | Đưa khoảng giá tham khảo |
>
> Trường `allowed-tools` dùng để cấp quyền trước cho tool, mức hỗ trợ tùy nền tảng.
>
> ## 6. Scripts (tùy chọn)
>
> **Vai trò:** xử lý những việc cần **chính xác và lặp lại được**, thay vì để mô hình tự tính.
>
> | Script | Đầu vào | Đầu ra |
> |---|---|---|
> | `estimate_budget` | Số người, số đêm, đơn giá, tỷ lệ dự phòng | Bảng chi phí và tổng |
> | `check_itinerary` | Lịch trình, giờ mở cửa, thời gian di chuyển | Danh sách xung đột |
> | `convert_currency` | Số tiền, tỷ giá đã tra | Số tiền quy đổi |
>
> Ở phiên bản đầu có thể **chưa cần script**. Hãy thêm khi thấy agent hay tính sai hoặc phải làm lại cùng một việc.
>
> ## 7. Resources (tùy chọn)
>
> **Vai trò:** tài liệu và mẫu chỉ được đọc khi cần, giúp `SKILL.md` gọn và tiết kiệm ngữ cảnh.
>
> | File | Nội dung | Khi nào đọc |
> |---|---|---|
> | `references/budget-guide.md` | Các mức chi tiết kiệm, trung bình, cao cấp | Khi ước tính chi phí |
> | `references/transport-guide.md` | Ưu nhược điểm của máy bay, tàu, xe khách, xe máy | Khi gợi ý di chuyển |
> | `references/vietnam-destinations.md` | Điểm đến, mùa đẹp, lưu ý | Khi đề xuất địa điểm |
> | `assets/itinerary-template.md` | Mẫu trình bày: Ngày, Buổi, Hoạt động, Di chuyển, Chi phí | Khi xuất kết quả |
>
> Trong `SKILL.md` cần ghi rõ khi nào đọc file nào. Dữ liệu dễ thay đổi như giá và tỷ giá nên tra trực tiếp, không ghi cứng.
>
> ---
>
> ## Lộ trình triển khai
>
> 1. **Bản tối thiểu:** chỉ `SKILL.md` gồm name, description và instructions.
> 2. **Kiểm thử:** dùng các câu ở mục 3, thêm trường hợp thiếu thông tin và ngân sách quá thấp.
> 3. **Mở rộng:** thêm resources, tool và script dựa trên lỗi quan sát được.

</details>

### Đối chiếu với đặc tả

AI trả lời đúng phần lớn, đáng chú ý là tự nêu Trigger không phải một trường riêng. Các chỗ cần sửa hoặc bổ sung:

| AI viết | Vấn đề | Trong bài này |
|---|---|---|
| "Nên trùng với tên thư mục" | **Chưa đúng.** Đặc tả ghi *must match*, tức là bắt buộc | Ghi là bắt buộc |
| Nêu quy tắc ký tự và 64 ký tự | Thiếu: không có `-` ở đầu, cuối và không có `--` | Đã bổ sung |
| Không nêu giới hạn Description | Thiếu giới hạn 1024 ký tự | Đã bổ sung |
| Cây thư mục có 2 script, mục 6 lại có 3 (`convert_currency`) | Không nhất quán | Thống nhất 2 script |
| "Phần còn lại thì nêu giả định" | Dễ dẫn tới tự đoán, như đã thấy ở bài P03 | Đổi thành thiếu hoặc mâu thuẫn thì hỏi lại |

**Giới hạn:** prompt chạy 1 lần. Skill mới ở mức thiết kế theo yêu cầu đề, nên chưa kiểm chứng được agent có kích hoạt đúng các câu ở phần Trigger hay không.

## Lessons learned

1. **Description quyết định skill có được dùng hay không**, nên cần viết kỹ và nêu cả trường hợp không dùng.
2. **Câu trả lời trôi chảy vẫn có thể sai ở chi tiết.** "Nên" và "bắt buộc" chỉ khác một từ nhưng đổi cả quy tắc. Với quy tắc kỹ thuật cần đối chiếu tài liệu gốc.
3. **Bắt đầu nhỏ.** Chỉ cần Name, Description và Instructions là có skill dùng được. Chỉ thêm Scripts và Resources khi thấy cần.
