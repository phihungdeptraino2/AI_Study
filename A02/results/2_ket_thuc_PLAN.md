# Mục tiêu

Gom mọi đoạn định dạng tiền và ngày đang bị chép lặp trong src/ về một file chung src/formatting.py, rồi cho các file khác dùng lại.

Ràng buộc:

- Chữ hiển thị cho người dùng phải giữ nguyên từng ký tự
- Mỗi bước sửa tối đa 2 file, và test phải xanh sau mỗi bước
- Không sửa file trong tests/

# Tiến độ: 5/5 bước

Trạng thái `done`, phiên 2, 133655 token, checkpoint `25121a1`

- [x] **Bước 1. Tạo formatting.py và dùng trong booking.py** (src/formatting.py, src/booking.py)
  - Việc cần làm: Tạo src/formatting.py với 2 hàm: format_money(value: int) -> str, đổi dấu phẩy của f'{value:,}' thành dấu chấm rồi nối ' đ' (số âm ra dạng -50.000 đ); format_date(value: date) -> str, trả về value.strftime('%d/%m/%Y'). Trong src/booking.py: import 2 hàm này từ src.formatting, xóa hàm money (không file nào khác import), thay 2 chỗ strftime và money(total). Giữ import date vì type hint còn dùng. Chạy python -m unittest từ gốc dự án, phải xanh.
  - Kết quả: Đã tạo `src/formatting.py` và chuyển `src/booking.py` sang dùng hàm chung (xóa hàm `money` cũ), cả 5 test đều xanh. Các bước sau import bằng `from src.formatting import format_money, format_date`: `format_money(value: int)` trả về dạng `1.234.000 đ` (đã kèm ` đ`, đừng nối thêm), `format_date(value: date)` trả về dạng `dd/mm/yyyy`. (commit `86a4c73`)
- [x] **Bước 2. Dùng hàm chung trong email.py** (src/email.py)
  - Việc cần làm: Import format_date, format_money từ src.formatting. Trong confirm_email và cancel_email, thay strftime bằng format_date và đoạn định dạng tiền bằng format_money. Vì format_money đã có ' đ', phải đổi '{amount} đ.' thành '{amount}.' trong cả 2 câu, giữ dấu chấm cuối câu. Giữ nguyên nhánh refund == 0. Chạy python -m unittest, phải xanh.
  - Kết quả: Đã chuyển `confirm_email` và `cancel_email` trong `src/email.py` sang dùng `format_date` và `format_money`, câu chữ hiển thị giữ nguyên, cả 5 test đều xanh. Bước 3 import bằng `from src.formatting import format_money, format_date`; nhớ rằng `format_money` đã kèm ` đ`, nên phải bỏ ` đ` viết sẵn trong chuỗi ở `src/hotels.py` nếu có. (commit `2803d55`)
- [x] **Bước 3. Dùng hàm chung trong hotels.py** (src/hotels.py)
  - Việc cần làm: Import format_money từ src.formatting, đổi dòng gán price thành price = format_money(hotel['price']). Giữ nguyên phần '/đêm'. Chạy python -m unittest, phải xanh.
  - Kết quả: Đã chuyển `hotel_line` trong `src/hotels.py` sang dùng `format_money`, giữ nguyên phần `/đêm` và chữ hiển thị, cả 5 test đều xanh. Bước 4 import trong `src/invoice.py` bằng `from src.formatting import format_money, format_date` (chỉ lấy hàm cần dùng); `format_money` đã kèm ` đ`, nên nếu chuỗi cũ có viết sẵn ` đ` thì phải bỏ đi. (commit `9e7e874`)
- [x] **Bước 4. Dùng hàm chung trong invoice.py** (src/invoice.py)
  - Việc cần làm: Import format_date, format_money từ src.formatting. Xóa hàm _vnd, thay cả 3 chỗ gọi bằng format_money, vẫn truyền -discount ở dòng giảm giá. Thay issued.strftime bằng format_date(issued). Chạy python -m unittest, phải xanh.
  - Kết quả: Đã xóa `_vnd` trong `src/invoice.py` và chuyển sang dùng `format_money`, `format_date`, chữ hiển thị giữ nguyên, cả 5 test đều xanh. Bước 5 import trong `src/report.py` bằng `from src.formatting import format_money`; hàm này đã kèm ` đ` và xử lý đúng số âm, nên nếu chuỗi cũ viết sẵn ` đ` thì phải bỏ đi. (commit `8234f7f`)
- [x] **Bước 5. Dùng format_money trong report.py** (src/report.py)
  - Việc cần làm: Import format_money từ src.formatting, thay 2 đoạn định dạng tiền (từng dòng và dòng Tổng), bỏ phần nối ' đ' vì hàm đã có. Giữ nguyên day.isoformat() và comment đi kèm: báo cáo cố ý dùng ngày ISO, không đổi sang format_date. Chạy python -m unittest, phải xanh. Cuối cùng tìm trong src/ các chuỗi strftime và replace(",", "."): chỉ còn trong src/formatting.py.
  - Kết quả: Đã chuyển `revenue_report` trong `src/report.py` sang dùng `format_money` cho từng dòng và dòng Tổng, giữ nguyên ngày ISO cùng comment, cả 5 test đều xanh. Đây là bước cuối: `strftime` và `replace(",", ".")` giờ chỉ còn trong `src/formatting.py`; nếu sau này sửa tiếp, đừng đổi ngày trong báo cáo sang `format_date` vì báo cáo cố ý dùng ngày ISO để sắp xếp được. (commit `25121a1`)

Ký hiệu: `x` xong, `~` đang làm dở, `!` bị kẹt, trống là chưa làm.
