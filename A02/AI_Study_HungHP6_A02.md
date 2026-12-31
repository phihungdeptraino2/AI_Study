# AI Study – HungHP6 – A02: Planning & state

- **Đề bài:** giữ mục tiêu và trạng thái qua nhiều bước. Bài mẫu: refactor nhiều file.
- **Công cụ, model:** Python 3.12, git, vòng lặp agent của bài [A01](../A01), `claude-opus-5-6`
- **Ngày thực hiện:** 31/12/2026
- **Dữ liệu:** dự án đặt phòng nhỏ, giả lập
- **Hỗ trợ AI:** Claude hỗ trợ viết code, chạy thử và soạn báo cáo

**Bài nộp:**

- Kế hoạch: [PLAN.md](results/2_ket_thuc_PLAN.md) khi kết thúc, và [bản lúc bị tắt ngang](results/1_luc_bi_tat_PLAN.md)
- Trạng thái: [state.json](results/2_ket_thuc_state.json) khi kết thúc, và [bản lúc bị tắt ngang](results/1_luc_bi_tat_state.json)
- Log chạy tiếp sau khi dừng giữa chừng: [log.txt](results/log.txt), từ dòng 76

## Kết quả chính

- Agent tự chia việc thành 5 bước, tạo 1 file mới và sửa 5 file, test xanh sau mỗi bước.
- Tôi tắt ngang tiến trình khi nó đang sửa dở bước 3. Tiến trình mới đọc file trạng thái, bỏ qua bước 1 và 2, làm lại bước 3 rồi làm hết.
- 15/15 test đạt, trong đó có 4 thời điểm bị tắt khác nhau.

## Mục lục

1. [Bài toán](#1-bài-toán)
2. [Kế hoạch và trạng thái lưu ở đâu](#2-kế-hoạch-và-trạng-thái-lưu-ở-đâu)
3. [Cách làm một bước và lưu checkpoint](#3-cách-làm-một-bước-và-lưu-checkpoint)
4. [Log chạy tiếp sau khi bị tắt ngang](#4-log-chạy-tiếp-sau-khi-bị-tắt-ngang)
5. [Bị tắt ở thời điểm khác thì sao](#5-bị-tắt-ở-thời-điểm-khác-thì-sao)
6. [Tự kiểm tra](#6-tự-kiểm-tra)
7. [Giới hạn của bài](#7-giới-hạn-của-bài)
8. [Chạy lại](#8-chạy-lại)

## 1. Bài toán

Dự án mẫu [project/](project) có 5 file cùng chép lặp đoạn định dạng tiền (`1.900.000 đ`), 3 file chép lặp đoạn định dạng ngày. Cần gom về `src/formatting.py` mà không làm đổi chữ hiển thị.

Người giao việc viết mục tiêu, ràng buộc và cách kiểm tra cuối trong [goal.json](goal.json). Agent tự đọc code và lập các bước.

Dự án có một chỗ dễ sửa nhầm: `report.py` cố ý dùng ngày kiểu `2027-01-05`. Agent đã ghi điều này vào kế hoạch và giữ nguyên.

## 2. Kế hoạch và trạng thái lưu ở đâu

| File | Dùng để |
|---|---|
| `state.json` | Lưu toàn bộ: mục tiêu, ràng buộc, các bước, bước nào xong, số lần thử, ghi chú, tổng token, checkpoint. Máy đọc file này để chạy tiếp |
| `PLAN.md` | Cùng nội dung đó, viết cho người đọc |
| `log.txt` | Nhật ký của mọi phiên |
| Commit trong git | Checkpoint của code, mỗi bước xong là một commit |

- **Mỗi bước là một hội thoại mới.** Agent không nhớ gì từ bước trước, chỉ biết những gì ghi trong `state.json`. Vì vậy tiến trình mới chạy tiếp được như tiến trình cũ.
- **Ghi chú chuyển giữa các bước.** Ví dụ bước 1 dặn bước 2 rằng `format_money` đã có sẵn chữ `đ`.
- **`state.json` được ghi ra file tạm rồi mới đổi tên**, nên bị tắt lúc đang ghi cũng không hỏng file cũ.

## 3. Cách làm một bước và lưu checkpoint

```mermaid
flowchart TD
    A["Đọc state.json"] --> B{"Có phần làm dở?"}
    B -- "có" --> C["Cất ra file .diff, đưa code về checkpoint"]
    B -- "không" --> D["Lấy bước chưa xong đầu tiên"]
    C --> D
    D --> E["Ghi: bước này đang làm, lần thử + 1"]
    E --> F["Agent sửa file, chạy test"]
    F --> G{"Test xanh, đúng file?"}
    G -- "đạt" --> H["Commit code"]
    H --> I["Ghi state.json: bước xong"]
    I --> J{"Còn bước?"}
    J -- "còn" --> D
    J -- "hết" --> K["Kiểm tra mục tiêu cả dự án"]
    G -- "không đạt" --> L["Lưu lý do, dừng"]
```

- **Đúng phạm vi:** ở mỗi bước, agent chỉ ghi được những file đã khai trong kế hoạch.
- **Code được commit trước, trạng thái ghi sau.** Bị tắt ở giữa thì phiên sau quay về checkpoint cũ và làm lại bước đó, không có chuyện ghi "xong" mà code chưa lưu.
- **Vì sao phải đưa code về checkpoint:** phần làm dở có thể mới đúng một nửa. Làm lại từ điểm đã kiểm tra thì chắc chắn hơn đoán xem đã sửa tới đâu.
- **Giới hạn vẫn giữ qua các phiên:** mỗi bước được bắt đầu tối đa 3 lần, cả công việc dùng tối đa 300.000 token. Chạy lại không làm số đếm về 0.

## 4. Log chạy tiếp sau khi bị tắt ngang

[demo.py](demo.py) chạy agent, đợi tới khi nó vừa ghi file ở bước 3 thì tắt cưỡng bức cả tiến trình. Sau đó mở một tiến trình mới. Các dòng chính trong [log.txt](results/log.txt):

```text
=== PHIÊN 1: BẮT ĐẦU ===
ĐÃ LƯU KẾ HOẠCH 5 bước
--- Bước 1/5: Tạo formatting.py và dùng trong booking.py ['src/formatting.py', 'src/booking.py'], lần 1
CHECKPOINT 86a4c73: xong bước 1
--- Bước 2/5: Dùng hàm chung trong email.py ['src/email.py'], lần 1
CHECKPOINT 2803d55: xong bước 2
--- Bước 3/5: Dùng hàm chung trong hotels.py ['src/hotels.py'], lần 1
### demo.py: tiến trình bị tắt ngang ở đây ###
=== PHIÊN 2: CHẠY TIẾP. Đã xong bước [1, 2], đã dùng 81833 token ===
Có phần làm dở ở ['src/hotels.py']: đã cất vào do_dang_phien_1.diff, đưa code về checkpoint 2803d55
--- Bước 3/5: Dùng hàm chung trong hotels.py ['src/hotels.py'], lần 2
CHECKPOINT 9e7e874: xong bước 3
--- Bước 4/5: Dùng hàm chung trong invoice.py ['src/invoice.py'], lần 1
CHECKPOINT 8234f7f: xong bước 4
--- Bước 5/5: Dùng format_money trong report.py ['src/report.py'], lần 1
CHECKPOINT 25121a1: xong bước 5
CÔNG VIỆC DỪNG status=done: test xanh, không còn đoạn định dạng chép lặp
```

| Bước | File | Làm ở | Commit |
|---|---|---|---|
| 1 | `src/formatting.py`, `src/booking.py` | phiên 1 | `86a4c73` |
| 2 | `src/email.py` | phiên 1 | `2803d55` |
| 3 | `src/hotels.py` | phiên 2, lần thử 2 | `9e7e874` |
| 4 | `src/invoice.py` | phiên 2 | `8234f7f` |
| 5 | `src/report.py` | phiên 2 | `25121a1` |

- Bước 1 và 2 không bị làm lại: mã commit trong hai bản `state.json` giống nhau.
- Phần làm dở của bước 3 được cất vào [do_dang_phien_1.diff](results/do_dang_phien_1.diff).
- Lúc bị tắt đã dùng 81.833 token, phiên 2 cộng tiếp lên 133.655.
- Kết quả cuối: [lịch sử commit](results/git_log.txt) và [code sau refactor](results/src_sau_refactor).

## 5. Bị tắt ở thời điểm khác thì sao

Kiểm tra bằng model giả trong [test_planner.py](test_planner.py):

| Tình huống | Kết quả |
|---|---|
| Đang lập kế hoạch | Lập lại kế hoạch |
| Đang sửa dở một bước | Cất phần dở, làm lại bước đó |
| Đã commit nhưng chưa ghi trạng thái | Làm lại bước đó, không bị hai commit |
| Đang ghi `state.json` | File cũ còn nguyên, chạy tiếp được |
| `state.json` bị hỏng | Báo lỗi rõ, không đoán |
| Mất mạng | Dừng, ghi lý do, lần sau chạy tiếp |
| Một bước không xong sau 3 lần | Chuyển cho người xem |
| Hai tiến trình cùng chạy một việc | Tiến trình thứ hai bị chặn |
| Xong mọi bước nhưng còn sót đoạn chép lặp | Không báo xong, chuyển cho người xem |

## 6. Tự kiểm tra

| Tiêu chí | Đạt | Bằng chứng |
|---|---|---|
| Kế hoạch và tiến độ được lưu ra file | ✅ | Mục 2, hai cặp `PLAN.md` và `state.json` trong [results/](results) |
| Dừng giữa chừng vẫn tiếp tục được từ checkpoint | ✅ | Log ở mục 4, các tình huống ở mục 5 |

## 7. Giới hạn của bài

- **Chạy qua Claude Code**, vì máy tôi chưa có API key, giống bài A01.
- **Kế hoạch không tự thay đổi giữa chừng.** Nếu một bước hóa ra sai, agent dừng và chờ người xem, chưa tự lập lại kế hoạch.
- **Token của lượt đang chờ khi bị tắt không được đếm**, vì model chưa kịp trả lời.
- **Test chỉ kiểm tra chữ hiển thị** của dự án mẫu, không chứng minh mọi trường hợp đều giữ nguyên.
- **Code của agent chạy thẳng trên máy**, chưa có sandbox.
- **Mới tắt thật ở một thời điểm.** Các thời điểm còn lại dùng model giả.

## 8. Chạy lại

Cần git, và thư mục `A01` nằm cạnh `A02`.

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt    # macOS, Linux: .venv/bin/pip
.venv/Scripts/python -m unittest test_planner    # không cần mạng hay API key

# Cần Claude Code đã đăng nhập
.venv/Scripts/python demo.py                     # chạy, tắt ngang, chạy tiếp: khoảng 3 phút
.venv/Scripts/python run.py                      # tự thử: nhấn Ctrl+C lúc nào cũng được, rồi chạy lại lệnh này
```

`run.py` làm việc trong thư mục `run/`. Muốn bắt đầu lại từ đầu thì dùng tên thư mục khác, ví dụ `run.py run2`.
