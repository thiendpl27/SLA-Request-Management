# Quyết định và thông tin thiếu
Một app Django chia module theo nghiệp vụ, SQLite IMMEDIATE tuần tự hóa ghi. Employee ID dùng username. Giờ Việt Nam. RFQ nhập tùy chọn, chờ xác nhận quy trình. Mã liệu phân biệt hoa thường. Số lượng tối đa ba chữ số thập phân.
Cần hai file XLSX thật, mapping được duyệt và xác nhận các trường bổ sung. Cần IT xác nhận Windows x64, IP, DNS, cổng, TLS, vùng lưu, quyền truy cập và lịch giữ backup. Chưa xác định quyền hủy của Admin nên không triển khai.

WhiteNoise phục vụ static với Waitress. python-dotenv nạp cấu hình riêng. defusedxml hỗ trợ đọc XML từ XLSX. Cookie ngôn ngữ dùng Django LocaleMiddleware, mặc định en và có thể theo ngôn ngữ trình duyệt. Ảnh được chuẩn hóa JPEG, giữ tên bất biến. Vai trò ADMIN dùng quyền ứng dụng kể cả quản trị đầu do createsuperuser tạo. Không bật Django Admin để tránh đường xóa dữ liệu khác.

Chưa có xác nhận cho đơn vị quy đổi, nên chỉ cộng dòng có trường xuất giống nhau. Bộ lọc danh sách theo ngày tạo, Daily Export theo ngày gửi. Exported Today tính số phiếu có ít nhất một dòng xuất hôm nay. Ảnh thiết bị tối đa 5 MiB, 12 MP và được thu về tối đa 2000 px mỗi chiều. Chưa có chính sách lưu trữ nên giữ toàn bộ ảnh cũ và backup.
