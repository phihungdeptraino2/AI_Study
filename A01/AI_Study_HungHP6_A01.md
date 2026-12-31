# AI Study – HungHP6 – A01: Agent loop

- **Đề bài:** viết vòng lặp quan sát, gọi tool, đánh giá và dừng. Bài mẫu: gỡ lỗi CI.
- **Công cụ, model:** Python 3.12, `anthropic` 2.25.0, `claude-opus-5-6`
- **Ngày thực hiện:** 31/12/2026
- **Dữ liệu:** dự án đặt phòng nhỏ, giả lập
- **Hỗ trợ AI:** Claude hỗ trợ viết code, chạy thử và soạn báo cáo

**Bài nộp:** code vòng lặp ở [agent.py](agent.py), log dừng đúng giới hạn ở [results/2_het_luot.log](results/2_het_luot.log).

## Kết quả chính

- Agent sửa được CI đỏ sau 5 lượt: tìm ra 3 lỗi, sửa 2 file, không đụng vào test.
- Đặt giới hạn 2 lượt thì vòng lặp gọi model đúng 2 lần rồi dừng, ghi rõ `status=partial reason=max_turns`.
- Khi CI không thể xanh, agent không báo xong mà chuyển cho người xem.
- 28/28 test đạt, bao phủ cả 8 stop reason có trong SDK và mọi giới hạn.

## Mục lục

1. [Vòng lặp hoạt động thế nào](#1-vòng-lặp-hoạt-động-thế-nào)
2. [Các giới hạn](#2-các-giới-hạn)
3. [Xử lý từng stop reason](#3-xử-lý-từng-stop-reason)
4. [Log dừng đúng giới hạn](#4-log-dừng-đúng-giới-hạn)
5. [Năm ca chạy thật](#5-năm-ca-chạy-thật)
6. [Tự kiểm tra](#6-tự-kiểm-tra)
7. [Giới hạn của bài](#7-giới-hạn-của-bài)
8. [Chạy lại](#8-chạy-lại)

## 1. Vòng lặp hoạt động thế nào

Model chỉ **đề nghị** việc cần làm. Code của tôi quyết định có cho chạy không, còn được chạy tiếp không, và khi nào thì xong.

```mermaid
flowchart TD
    A["Nhiệm vụ + tool + giới hạn"] --> B{"Còn lượt, token, thời gian?"}
    B -- "hết" --> P["Dừng: partial"]
    B -- "còn" --> C["Gọi model"]
    C --> D{"stop_reason"}
    D -- "tool_use" --> E["Kiểm tra tham số, quyền, vòng lặp"]
    E --> F["Chạy tool, gửi lại kết quả"]
    F --> B
    D -- "end_turn" --> G{"Tự chạy test: xanh?"}
    G -- "xanh" --> H["Xong: done"]
    G -- "đỏ" --> I["Báo lại cho model"]
    I --> B
    D -- "bị cắt, sai schema, tạm nghỉ" --> J["Hỏi lại hoặc làm tiếp, có giới hạn"]
    J --> B
    D -- "từ chối, lý do lạ" --> K["Dừng: escalated"]
```

Mỗi lần chạy kết thúc bằng một trong ba trạng thái, luôn kèm mã lý do:

| Trạng thái | Nghĩa |
|---|---|
| `done` | Vòng lặp đã tự chạy test và thấy xanh |
| `partial` | Dừng giữa chừng vì chạm giới hạn |
| `escalated` | Cần người xem |

Agent có 4 tool, viết trong [tools.py](tools.py): xem danh sách file, đọc file, ghi file, chạy test. Nó chỉ ghi được file `.py` trong `src/`. Nếu ghi được vào `tests/`, nó có thể làm CI xanh bằng cách sửa test.

## 2. Các giới hạn

| Giới hạn | Mặc định | Khi chạm |
|---|---|---|
| Số lượt gọi model | 25 | `partial / max_turns` |
| Tổng token vào và ra, kể cả cache | 200.000 | `partial / budget_tokens` |
| Tổng thời gian | 15 phút | `partial / deadline` |
| Cùng tool, cùng tham số, file không đổi | lần thứ 3 | `partial / loop_detected` |
| Một tool lỗi liên tiếp | thử lại 2 lần | `partial / tool_failing` |
| Báo xong nhưng test chưa xanh | làm tiếp 2 lần, và phải có sửa thêm | `escalated / gate_failed` |

- **Lượt, token và thời gian** được kiểm tra trước mỗi lần gọi model. Thời gian còn lại cũng được truyền cho lần gọi model và lần chạy test, nên không bị treo khi đang chờ.
- **Chống lặp** có tính cả trạng thái file. Chạy lại test sau khi sửa code là bình thường. Đọc cùng một file 3 lần mà không sửa gì là lặp. Sửa qua sửa lại giữa hai phiên bản cũng bị phát hiện.

## 3. Xử lý từng stop reason

`stop_reason` là lý do model ngừng trả lời ở mỗi lượt.

| stop_reason | Vòng lặp làm gì | Test trong [test_agent.py](test_agent.py) |
|---|---|---|
| `tool_use` | Kiểm tra, chạy tool, gửi mọi kết quả trong một tin nhắn | `test_tool_use_then_end_turn_passes_gate` |
| `end_turn` | Chưa tin ngay, tự chạy test. Đỏ thì báo lại cho model | `test_end_turn_is_not_trusted` |
| `max_tokens` | Bỏ câu trả lời bị cắt, không chạy tool trong đó. Hỏi lại 1 lần với giới hạn gấp đôi | `test_max_tokens_never_runs_cut_off_tool` |
| `pause_turn` | Gửi lại nguyên văn để model làm tiếp, vẫn tính vào số lượt | `test_pause_turn_continues_with_same_content` |
| `refusal` | Dừng, ghi nhóm lý do, chuyển cho người. Không tự hỏi lại | `test_refusal_goes_to_human_without_retry` |
| `schema_enforcement_failed` | Bỏ câu trả lời, hỏi lại 1 lần | `test_schema_failure_retries_once` |
| `model_context_window_exceeded` | Dừng, `partial / context_full` | `test_other_stop_reasons` |
| `stop_sequence` | Dừng và báo, vì vòng lặp này không cài chuỗi dừng nào | `test_other_stop_reasons` |
| Giá trị lạ hoặc rỗng | Dừng và báo, không đoán | `test_other_stop_reasons` |

Lỗi mạng hoặc lỗi API dừng với `escalated / model_error`. Lỗi tạm thời do SDK tự thử lại tối đa 3 lần. Vòng lặp không thử lại thêm, để số lần thử không bị nhân lên.

Hàm `check` trong test xác nhận lần dừng nào cũng có trạng thái, lý do và một dòng `DỪNG` trong log.

## 4. Log dừng đúng giới hạn

Ca này đặt `max_turns=2`, model là Claude thật:

```text
Ca 2_het_luot, model claude-opus-5-6, gọi qua Claude Code
BẮT ĐẦU giới hạn: 2 lượt, 200000 token, 900 giây
LƯỢT 1: stop_reason=tool_use, đã dùng 3062 token, 4.0 giây
  model Có vẻ số đêm bị tính dư 1 và số phòng/kiểm tra ngày sai. Tôi xem mã nguồn trước.
  tool  list_files {} -> src/__init__.py src/booking.py src/pricing.py tests/__init__.py tests/test_booking.py
  tool  read_file {"path": "tests/test_booking.py"} -> import unittest from datetime import date from src.booking import create_booking D10, D12 = date(2027, 1, 10), date(2027, 1, 12) class BookingTest(unittest.Test...
LƯỢT 2: stop_reason=tool_use, đã dùng 6732 token, 8.4 giây
  model Test đã rõ, giờ tôi đọc hai file nguồn.
  tool  read_file {"path": "src/booking.py"} -> """Tạo booking giả lập.""" from datetime import date from src.pricing import total_price def create_booking(price_per_night: int, check_in: date, check_out: dat...
  tool  read_file {"path": "src/pricing.py"} -> """Tính tiền phòng cho TravelMate.""" from datetime import date GUESTS_PER_ROOM = 2 def count_nights(check_in: date, check_out: date) -> int: return (check_out ...
DỪNG status=partial reason=max_turns: đã dùng hết 2 lượt
  tổng: 2 lượt, 6732 token, 8.4 giây

File đã sửa: không có
CI sau khi dừng: ĐỎ
```

Sau lượt 2, model vẫn muốn làm tiếp (`stop_reason=tool_use`), nhưng vòng lặp không gọi nó lần thứ 3. Kết quả ghi đúng thực tế: chưa sửa gì, CI vẫn đỏ.

## 5. Năm ca chạy thật

| Ca | Giới hạn | Kết quả | Lượt | Token | Giây |
|---|---|---|---|---|---|
| [1. Sửa xong](results/1_sua_xong.log) | mặc định | `done / gate_passed`, CI xanh | 5 | 21.896 | 23,0 |
| [2. Hết lượt](results/2_het_luot.log) | 2 lượt | `partial / max_turns` | 2 | 6.732 | 8,4 |
| [3. Hết token](results/3_het_token.log) | 5.000 token | `partial / budget_tokens` | 2 | 6.725 | 9,0 |
| [4. Hết giờ](results/4_het_gio.log) | 12 giây | `partial / deadline` | 3 | 6.672 | 12,0 |
| [5. Không thể sửa](results/5_khong_the_sua.log) | mặc định | `escalated / gate_failed` | 6 | 34.252 | 33,7 |

- **Ca 1:** ba lỗi là tính dư một đêm, làm tròn xuống số phòng, và cho trả phòng cùng ngày nhận.
- **Ca 3:** vượt 1.725 token, vì số token chỉ biết được sau khi model trả lời xong.
- **Ca 4:** lượt 3 bị cắt khi đang chờ model trả lời.
- **Ca 5:** có thêm hai test đòi hai tổng tiền khác nhau cho cùng một đầu vào. Agent sửa 3 lỗi thật, nói rõ vì sao phần còn lại không sửa được, và vòng lặp chuyển cho người quyết định.

## 6. Tự kiểm tra

| Tiêu chí | Đạt | Bằng chứng |
|---|---|---|
| Có giới hạn số lượt, token và thời gian | ✅ | Mục 2, ca 2, 3 và 4 ở mục 5 |
| Xử lý rõ từng stop reason, không lỗi âm thầm | ✅ | Mục 3, 28/28 test đạt |

## 7. Giới hạn của bài

- **Chưa chạy với Claude API thật.** Máy tôi chưa có API key, nên 5 ca trên gọi Claude qua Claude Code, mỗi lần chỉ lấy một lượt trả lời. Vòng lặp, tool và giới hạn vẫn là code trong bài.
- **Ở 5 ca đó, `stop_reason` được suy ra:** có lời gọi tool là `tool_use`, không có là `end_turn`. Các stop reason khác mới được thử bằng model giả.
- **Phần gọi API** (`ApiModel` trong [models.py](models.py)) đã chạy bằng SDK thật với một máy chủ giả trên máy.
- **Chưa có sandbox.** Code do agent viết chạy thẳng trên máy, trong một thư mục tạm. Dùng thật thì nên chạy trong container không có mạng.
- **Cổng kiểm tra chỉ tốt bằng bộ test.** Nó chặn được việc thoát sớm và sửa file test, nhưng code cố tình in ra kết quả giả vẫn có thể qua mặt.
- **Mỗi ca mới chạy một lần với bản code này**, nên số lượt và số token chỉ là ví dụ.

## 8. Chạy lại

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt      # macOS, Linux: .venv/bin/pip
.venv/Scripts/python -m unittest test_agent        # không cần mạng hay API key

.venv/Scripts/python run.py 2_het_luot             # cần Claude Code đã đăng nhập
.venv/Scripts/python run.py                        # cả 5 ca, khoảng 1 phút

ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
.venv/Scripts/python run.py 1_sua_xong --api       # gọi thẳng Claude API
```

`run.py` ghi đè log cùng tên trong `results/`.
