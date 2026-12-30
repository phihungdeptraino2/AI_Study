# AI Study – HungHP6 – S07: Skill distribution & lifecycle

- **Đề bài:** quy trình quản lý vòng đời cho Travel Planning Skill, và cách xử lý khi v1.1 kích hoạt sai
- **Model:** Claude Sonnet 5.6 trả lời hai prompt; Sonnet 5.6 và Haiku 5.5 chạy thử skill, qua Claude Code CLI
- **Ngày thực hiện:** 30/12/2026
- **Dữ liệu:** skill và sự cố v1.1 đều do tôi dựng để thực hành, không có người dùng thật
- **Hỗ trợ AI:** Claude hỗ trợ viết skill, công cụ kiểm tra, chạy thử, phân tích và soạn bài

**Kết quả chính:** v1.1 kích hoạt đúng 48/48 lượt cần dùng, nhìn qua còn tốt hơn v1.0 (46/48). Nhưng nó cũng **kích hoạt nhầm 27/48 lượt không cần dùng**. Nếu chỉ thử những câu nên kích hoạt thì sẽ phát hành nhầm bản lỗi.

| Phiên bản | Kích hoạt đúng | Kích hoạt nhầm | Kết luận |
|---|---:|---:|---|
| 1.0.0 | 46/48 | 0/48 | Bản ổn định |
| 1.1.0 | 48/48 | **27/48** | Thu hồi |
| 1.1.1-rc1 | 46/48 | 0/48 | Loại: một câu quan trọng bị kém đi |
| 1.1.1 | 48/48 | 0/48 | Đề xuất phát hành qua [PR #1](https://github.com/phihungdeptraino2/AI_Study/pull/1) |

**Mục lục:** [Lifecycle](#1-skill-lifecycle) · [Versioning](#2-versioning-rules) · [Changelog](#3-changelog-v10--v11) · [Rollback plan](#4-rollback-plan-cho-sự-cố-v11) · [Kết quả thử](#5-kết-quả-thử) · [Review AI](#6-review-câu-trả-lời-của-ai) · [Prompt và output](#7-prompt-và-output-gốc)

## 1. Skill lifecycle

```mermaid
flowchart LR
    A["Bước 1: Tạo"] --> B{"Bước 2: Kiểm thử"}
    B -- Không đạt --> A
    B -- Đạt --> C["Bước 3: Gắn phiên bản"]
    C --> D["Bước 4: PR review và chia sẻ"]
    D --> E["Bước 5: Thu thập feedback"]
    E --> F["Bước 6: Cập nhật"]
    F --> B
    E -- Lỗi nặng --> G["Bước 7: Rollback"]
    G --> F
    E -- Không còn cần --> H["Bước 8: Ngừng sử dụng"]
```

**Vai trò**

| Vai trò | Việc | Trong bài này |
|---|---|---|
| Owner | Chịu trách nhiệm chính, quyết định phát hành và rollback | `phihungdeptraino2`, ghi trong [SKILL.md](releases/1.0.0/travel-planning/SKILL.md) |
| Reviewer | Đọc phần thay đổi và kết quả thử. Không phải người viết thay đổi | Trong nhóm: một thành viên khác. Bài cá nhân này: chưa có người thứ hai |
| Người dùng | Báo lỗi kèm phiên bản đang dùng | Giả định |

**Tám bước**

| Bước | Việc cần làm | Chỉ sang bước sau khi |
|---|---|---|
| **1. Tạo** | Ghi rõ skill làm gì, không làm gì, khi nào kích hoạt. Chỉ định owner | Có `SKILL.md`, owner, phiên bản |
| **2. Kiểm thử** | Thử câu nên kích hoạt **và** câu không nên. So từng câu với bản đang dùng | Qua hết điều kiện ở bảng dưới |
| **3. Gắn phiên bản** | Chọn số theo [mục 2](#2-versioning-rules), ghi changelog | Số trong `SKILL.md` khớp changelog |
| **4. Chia sẻ** | Mở PR kèm kết quả thử. Vài người dùng thử trước, rồi mới tới cả nhóm. Không gửi file qua chat | Reviewer duyệt |
| **5. Feedback** | Mỗi góp ý ghi: phiên bản, câu đã hỏi (che thông tin cá nhân), kết quả nhận được, kết quả mong đợi, mức độ | Owner xem mỗi tuần, lỗi nặng xem ngay |
| **6. Cập nhật** | Đưa câu bị lỗi vào bộ thử **trước**, sau đó mới sửa. Mỗi lần sửa một việc | Quay lại bước 2 |
| **7. Rollback** | Quay về bản ổn định gần nhất, xem [mục 4](#4-rollback-plan-cho-sự-cố-v11) | Hỏi thử lại đạt |
| **8. Ngừng sử dụng** | Báo lý do, ngày ngừng và skill thay thế. Trong 30 ngày chỉ sửa lỗi nặng, sau đó gỡ khỏi máy và lưu trữ | Không còn ai dùng |

**Điều kiện phát hành** (công cụ [gate.py](eval/gate.py) kiểm tra tự động):

1. Có owner, số phiên bản khớp, đã ghi changelog.
2. Bản đã phát hành không bị sửa đè (so mã SHA-256).
3. Kích hoạt đúng ít nhất 90%, kích hoạt nhầm tối đa 5%.
4. Không câu nào kém bản đang dùng từ 2/4 lượt trở lên. Chênh 1 lượt được bỏ qua vì AI trả lời có thể khác nhau giữa các lần.

**Ngày ngừng dùng của từng phiên bản**

| Phiên bản | Trạng thái | Ngừng dùng |
|---|---|---|
| 1.0.0 | Ổn định | 30 ngày sau khi 1.1.1 được phát hành |
| 1.1.0 | Đã thu hồi | Ngay ngày 30/12/2026, vì có lỗi |

## 2. Versioning rules

Dạng **MAJOR.MINOR.PATCH**, ví dụ `1.1.0`.

| Tăng | Khi nào | Ví dụ với Travel Planning Skill |
|---|---|---|
| **MAJOR** `1.x → 2.0.0` | Người đang dùng phải đổi cách dùng, hoặc skill thôi nhận việc trước đây nó nhận | Đổi mẫu lịch trình đầu ra; bỏ phần tính ngân sách |
| **MINOR** `1.0 → 1.1.0` | Thêm khả năng hoặc mở rộng trigger, cách dùng cũ vẫn chạy | Nhận thêm câu hỏi về món ăn |
| **PATCH** `1.1.0 → 1.1.1` | Sửa lỗi, đưa hành vi về đúng như đã hứa | Hết kích hoạt nhầm |

- Sửa một chữ trong `description` cũng phải ra phiên bản mới và thử lại toàn bộ, vì AI dựa vào phần này để quyết định có dùng skill hay không.
- Bản nháp có đuôi `-rc1`, `-rc2`. Bản nháp không được cài cho cả nhóm.
- Bản đã phát hành không sửa đè. Có lỗi thì ra số mới.
- Đổi model AI thì thử lại dù skill không đổi.

**Tránh làm hỏng skill đang dùng:** mỗi phiên bản nằm trong thư mục riêng ở [releases/](releases/). Sửa trên nhánh riêng, qua cổng kiểm tra và PR rồi mới đổi bản đang dùng. Bản cũ luôn còn nguyên để quay về.

## 3. Changelog v1.0 → v1.1

Mỗi mục cần có: phiên bản và ngày, loại thay đổi, thay đổi gì và **vì sao**, kết quả thử, ảnh hưởng tới người dùng, lỗi đã biết, bản để quay về. Người sửa và người duyệt được lưu trong PR.

Trích từ [CHANGELOG.md](CHANGELOG.md):

> **[1.1.0] - 2026-12-30 - ĐÃ THU HỒI, không dùng**
>
> **Changed**
> - Mở rộng Trigger Conditions: kích hoạt khi người dùng nhắc tới điểm đến, thời tiết, chỗ ở, món ăn hoặc chi phí đi lại, kể cả khi chưa nói có chuyến đi.
> - Bỏ phần loại trừ câu hỏi thời tiết và địa lý, bỏ câu phân ranh giới với `travel-booking`.
>
> - **Lý do:** muốn skill trả lời được nhiều câu hỏi du lịch hơn.
> - **Kiểm thử:** kích hoạt đúng 48/48, **kích hoạt nhầm 27/48**.
> - **Lỗi đã biết:** kích hoạt cả với "Ngày mai Hà Nội có mưa không?", "Phở bò và phở gà khác nhau thế nào?".
> - **Ảnh hưởng:** ai đang dùng 1.1.0 cần quay về 1.0.0 và mở phiên mới.
> - **Rollback về:** 1.0.0

Khác biệt trong phần `description`:

| | v1.0 | v1.1 |
|---|---|---|
| Kích hoạt khi | Người dùng **sắp đi hoặc đang đi** và cần lời khuyên | Người dùng **nhắc tới** điểm đến, thời tiết, món ăn…, "kể cả khi chưa nói có chuyến đi" |
| Hỏi thời tiết, địa lý đơn thuần | Loại trừ | Không loại trừ |
| Ranh giới với `travel-booking` | Có ghi | Bị bỏ |

## 4. Rollback plan cho sự cố v1.1

**Tình huống:** v1.1 đổi Trigger Conditions và kích hoạt sai. Giả định bản này đã tới tay nhóm vì lúc đó chưa có cổng kiểm tra.

**Khi nào rollback:** chạy bộ thử trên bản đang dùng.

| Dấu hiệu | Xử lý |
|---|---|
| Kích hoạt nhầm quá 5%, hoặc chiếm việc của skill khác | **Rollback ngay** |
| Bỏ sót quá 10%, hoặc một câu quan trọng kém rõ so với bản trước | **Rollback ngay** |
| Lỗi hiếm và vô hại | Giữ bản hiện tại, ghi vào "Lỗi đã biết", sửa ở bản PATCH |
| Bản cũ cũng bị lỗi y như vậy | Không phải do v1.1. Kiểm tra model hoặc skill khác vừa đổi |

v1.1 kích hoạt nhầm 27/48 (56%), v1.0 là 0/48, nên phải rollback.

| # | Bước | Người làm | Kết quả diễn tập |
|---|---|---|---|
| 1 | **Xác nhận:** hỏi cùng một bộ câu trên v1.0 và v1.1 | Owner | v1.0 nhầm 0/48, v1.1 nhầm 27/48 |
| 2 | **Báo nhóm:** bản nào lỗi, quay về bản nào | Owner | Mẫu tin ở dưới |
| 3 | **Quay về:** `python manage.py rollback 1.0.0` | Owner | File giống hệt bản phát hành |
| 4 | **Mở phiên mới**, vì phiên cũ có thể còn giữ hướng dẫn lỗi | Mọi người | Mỗi câu thử là một phiên mới |
| 5 | **Hỏi thử:** `python manage.py smoke` | Owner | Trước rollback đúng **4/8**, sau rollback đúng **8/8** |
| 6 | **Đánh dấu** 1.1.0 là đã thu hồi trong changelog. Không xóa, không sửa đè | Owner | Đã ghi |
| 7 | **Tìm nguyên nhân**, thêm câu lỗi vào bộ thử, sửa thành 1.1.1 | Người sửa | Bên dưới |
| 8 | **Phát hành lại** qua cổng kiểm tra và PR | Reviewer | [PR #1](https://github.com/phihungdeptraino2/AI_Study/pull/1) |

Nhật ký đầy đủ: [rollback_drill.txt](results/rollback_drill.txt).

**Nếu chính việc rollback bị lỗi:** công cụ từ chối quay về bản chưa phát hành hoặc bản đã bị sửa. Tôi đã thử thêm một dòng vào bản sao của 1.0.0, công cụ từ chối đúng. Khi đó lấy lại file gốc từ Git, hoặc tạm gỡ skill: AI vẫn trả lời được, chỉ là không theo quy trình riêng.

**Mẫu tin báo nhóm:**

> travel-planning 1.1.0 đang kích hoạt nhầm khi chỉ hỏi thời tiết hoặc món ăn. Mọi người quay về 1.0.0 và mở phiên mới. Nếu gặp câu nào bị nhầm, gửi mình câu đó kèm số phiên bản. Bản sửa sẽ là 1.1.1.

**Nguyên nhân:** trigger dựa vào *từ được nhắc tới* (điểm đến, thời tiết) thay vì *việc người dùng cần* (lời khuyên cho chuyến đi). Lỗi lọt qua nếu bộ thử chỉ có câu nên kích hoạt.

**Bản sửa:**

- **1.1.1-rc1** hết kích hoạt nhầm, nhưng câu "Mai tôi lên Đà Lạt, thời tiết thế nào, nên mặc gì?" giảm từ 4/4 xuống 2/4. Tổng điểm vẫn đạt ngưỡng, nên tôi thêm điều kiện 4 (so từng câu) và loại bản này.
- **1.1.1** nói rõ: có chuyến đi thì vẫn dùng, kể cả khi chỉ hỏi thời tiết hay món ăn. Bản này qua tất cả điều kiện.

## 5. Kết quả thử

Mỗi phiên bản: 24 câu × 2 model × 2 lần = 96 lượt, cài cùng skill `travel-booking`. Trong 24 câu, 12 câu nên và 12 câu không nên kích hoạt. Tính kích hoạt bằng lệnh gọi skill thật trong log, không dựa vào lời AI nói.

| Câu không nên kích hoạt | v1.0 | v1.1 | v1.1.1 |
|---|---:|---:|---:|
| Tôi muốn biết thời tiết Đà Lạt ngày mai. | 0/4 | **4/4** | 0/4 |
| Ngày mai Hà Nội có mưa không? | 0/4 | **4/4** | 0/4 |
| Đà Lạt nằm ở độ cao bao nhiêu? | 0/4 | **4/4** | 0/4 |
| Quán bún chả nào ngon ở Hà Nội? | 0/4 | **4/4** | 0/4 |
| Lập kế hoạch tài chính năm sau, trong đó có khoản đi du lịch. | 0/4 | **3/4** | 0/4 |
| Sài Gòn hôm nay nóng bao nhiêu độ? | 0/4 | **4/4** | 0/4 |
| Phở bò và phở gà khác nhau thế nào? | 0/4 | **3/4** | 0/4 |
| Sông Hương dài bao nhiêu km? | 0/4 | **1/4** | 0/4 |

Các câu không nên kích hoạt còn lại đều 0/4 ở cả ba bản. File và kết quả của rc1 và 1.1.1 nằm trong [PR #1](https://github.com/phihungdeptraino2/AI_Study/pull/1/files). Bộ câu: [cases.json](eval/cases.json), [new_cases.json](eval/new_cases.json).

**Giới hạn**

- Số câu thử ít, do tôi tự viết, chỉ chạy trên hai model của Claude. Kết quả 48/48 không có nghĩa là không bao giờ sai.
- `new_cases.json` được viết sau khi có rc1 và không dùng để sửa mô tả. Nhưng bộ `cases.json` thì có, nên điểm trên bộ đó dễ đẹp hơn thực tế.
- Điều kiện 4 được thêm **sau khi** thấy lỗi của rc1, không phải có sẵn từ đầu.
- Chưa có giai đoạn cho vài người dùng thử, và chưa có reviewer thứ hai.

## 6. Review câu trả lời của AI

**Dùng được:** đủ 8 bước, đúng yêu cầu không viết source code. Quy tắc phiên bản rõ. AI nhắc mở phiên mới sau rollback và phải thử cả câu không nên kích hoạt, hai ý này tôi đều thấy cần khi chạy thật.

| Điểm cần chỉnh | Tôi làm |
|---|---|
| Prompt 1 đề xuất phát hành khi test chức năng đạt từ 90%. Bản rc1 đúng 94/96 (98%) nên vẫn lọt, dù một câu quan trọng bị kém đi | Bắt buộc so từng câu với bản đang dùng. AI có nêu ý này ở prompt 2 |
| Bảng phiên bản ở prompt 1 không nói đổi trigger thì tăng số nào. Prompt 2 mới gợi ý một phần | Ghi rõ: mở rộng trigger là MINOR, sửa kích hoạt nhầm là PATCH, bỏ bớt việc đang nhận là MAJOR |
| Prompt 2 cho phép ra 1.1.1 tạm: tính năng của 1.1 với trigger của 1.0 | Luôn rollback về 1.0 trước. Ghép hai bản tạo ra một bản mới, cũng phải thử lại nên không nhanh hơn |

## 7. Prompt và output gốc

Hai prompt được gửi trong hai phiên riêng, giữ nguyên văn đề bài.

<details><summary>Prompt 1</summary>

```text
Bạn là chuyên gia quản lý AI Agent Skills.
 
Một nhóm đang phát triển
Travel Planning Skill.
 
Phiên bản hiện tại: v1.0
 
Hãy đề xuất quy trình:
 
1. Tạo Skill.
2. Kiểm thử trước khi phát hành.
3. Quản lý phiên bản.
4. Chia sẻ Skill cho nhóm.
5. Thu thập feedback.
6. Cập nhật Skill.
7. Rollback khi có lỗi.
8. Ngừng sử dụng Skill.
 
Giải thích:
- Khi nào nên tăng version?
- Làm sao tránh làm hỏng Skill đang dùng?
- Cần lưu những thông tin gì trong changelog?
 
Không viết source code.
```

</details>

<details><summary>Output 1 (nguyên văn)</summary>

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

</details>

<details><summary>Prompt 2: sự cố v1.1</summary>

```text
Giả sử:

"Phiên bản v1.1 thay đổi Trigger Conditions và khiến Skill kích hoạt sai trong một số trường hợp."

Hãy đề xuất cách xử lý.
```

</details>

<details><summary>Output 2 (nguyên văn)</summary>

# Xử lý lỗi kích hoạt sai ở v1.1

Lỗi nằm ở điều kiện kích hoạt (chủ yếu là phần `description` trong `SKILL.md`), nên mục tiêu là **khôi phục trigger trước, cải tiến sau**.

## 1. Đánh giá mức độ (làm ngay)

- Thu thập các câu yêu cầu bị sai, và phân hai loại:
  - **Kích hoạt nhầm:** "Đổi giúp 500 USD sang VND" mà Travel Skill lại chạy.
  - **Bỏ sót:** "Cuối tuần này đi Huế chơi gì?" mà Skill không chạy. Người dùng ít báo lỗi loại này, nên phải chủ động test.
- Chạy cùng các câu đó trên v1.0 để xác nhận lỗi do v1.1, không phải do model thay đổi.
- Xếp mức: gây hành động nguy hiểm hoặc lộ dữ liệu là S1; chiếm chỗ Skill khác hoặc trả lời lệch thường xuyên là S2; hiếm và vô hại là S3.

## 2. Ngăn chặn

| Tình huống | Cách làm |
|---|---|
| S1 hoặc S2, v1.1 chỉ đổi trigger | Đưa stable về v1.0 |
| S1 hoặc S2, v1.1 còn có tính năng cần giữ | Phát hành **v1.1.1**: tính năng của 1.1 với trigger của 1.0, sau khi test lại |
| S3 | Giữ v1.1, ghi vào "Lỗi còn tồn tại", sửa ở bản patch |

Nếu v1.1.1 chưa test kịp thì rollback về v1.0 trước. Trigger cũ cũng có thể không khớp với tính năng mới của 1.1, nên cần test cả hai.

Báo cho nhóm: bản nào lỗi, đang dùng bản nào, cần mở phiên làm việc mới.

## 3. Tìm nguyên nhân

So sánh trigger của 1.0 và 1.1, thường gặp:

- Mô tả quá rộng, ví dụ "mọi câu hỏi liên quan đến du lịch hoặc địa điểm".
- Thiếu phần loại trừ (dịch thuật, đổi tiền, hỏi địa lý đơn thuần).
- Trùng phạm vi với Skill khác.
- Mô tả quá hẹp, chỉ khớp vài từ khóa.

Cũng cần hỏi: **vì sao test không bắt được?** Thường do bộ test chỉ có ví dụ nên kích hoạt.

## 4. Sửa

Viết bộ test trigger trước khi sửa, gồm ba nhóm:

| Nhóm | Ví dụ | Kỳ vọng |
|---|---|---|
| Nên kích hoạt | "Lên kế hoạch đi Nhật 5 ngày" | Có |
| Không nên kích hoạt | "Thủ đô của Úc là gì?" | Không |
| Ranh giới | "Đà Lạt tháng 12 lạnh không?" | Nhóm thống nhất trước |

- Đưa mọi câu lỗi thực tế vào bộ test.
- Chỉ sửa trigger, không gộp thay đổi khác.
- Chạy mỗi câu nhiều lần, có cài cùng các Skill khác như môi trường thật.
- Đừng chỉ nhồi đúng các câu lỗi vào mô tả. Giữ riêng một số câu chưa dùng khi sửa để kiểm tra lại.

**Ngưỡng đề xuất:** 0 lỗi ở các câu quan trọng, tỷ lệ đúng từ 95%, và không kém v1.0 ở câu nào đã đúng trước đó.

## 5. Phát hành lại

Sửa trigger là sửa lỗi nên tăng **PATCH**: `1.1.1`, hoặc `1.1.2` nếu 1.1.1 đã dùng làm bản tạm. Nếu nhóm chủ ý đổi phạm vi của Skill thì đó là MINOR hoặc MAJOR.

Phát hành beta, theo dõi vài ngày, rồi đưa lên stable.

## 6. Ghi lại và phòng ngừa

**Changelog mẫu:**

> **Fixed:** trigger của 1.1.0 kích hoạt nhầm với câu hỏi ngoài phạm vi.
> **Nguyên nhân:** mô tả quá rộng, thiếu test âm tính.
> **Ảnh hưởng:** không dùng 1.1.0.
> **Kiểm thử:** số câu đã chạy, tỷ lệ đúng, model đã dùng.

**Quy định thêm:**
- Mọi thay đổi trigger phải chạy đủ ba nhóm test.
- Reviewer xem riêng phần khác biệt của `description`.
- Đánh dấu 1.1.0 là "không khuyến nghị", không sửa đè lên nó.

</details>

## 8. Chạy lại

```bash
python eval/gate.py score 1.1.0    # chấm lại kết quả đã lưu, không gọi AI
python eval/gate.py run 1.1.0      # chạy lại với AI, cần Claude Code CLI
python manage.py install 1.0.0
python manage.py rollback 1.0.0
```
