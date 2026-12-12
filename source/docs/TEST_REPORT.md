# Kết quả ngày 12/12/2026
Linux x86_64, Python 3.12.14, Django 5.2.20, SQLite, OpenPyXL 3.1.5. Chỉ dùng dữ liệu tổng hợp.

| Kiểm tra đã chạy | Kết quả |
|---|---|
| migrate trên database trống, check, makemigrations --check --dry-run | Đạt, không thiếu migration |
| python manage.py test --noinput -v 2 | 25/25 đạt, lần cuối 5,095 giây |
| 4 TransactionTestCase dùng hai luồng và kết nối SQLite riêng | Đạt cho gửi lặp, trùng mã, sửa lúc bắt đầu xử lý, hai Admin xuất cùng dòng |
| Kiểm tra truy cập, mật khẩu tạm, quản trị cuối, CSRF, giới hạn đăng nhập, phân quyền đối tượng | Đạt trong bộ test |
| Nháp, phiếu nhiều dòng, trạng thái, ảnh riêng tư và snapshot | Đạt trong bộ test |
| DEMO XLSX đọc lại, chuỗi công thức dạng text, mã 001, số lượng, ảnh, RFQ trống, preview, gộp một phần, bỏ gộp ở service, từ chối khác đơn vị, lỗi ghi, lịch sử, tải lại | Đạt trong bộ test |
| Backup SQLite, khôi phục vào thư mục sạch, kiểm checksum, từ chối ghi đè và phát hiện file hỏng | Đạt trong bộ test |
| pip check và pip install --dry-run --ignore-installed --no-index --only-binary=:all: --platform win_amd64 --find-links wheelhouse -r requirements.txt | Đạt, phân giải 11 gói |
| python3 scripts/browser_smoke.py | Đạt trên Chromium headless, Waitress 127.0.0.1, database mới và Playwright chặn yêu cầu trang ngoài origin. Đăng nhập hai vai trò, đổi EN/VI, tra cứu MR và PR, thêm/bỏ dòng, gửi MR, lưu nháp PR, preview, xuất, mở lịch sử, menu ở 390 px |
| check --deploy mặc định | 4 cảnh báo W004, W008, W012, W016 liên quan HSTS, chuyển HTTPS và cookie bảo mật |

Kịch bản browser_smoke.py dùng Python kiểm thử riêng có Playwright và Chromium, chạy từ thư mục gốc dự án với venv ứng dụng đã tạo. Có thể đặt CHROMIUM_BIN. Đây là công cụ kiểm thử bổ sung, không chạy khi vận hành.

Chưa chạy file .bat trên Windows, chưa thử mất Internet vật lý, LAN, Edge, TLS với proxy IT, tải lớn hoặc so sánh biểu mẫu thật. Không suy ra những kết quả này từ kiểm thử Linux.

## 2026-12-12 • Biểu mẫu và ngôn ngữ

46/46 kiểm thử Django đạt. Kiểm tra chặn User tải và thay mẫu, giữ mẫu cũ, đổi thứ tự cột, chèn ảnh, bảo toàn mã liệu và ngày hỏi giá trống. Chromium đã thử đổi ngôn ngữ, tải và thay mẫu lĩnh liệu, gửi và xuất đơn. Gói Windows x64 chạy thử qua Wine với Chromium, thử đăng nhập, tạo tài khoản, ba ngôn ngữ, bảng mua hàng, tải và đăng ký lại cả hai mẫu DEMO. Chưa kiểm chứng trực tiếp với Windows, LAN công ty hoặc workbook gốc.
