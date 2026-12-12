# SLA Request Management System · Windows x64

**[Tải SLA_RMS_Portable_x64.zip (28.1 MB)](https://github.com/thiendpl27/SLA-Request-Management/raw/refs/heads/main/downloads/SLA_RMS_Portable_x64.zip)**

Đăng nhập GitHub để tải. Nếu cần, mở [tệp ZIP](downloads/SLA_RMS_Portable_x64.zip) và chọn **Download raw file**.

## Chạy trên máy Host

1. Giải nén toàn bộ gói Portable vào thư mục riêng có quyền ghi. Giữ nguyên thư mục `_internal` bên cạnh EXE.
2. Mở **SLA_RMS.exe**. Giữ cửa sổ máy chủ mở. Nếu trình duyệt chưa mở, dùng địa chỉ in trên cửa sổ.
3. Chọn **Create account** và nhập mã nhân viên, họ tên, mật khẩu tối thiểu 8 ký tự. Tài khoản đầu tiên là Admin, các tài khoản sau là User. Sau khi tạo, ứng dụng tự đăng nhập.
4. Chọn **Sign In** nếu đã có tài khoản. Dừng máy chủ bằng Ctrl+C.

## Nếu đã dùng bản cũ

Dừng ứng dụng và sao lưu toàn bộ thư mục cũ. Giải nén bản mới ở nơi khác. **Trước khi mở EXE mới**, sao chép nguyên các thư mục `data`, `media`, `excel_templates`, `exported_files` và file `.env` nếu có từ bản cũ sang bản mới. Mở EXE để chuyển tài khoản và đăng nhập bằng mật khẩu cũ.

Dữ liệu cục bộ nằm trong `data`. Hai file `admin_account.sqlite3` và `user_account.sqlite3` chứa thông tin tài khoản và mật khẩu băm. Luôn giữ cùng `rms.sqlite3` và `secret`. Xem HUONG_DAN.txt trong ZIP để sao lưu và khôi phục.

Bản DEMO chỉ chạy trên localhost, dùng HTTP và mẫu Excel thử. EXE chưa ký số. Đã kiểm tra qua Wine và Chromium, chưa nghiệm thu Windows thật. Chỉ dùng dữ liệu thử và giới hạn người được sử dụng máy Host.

SHA-256 của gói Portable

`6c31570997796eba9f23d644d09baee680bffd70e9d9d9292181434c52fc5b40`
