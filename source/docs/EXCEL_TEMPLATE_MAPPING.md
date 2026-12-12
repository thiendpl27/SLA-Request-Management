# Quản lý biểu mẫu Excel

Chỉ Admin có quyền mở System Settings, tải bản gốc đang dùng hoặc đăng ký phiên bản mới. Khi chưa có mẫu thật, bản Portable dùng mẫu DEMO.

1. Mở System Settings → Excel templates. Chọn Download current template ở dòng Purchase Request hoặc Material Request để xem bản đang dùng.
2. Dùng bản sao đã được phép sử dụng, đuôi .xlsx tối đa 20 MB. Giữ tên cột, định dạng, chiều cao hàng, vùng in. Xóa dữ liệu mẫu, ảnh, hình vẽ, công thức, macro, liên kết ngoài và đối tượng nhúng. Vùng từ dòng bắt đầu trở đi phải trống, không gộp ô hoặc chứa chân bảng.
3. Chọn tệp ở đúng dòng và nhấn Inspect. Chọn sheet và dòng tiêu đề trong danh sách do hệ thống đọc từ tệp. Mỗi tiêu đề phải là văn bản trên cùng một dòng. Kiểm tra dòng đầu tiên sẽ điền và cột của từng trường. Cột chưa nhận diện cần chọn thủ công. Xác nhận trong 30 phút bằng Confirm and use template.
4. Phiên bản vừa xác nhận trở thành mặc định trong Daily Export. Mỗi lần xuất dùng bản sao, ghi tuần tự từ dòng đã chọn và tự đánh số. Mẫu cũ và lịch sử xuất vẫn được lưu. Để quay lại mẫu trước, đăng ký lại bản đã tải về.
5. Xuất thử với dữ liệu giả và so sánh trong Excel cả định dạng, ảnh, ngày tháng và trang in. Chưa có tệp gốc công ty để xác minh.

Đơn mua hàng có 11 cột, bao gồm ảnh thiết bị. RFQ Date để trống nếu chưa nhập. Ngày sử dụng định dạng của ô mẫu nếu nhận diện được, mặc định yyyy-mm-dd. Đơn lĩnh liệu có sáu cột. Mã liệu được lưu dưới dạng văn bản. Mục đích sử dụng và ảnh lĩnh liệu tùy chọn chỉ lưu trên hệ thống. Dữ liệu quản lý nội bộ không được ghi thêm vào mẫu.

Tệp đã kiểm tra được lưu trên máy chủ trong excel_templates. Chỉ bản đã xác nhận được dùng để xuất. Tệp bỏ dở sau Inspect có thể còn trên đĩa. Không chỉnh sửa trực tiếp tệp đã đăng ký vì hệ thống kiểm tra SHA-256.
