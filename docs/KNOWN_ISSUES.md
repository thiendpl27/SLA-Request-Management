# Giới hạn
- Chưa có Excel công ty. Chỉ xác minh cấu trúc DEMO. Xem EXCEL_TEMPLATE_MAPPING.md trước khi đăng ký mẫu. Mỗi lần xuất một loại. Dòng có bất kỳ trường xuất khác nhau phải tách riêng.
- Chưa thử Windows, quyền NTFS, firewall, proxy, LAN, máy trạm thực tế hoặc cài offline vật lý. HTTP mặc định chỉ dùng thử. Cảnh báo bảo mật nêu trong TEST_REPORT.md.
- SQLite phù hợp nhóm nhỏ. Ghi workbook lớn trong transaction có thể gây chờ. Chưa phân trang danh sách. Form hỗ trợ 100 dòng, tổng body Waitress 32 MiB. Tìm không phân biệt hoa thường đối với Unicode phụ thuộc SQLite. Giới hạn đăng nhập theo IP trong bộ nhớ một tiến trình, khởi động lại sẽ mất.
- DB không rollback hệ thống file. Mất điện, lỗi ghi hoặc rollback có thể để file dở dang không liên kết. Không tự dọn file hoặc backup. Kiểm tra lịch sử trước xử lý thủ công.
- Giao diện chính có EN/VI. Một số lỗi kỹ thuật, hộp thoại JavaScript, nhãn cấu hình và chi tiết lịch sử còn tiếng Anh. Danh tính người yêu cầu hiển thị theo hồ sơ hiện tại. Snapshot cố định nội dung dòng và ảnh.
- Chưa tag v1.0.0. Cần hoàn thành checklist trên máy đích.
