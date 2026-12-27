# AI Study – HungHP6

**Bài P01: Instruction & context design**

- **Model:** Claude Sonnet 5.6, chạy qua Claude Code CLI
- **Ngày thực hiện:** 27/12/2026
- **Cách chạy:** mỗi session là một phiên mới, không có lịch sử chat, memory hay công cụ tra cứu web. Mỗi session gửi đúng 1 prompt, output bên dưới giữ nguyên văn.
- **Tách các phần:** system prompt truyền riêng qua `--system-prompt`; chỉ dẫn, dữ liệu và nhiệm vụ tách bằng thẻ XML `<instructions>`, `<context>`, `<task>`.

## Session 1: Basic Prompt

### Prompt

System prompt (trung tính):

```text
You are a helpful assistant.
```

User prompt:

```text
Plan a trip to Da Lat.
```

### Output

> # Da Lat: 3 days, 2 nights
>
> I've assumed two people on a mid-range budget who like a mix of sights, nature and food.
>
> **Timing:** if you're going now, New Year is very busy, so book transport and a room before anything else. Expect cool days and chilly nights, roughly 12–24°C.
>
> ## Itinerary
>
> **Day 1: Town center**
> - **Morning:** arrive, drop your bags, eat *bánh căn*
> - **Afternoon:** Crazy House, Domaine de Marie Church, a café around Xuan Huong Lake
> - **Evening:** night market for grilled rice paper (*bánh tráng nướng*) and hot soy milk
>
> **Day 2: Clouds and countryside**
> - **Early morning:** cloud hunting at Cau Dat tea hills (leave around 4:30–5:00; clouds aren't guaranteed)
> - **Late morning:** Linh Phuoc Pagoda on the way back
> - **Afternoon:** rest, then visit a flower garden or strawberry farm
> - **Evening:** chicken and *lá é* leaf hotpot
>
> **Day 3: Lake and waterfall**
> - **Morning:** Truc Lam Monastery and Tuyen Lam Lake
> - **Late morning:** Datanla Waterfall and its alpine coaster
> - **Afternoon:** *bánh mì xíu mại*, buy artichoke tea or dried fruit, depart
>
> ## Rough budget per person, excluding travel to Da Lat
>
> | Item | VND |
> |---|---|
> | Room, 2 nights (shared) | 500,000–1,000,000 |
> | Food and coffee | 750,000–1,200,000 |
> | Local transport | 300,000–600,000 |
> | Tickets and activities | 400,000–700,000 |
> | **Total** | **about 2–3.5 million** |
>
> These are estimates from general knowledge, not live prices, and holiday rates may be considerably higher.
>
> ## Practical tips
> - **Getting there:** from Ho Chi Minh City, a sleeper bus takes about 7–8 hours. From Hanoi, fly into Lien Khuong airport, about 45 minutes from town.
> - **Getting around:** taxis or a car with a driver are easiest. Rent a motorbike only if you're licensed and comfortable on steep, foggy roads.
> - **Where to stay:** near the center for convenience, or by Tuyen Lam Lake for quiet.
> - **Pack:** a warm jacket, shoes with good grip and a light raincoat.
>
> **To tailor this, tell me** your travel dates, starting city, number of people, budget, and what you enjoy most (cafés, hiking, food, photos or relaxing).

### Nhận xét

- AI tự chọn 3 ngày 2 đêm, 2 người, ngân sách tầm trung. Giả định chỉ được nói ngắn trong một câu đầu.
- Lịch trình ở dạng gạch đầu dòng. Các buổi không đều: ngày 2 có 4 mốc, ngày 3 không có buổi tối.
- AI đưa ra khoảng giá cụ thể (tổng 2–3,5 triệu/người). Có ghi là ước tính từ kiến thức chung, nhưng không có nguồn để kiểm chứng.

## Session 2: Instruction

### Prompt

System prompt:

```text
Bạn là trợ lý lập kế hoạch du lịch Đà Lạt, trung thực về những gì mình không chắc.
```

User prompt:

```xml
<instructions>
1. Lập lịch trình dạng bảng với các cột: Ngày | Buổi | Hoạt động | Địa điểm | Ghi chú.
   Lý do: bảng dễ đọc và dễ so sánh.
2. Mỗi ngày chia đúng 3 buổi: Sáng, Chiều, Tối.
   Lý do: dễ kiểm tra lịch có quá dày hay bị trống không.
3. Trước bảng, có mục "Assumptions" liệt kê mọi điều bạn tự giả định.
   Lý do: để tôi phát hiện và sửa giả định sai.
4. Không tự bịa giá. Nếu không có nguồn chắc chắn, ghi "Cần kiểm tra".
   Lý do: giá sai làm hỏng kế hoạch chi tiêu.
</instructions>

<task>
Lập kế hoạch chuyến đi Đà Lạt.
</task>
```

### Output

> ## Assumptions
>
> Bạn chưa cho thông tin chuyến đi, nên mình tự giả định như sau. Sai chỗ nào bạn sửa giúp.
>
> 1. Chuyến đi **3 ngày 2 đêm**.
> 2. Đi vào **khoảng giữa tháng 1/2027**, tránh Tết Dương lịch và Tết Nguyên đán.
> 3. **2 người lớn**, không có trẻ em hay người cao tuổi, sức khỏe đi bộ bình thường.
> 4. **Đến Đà Lạt từ sáng ngày 1** và **rời đi tối ngày 3**. Chưa tính chặng đi và về vì không biết bạn xuất phát từ đâu.
> 5. Ở **khu trung tâm**, gần chợ Đà Lạt.
> 6. Di chuyển bằng **xe máy thuê hoặc taxi**.
> 7. Thích cảnh đẹp, cà phê, ăn uống, **nhịp độ vừa phải**, không chơi mạo hiểm.
> 8. **Ngân sách chưa xác định.**
>
> ## Lịch trình
>
> | Ngày | Buổi | Hoạt động | Địa điểm | Ghi chú |
> |---|---|---|---|---|
> | 1 | Sáng | Ăn sáng, gửi hành lý, dạo nhẹ | Quảng trường Lâm Viên, Hồ Xuân Hương | Giờ nhận phòng: cần kiểm tra |
> | 1 | Chiều | Tham quan kiến trúc | Dinh III (Bảo Đại), Nhà thờ Con Gà | Giá vé, giờ mở cửa: cần kiểm tra |
> | 1 | Tối | Ăn vặt, dạo chợ | Chợ đêm Đà Lạt | Hỏi giá trước khi gọi món. Chi phí: cần kiểm tra |
> | 2 | Sáng | Thăm thiền viện, ngắm hồ | Thiền viện Trúc Lâm, Hồ Tuyền Lâm | Mặc kín đáo. Giá cáp treo (nếu đi): cần kiểm tra |
> | 2 | Chiều | Ngắm thác | Thác Datanla | Cùng hướng với buổi sáng. Vé và máng trượt: cần kiểm tra |
> | 2 | Tối | Ăn lẩu, uống cà phê | Khu trung tâm | Lẩu gà lá é là món đáng thử. Giá: cần kiểm tra |
> | 3 | Sáng | Đi tàu cổ, thăm chùa | Ga Đà Lạt, Trại Mát, Chùa Linh Phước | Giờ tàu và giá vé: cần kiểm tra. Chuyến về quyết định giờ buổi chiều |
> | 3 | Chiều | Ngắm đồi chè, cà phê | Đồi chè Cầu Đất | Cùng hướng Trại Mát nhưng xa hơn. Nếu đi tàu khứ hồi, cần quay về ga lấy xe hoặc gọi taxi |
> | 3 | Tối | Mua quà, lấy hành lý, ra về | Chợ Đà Lạt | Chừa thời gian ra bến xe hoặc sân bay Liên Khương (ngoài trung tâm, khá xa) |
>
> ## Những điều mình chưa chắc
>
> - Mình không tra cứu trực tuyến được trong cuộc trò chuyện này. Tên địa điểm và cách nhóm theo hướng đi dựa trên kiến thức có sẵn, nên **tình trạng hoạt động, sửa chữa, giờ mở cửa** cần kiểm tra lại trước khi đi.
> - **Giá vé máy bay hoặc xe khách, khách sạn, thuê xe, vé tham quan, ăn uống:** đều cần kiểm tra.
> - **Thời tiết:** tháng 1 thường là mùa khô, sáng và tối lạnh. Nên mang áo ấm và xem dự báo sát ngày đi.
>
> ## Để chỉnh lịch cho đúng
>
> Bạn cho mình biết **ngày đi và số ngày, điểm xuất phát, số người, ngân sách và sở thích** (săn mây, chụp ảnh, ăn uống, nghỉ dưỡng…) nhé.

### Nhận xét

- Làm đúng 4 chỉ dẫn: bảng đủ 5 cột, mỗi ngày đủ Sáng/Chiều/Tối, có mục Assumptions trước bảng, không đưa giá mà ghi "cần kiểm tra".
- Nội dung vẫn chung chung. AI phải tự đặt 8 giả định và để "Ngân sách chưa xác định".
- Giả định đã hiện rõ nên dễ thấy chỗ sai: 3 ngày thay vì 2, "xe máy thuê hoặc taxi" thay vì xe máy.

## Session 3: Instruction + Context

### Prompt

System prompt giữ nguyên như session 2. User prompt giữ nguyên `<instructions>` và `<task>`, chỉ thêm `<context>`:

```xml
<instructions>
1. Lập lịch trình dạng bảng với các cột: Ngày | Buổi | Hoạt động | Địa điểm | Ghi chú.
   Lý do: bảng dễ đọc và dễ so sánh.
2. Mỗi ngày chia đúng 3 buổi: Sáng, Chiều, Tối.
   Lý do: dễ kiểm tra lịch có quá dày hay bị trống không.
3. Trước bảng, có mục "Assumptions" liệt kê mọi điều bạn tự giả định.
   Lý do: để tôi phát hiện và sửa giả định sai.
4. Không tự bịa giá. Nếu không có nguồn chắc chắn, ghi "Cần kiểm tra".
   Lý do: giá sai làm hỏng kế hoạch chi tiêu.
</instructions>

<context>
- Thời gian: 2 ngày
- Số người: 2
- Ngân sách: 3 triệu đồng
- Phương tiện: xe máy
- Sở thích: thiên nhiên và cà phê
- Chỗ ở: đã đặt phòng
</context>

<task>
Lập kế hoạch chuyến đi Đà Lạt.
</task>
```

### Output

> # Kế hoạch Đà Lạt 2 ngày cho 2 người
>
> ## Assumptions
>
> 1. 3 triệu là **tổng cho cả 2 người**, không gồm tiền phòng và vé đi/về Đà Lạt.
> 2. Hai bạn đã ở Đà Lạt từ sáng ngày 1 và còn đủ cả tối ngày 2.
> 3. Chỗ ở gần trung tâm (chợ Đà Lạt, hồ Xuân Hương).
> 4. Chưa có xe sẵn nên có thể phải thuê; ít nhất một người có bằng lái phù hợp.
> 5. Sức khỏe bình thường, dậy sớm được, thích đi thong thả hơn là đi nhiều điểm.
> 6. Chưa biết ngày đi. Nếu đi dịp Tết Dương lịch sắp tới, nên tính đến đông khách, kẹt xe và giá tăng.
>
> ## Lịch trình
>
> | Ngày | Buổi | Hoạt động | Địa điểm | Ghi chú |
> |---|---|---|---|---|
> | 1 | Sáng | Dạo rừng thông, ngắm hồ, thăm thiền viện | Hồ Tuyền Lâm, Thiền viện Trúc Lâm | Mặc lịch sự khi vào thiền viện. Phí gửi xe: Cần kiểm tra |
> | 1 | Chiều | Cà phê view hồ hoặc rừng thông, nghỉ dài | Khu hồ Tuyền Lâm | Chọn quán có đánh giá gần đây. Giá nước: Cần kiểm tra |
> | 1 | Tối | Ăn tối, dạo chợ đêm | Chợ Đà Lạt | Hỏi giá trước khi gọi món. Giá: Cần kiểm tra |
> | 2 | Sáng | Săn mây, ngắm đồi chè, uống cà phê | Cầu Đất | Đi rất sớm, khoảng 5h. Không chắc có mây. Giá, phí vào cổng: Cần kiểm tra |
> | 2 | Chiều | Về nghỉ, rồi cà phê sân vườn | Khu Trại Mát, trên đường Cầu Đất về trung tâm | Có thể ghé quán trước khi về phòng nếu tiện đường. Giá: Cần kiểm tra |
> | 2 | Tối | Đi dạo, cà phê hoặc sữa đậu nành nóng | Quanh hồ Xuân Hương, trung tâm | Buổi nhẹ để kết thúc chuyến đi. Giá: Cần kiểm tra |
>
> ## Ngân sách
>
> Đây là **mức trần tôi đề xuất để tự kiểm soát chi tiêu**, không phải giá thực tế:
>
> | Khoản | Mức trần |
> |---|---|
> | Ăn uống | 1.200.000đ |
> | Cà phê | 600.000đ |
> | Thuê xe và xăng | 400.000đ |
> | Vé, gửi xe | 400.000đ |
> | Dự phòng | 400.000đ |
> | **Tổng** | **3.000.000đ** |
>
> ## Những điều tôi chưa chắc
>
> - Tôi chưa tra cứu trực tuyến, nên **giờ mở cửa, giá và tình trạng hoạt động** của các điểm cần được kiểm tra lại trên Google Maps.
> - **Thời tiết:** cuối tháng 12 thường khô và lạnh về sáng sớm. Nên mang áo ấm, găng tay và xem dự báo trước ngày đi Cầu Đất.
> - **Đi xe máy:** đường đèo sáng sớm có thể có sương mù, nên đi chậm và bật đèn.
>
> Bạn cho tôi biết **ngày đi, địa chỉ phòng và giờ đến/về** để tôi chỉnh lịch cho sát hơn nhé.

### Nhận xét

Kiểm tra AI có dùng đúng context không:

| Context đã cho | AI sử dụng thế nào | Đạt? |
|---|---|---|
| 2 ngày | Lịch đúng 2 ngày, 6 buổi | Có |
| 2 người | Lập cho 2 người | Có |
| 3 triệu | Chia mức trần, cộng đúng 3.000.000đ | Có, nhưng phải giả định đây là tổng cho 2 người và không gồm tiền phòng |
| Xe máy | Có khoản thuê xe và xăng, lưu ý đường đèo sương mù | Một phần: AI giả định chưa có xe, phải thuê |
| Thiên nhiên, cà phê | Hồ Tuyền Lâm, rừng thông, Cầu Đất; cà phê có ở 4/6 buổi | Có |
| Đã đặt phòng | Không gợi ý đặt phòng, chỉ hỏi địa chỉ để chỉnh lịch | Có |

- Bảng ngân sách là mức trần để kiểm soát chi tiêu, AI nói rõ đó không phải giá thực tế, nên không vi phạm chỉ dẫn "không tự bịa giá".

## So sánh 3 sessions

| Tiêu chí | Session 1: Basic | Session 2: Instruction | Session 3: + Context |
|---|---|---|---|
| Lịch trình dạng bảng | Không | Có, đủ 5 cột | Có, đủ 5 cột |
| Đủ sáng/chiều/tối | Không đều | Đủ 9/9 buổi | Đủ 6/6 buổi |
| Nêu assumptions | 1 câu ngắn | Mục riêng, 8 giả định | Mục riêng, 6 giả định |
| Xử lý giá | Đưa khoảng giá, không có nguồn | Ghi "cần kiểm tra" | Ghi "Cần kiểm tra", thêm mức trần theo ngân sách |
| Số ngày | 3 (tự đoán) | 3 (tự đoán) | 2 (đúng yêu cầu) |
| Phù hợp nhu cầu | Thấp | Thấp, nhưng dễ sửa | Cao |
| Việc còn phải làm | Viết lại gần hết | Sửa giả định, lập lại lịch | Kiểm tra giá, giờ mở cửa, thời tiết |

**Kết luận:** Instruction làm thay đổi *cách trình bày và độ kiểm chứng được*. Context làm thay đổi *nội dung và độ phù hợp*. Session 3 dùng được nhất vì có cả hai.

**Giới hạn của phép so sánh:** mỗi prompt chỉ chạy 1 lần. Từ session 1 sang 2 còn đổi cả ngôn ngữ và system prompt, nên khác biệt không hoàn toàn do phần `<instructions>`. Từ session 2 sang 3 chỉ thêm `<context>`.

## Lessons learned

1. **Instruction tốt không thay được context.** Session 2 làm đúng mọi chỉ dẫn về định dạng nhưng vẫn lập lịch 3 ngày, trong khi nhu cầu là 2 ngày. Lần sau cần đưa cả yêu cầu trình bày lẫn dữ kiện thực tế ngay từ đầu.
2. **Nên chỉ rõ AI phải làm gì khi không biết.** Session 1 đưa khoảng giá không có nguồn. Khi có chỉ dẫn ghi "Cần kiểm tra", hai session sau không còn đưa giá dịch vụ. Lần sau nên kèm cách xử lý thay thế, không chỉ cấm.
3. **Context mơ hồ vẫn tạo ra giả định.** "3 triệu" không nói rõ là tổng hay mỗi người; "đi xe máy" không nói là xe riêng hay xe thuê. Mục Assumptions giúp phát hiện các chỗ này. Lần sau nên viết rõ, ví dụ: "3 triệu cho cả 2 người, không gồm tiền phòng, đi xe máy của mình".
