# SLA Request Management System · Windows x64

**[Tải SLA_RMS_Portable_x64.zip (28.2 MB)](https://github.com/thiendpl27/SLA-Request-Management/raw/refs/heads/main/downloads/SLA_RMS_Portable_x64.zip)**

Đăng nhập GitHub để tải. Nếu cần, mở [tệp ZIP](downloads/SLA_RMS_Portable_x64.zip) và chọn **Download raw file**.

## Giao diện và yêu cầu

- Chọn ☀️ để dùng Light Mode (Ice Blue, Ocean, Aqua Green) hoặc 🌙 để dùng Dark Mode (Egyptian Blue, Stone Blue, Scarlet Red). Mặc định là Light Mode. Trình duyệt ghi nhớ lựa chọn theo địa chỉ truy cập.
- Chọn English, 简体中文 hoặc Tiếng Việt ở góc trên.
- Purchase Request cần ảnh cho từng thiết bị khi gửi. Có thể dùng ảnh danh mục hoặc lưu nháp khi chưa có ảnh. Material Request cần mục đích sử dụng, ảnh tùy chọn. Các ô nhập liệu của Material Request cao 64 px và tự xếp thành ba, hai hoặc một cột theo độ rộng màn hình.
- All Requests hiển thị danh sách rút gọn. Export History cho phép tìm theo tên tệp hoặc thời gian và bấm tên để tải lại.

## Biểu mẫu Excel

Admin vào **System Settings → Excel templates** để tải mẫu hiện tại hoặc chọn tệp .xlsx trống tối đa 20 MB. Nhấn **Inspect**, kiểm tra sheet, dòng bắt đầu và từng cột trước khi xác nhận. Không dùng mẫu có công thức, hình vẽ, macro, liên kết ngoài hoặc dữ liệu mẫu. Hai mẫu đi kèm là DEMO, chưa xác minh với tệp gốc của công ty.

## Chạy trên máy Host

1. Giải nén toàn bộ gói Portable vào thư mục riêng có quyền ghi. Giữ nguyên thư mục `_internal` bên cạnh EXE.
2. Mở **SLA_RMS.exe**. Giữ cửa sổ máy chủ mở. Nếu trình duyệt chưa mở, dùng địa chỉ in trên cửa sổ.
3. Chọn **Create account** và nhập mã nhân viên, họ tên, mật khẩu tối thiểu 8 ký tự. Tài khoản đầu tiên là Admin, các tài khoản sau là User. Sau khi tạo, ứng dụng tự đăng nhập.
4. Chọn **Sign In** nếu đã có tài khoản. Dừng máy chủ bằng Ctrl+C.

## Nếu đã dùng bản cũ

Dừng ứng dụng và sao lưu toàn bộ thư mục cũ. Giải nén bản mới ở nơi khác. **Trước khi mở EXE mới**, sao chép nguyên các thư mục `data`, `media`, `excel_templates`, `exported_files` và file `.env` nếu có từ bản cũ sang bản mới. Mở EXE để chuyển tài khoản và đăng nhập bằng mật khẩu cũ.

Dữ liệu cục bộ nằm trong `data`. Hai file `admin_account.sqlite3` và `user_account.sqlite3` chứa thông tin tài khoản và mật khẩu băm. Luôn giữ cùng `rms.sqlite3` và `secret`. Xem HUONG_DAN.txt trong ZIP để sao lưu và khôi phục.

## Tìm thiết bị

Trong Equipment Database, chọn Item Name hoặc Model rồi nhập một phần tên hoặc model. Chọn Created by – Employee ID và nhập đầy đủ mã nhân viên, kể cả số 0 ở đầu. Bấm tên trong cột Created by để lọc nhanh theo người tạo. Bảng có 14 cột riêng. Cột Image nằm ngay sau Specification. Bấm ảnh để xem lớn hoặc cuộn ngang để xem thêm cột trên màn hình nhỏ. Reset xóa bộ lọc.

## Dashboard Admin

Chọn **New Request**, **In Progress** hoặc **Completed** để mở danh sách theo trạng thái, gồm cả các ngày trước. Cột nhân viên chỉ hiển thị họ tên. Vẫn có thể tìm theo mã nhân viên.

Khi mở danh sách từ menu hoặc vào Daily Export, ngày bắt đầu và kết thúc mặc định là hôm nay theo giờ Việt Nam. Để xem lại phiếu cũ, chọn **All time** hoặc **All unexported**. Lịch sử xuất mặc định từ 08:00 đến hiện tại.

## Chia sẻ trong mạng LAN

1. Trên máy Host mở SLA_RMS.exe và đăng nhập Admin qua http://127.0.0.1:8765/ hoặc địa chỉ hiện trong cửa sổ nếu cổng bận.
2. Mở System Settings → Host and LAN (Cấu hình hệ thống → Máy chủ và mạng LAN). Chọn cổng TCP được IT duyệt, mặc định 8765.
3. Trong Host LAN IPv4 chọn hoặc nhập IPv4 được cấp cho máy Host. Có thể xem dòng IPv4 Address của Ethernet hoặc Wi-Fi đang dùng bằng ipconfig. Tránh chọn IP VPN hay card ảo. Không nhập 127.0.0.1 hay IP máy người dùng.
4. Chỉ khi IT đã cho phép, đánh dấu xác nhận và chọn Save network settings. Dừng EXE bằng Ctrl+C rồi mở lại. Dùng địa chỉ hiện ở dòng LAN hoặc Share with colleagues để gửi đồng nghiệp. Ví dụ http://192.168.1.25:8765/ nếu máy Host có IPv4 192.168.1.25. Không gửi địa chỉ localhost.
5. Admin tạo tài khoản thử cho đồng nghiệp trong User Management. Máy LAN chỉ có chức năng đăng nhập trên trang đầu. Giữ Host bật và EXE chạy. Nếu máy khách không truy cập được, kiểm tra IP, cổng và nhờ IT kiểm tra quyền kết nối, không tắt firewall.
6. Muốn tắt LAN, xóa IPv4, lưu và khởi động lại. Nếu IP thay đổi hoặc cổng bận, dùng liên kết local in trên cửa sổ, kiểm tra lại cấu hình. LAN chỉ bật trên IP và cổng đã chọn.

Đây là bản DEMO HTTP chưa mã hóa, chỉ dùng tài khoản và dữ liệu thử. Không mở ra Internet. Firewall và phân quyền mạng do IT quản lý. Khi chuyển sang máy khác, không sao chép data/network.json để tránh dùng lại cấu hình mạng cũ.

EXE chưa ký số, đã kiểm tra qua Wine và Chromium. Chưa nghiệm thu trên Windows và LAN công ty.

SHA-256 của gói Portable

`270acf9c40c8ff365932a6db301f5450049332cd01c91932ab2b1078ed146af3`
