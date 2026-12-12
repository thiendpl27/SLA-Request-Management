from django import template
from django.utils.translation import get_language

register = template.Library()
VI = dict(
    line.split("|")
    for line in """Invalid employee ID or password.|Mã nhân viên hoặc mật khẩu không đúng.
Dashboard|Tổng quan
WORKSPACE|KHÔNG GIAN LÀM VIỆC
DATABASES|DANH MỤC
ACCOUNT|TÀI KHOẢN
Purchase Request|Yêu cầu mua thiết bị
Material Requisition|Yêu cầu lĩnh liệu
All Requests|Tất cả yêu cầu
My Requests|Yêu cầu của tôi
Daily Export|Xuất Excel hằng ngày
Export History|Lịch sử xuất
Equipment Database|Danh mục thiết bị
Material Database|Danh mục vật tư
User Management|Quản lý tài khoản
System Settings|Cấu hình hệ thống
My Profile|Hồ sơ cá nhân
Logout|Đăng xuất
Employee ID|Mã nhân viên
Password|Mật khẩu
Sign In|Đăng nhập
Review Requests|Kiểm tra yêu cầu
New Purchase Request|Tạo yêu cầu mua thiết bị
New Material Requisition|Tạo yêu cầu lĩnh liệu
Manage Equipment|Quản lý thiết bị
Manage Materials|Quản lý vật tư
Manage Users|Quản lý nhân viên
Recent Requests|Yêu cầu gần đây
View all|Xem tất cả
New Requests Today|Yêu cầu mới hôm nay
Total Requests|Tổng yêu cầu
Draft|Bản nháp
Pending|Chờ xử lý
In Progress|Đang xử lý
Completed|Hoàn thành
Not Exported|Chưa xuất
Exported|Đã xuất
Exported Today|Đã xuất hôm nay
Total Equipment|Tổng thiết bị
Total Materials|Tổng vật tư
Request ID|Mã phiếu
Request Type|Loại yêu cầu
Employee|Nhân viên
Item Summary|Mặt hàng
Items|Số dòng
Created|Ngày tạo
Updated|Cập nhật
Status|Trạng thái
Export|Xuất
No requests found|Không có yêu cầu
Add new|Thêm mới
Search|Tìm kiếm
All|Tất cả
Active|Đang dùng
Inactive|Ngừng dùng
Full Name|Họ tên
Full name|Họ tên
Department|Bộ phận
Team|Nhóm
Role|Vai trò
Last login|Đăng nhập gần nhất
Item Name|Tên mặt hàng
Specification|Thông số kỹ thuật
Edit|Sửa
Use|Sử dụng
No results|Không có kết quả
Change password|Đổi mật khẩu
Please replace your temporary password.|Vui lòng đổi mật khẩu tạm thời.
Save|Lưu
Reset|Đặt lại
Delete draft|Xóa bản nháp
Start Processing|Bắt đầu xử lý
Mark as Completed|Đánh dấu hoàn thành
Select for Export|Chọn để xuất
Purpose of Use|Mục đích sử dụng
Item|Mặt hàng
Remove|Bỏ dòng
Add New Equipment|Thêm thiết bị
Add Material|Thêm vật tư
Save Draft|Lưu nháp
Review|Xem lại
Submit Request|Gửi yêu cầu
All unexported|Tất cả chưa xuất
Today|Hôm nay
Merge Selected|Gộp dòng đã chọn
Unmerge|Bỏ gộp
⚠ Possible duplicates|⚠ Có thể trùng
Group|Nhóm
Quantity|Số lượng
Template version|Phiên bản mẫu
Register template|Đăng ký mẫu
Excel Preview|Xem trước Excel
Sources|Nguồn
Export Excel|Xuất Excel
Download|Tải xuống
Excel templates|Biểu mẫu Excel
Confirm mapping|Xác nhận ánh xạ
Inspect|Kiểm tra
Category|Phân loại
Brand|Hãng
Unit|Đơn vị
Reference Image|Ảnh tham khảo
Remarks|Ghi chú
Material Number|Mã liệu
RFQ Date|Ngày RFQ
Temporary password|Mật khẩu tạm thời
Kind|Loại
Since|Từ ngày
Until|Đến ngày
Request submitted|Đã gửi yêu cầu
Draft saved|Đã lưu nháp
Saved|Đã lưu
Add at least one item.|Vui lòng thêm mặt hàng.
Similar equipment found. Check the catalog.|Có thiết bị tương tự. Hãy kiểm tra danh mục.
ID, name, number, model|Mã, tên, mã liệu, model
Search equipment by ID, name, model, brand or specification|Tìm theo mã, tên, model, hãng hoặc thông số""".splitlines()
)


@register.filter
def tr(value):
    return VI.get(str(value), value) if get_language() == "vi" else value
