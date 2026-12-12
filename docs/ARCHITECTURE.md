# Kiến trúc
Trình duyệt gửi HTTP nội bộ hoặc HTTPS qua proxy được duyệt tới một tiến trình Waitress. WhiteNoise chỉ phục vụ staticfiles. Django xử lý phiên, CSRF, ngôn ngữ, bắt buộc đăng nhập và đổi mật khẩu tạm. Các view quản trị kiểm tra role phía máy chủ. Ảnh chỉ đọc bằng ID qua view, file xuất chỉ có Admin tải.

Request dùng formset và transaction. Hệ thống lưu lại các trường độc lập với danh mục. Ảnh được mã hóa lại dưới tên UUID mới, các bản ghi dùng chung file bất biến. Đổi ảnh không ghi đè file cũ. Bản sửa phiếu thay các dòng và ghi lại JSON trước/sau. Request ID không đổi. Thao tác sửa kiểm tra owner, trạng thái, nguồn xuất và version.

Daily Export lấy dòng chưa có ExportRowSource. Admin quyết định nhóm. Máy chủ kiểm tra lại dữ liệu, ký danh sách ID, nhóm, mẫu và người thực hiện. Khi xác nhận trong 15 phút, máy chủ truy vấn lại, ghi workbook vào thư mục UUID và lưu batch, dòng, nguồn, trạng thái và audit trong giao dịch. SQLite IMMEDIATE tuần tự hóa ghi, unique trên item chặn xuất hai lần. Đổi sang PostgreSQL cần rà soát khóa dòng và chạy lại test cạnh tranh.

Các file chỉ nằm trên Host. SQLite Backup API chụp database. File và database không có giao dịch phân tán, cần dừng server để sao lưu đồng bộ. Xem KNOWN_ISSUES.md.
