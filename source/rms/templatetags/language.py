from django import template
from django.utils.translation import get_language

from rms import __version__

register = template.Library()


@register.simple_tag
def app_version():
    return __version__


# English source text | Vietnamese | Simplified Chinese
MESSAGES = """New admin comment|Nhận xét mới từ Admin|新的管理员评论
Admin comments|Nhận xét của Admin|管理员评论
Send comment|Gửi nhận xét|发送评论
Comment sent|Đã gửi nhận xét|评论已发送
Enter a comment of up to 2,000 characters.|Nhập nhận xét tối đa 2.000 ký tự.|请输入不超过 2,000 个字符的评论。
Only the requester can edit this request.|Chỉ người tạo đơn mới có thể chỉnh sửa đơn này.|仅申请人可以修改此申请。
This request is read-only.|Đơn này chỉ được xem.|该申请为只读。
Select pending requests for one Excel file.|Chọn các đơn đang chờ để xuất chung một file Excel.|选择待处理的申请并导出到一个 Excel 文件。
Undo last merge|Hoàn tác lần gộp cuối|撤销上次合并
Merge or clear the selection before exporting.|Gộp hoặc bỏ chọn các dòng trước khi xuất.|请先合并或取消选择再导出。
Select matching rows to sum quantities, or leave them separate.|Chọn các dòng giống nhau để cộng số lượng hoặc để riêng từng dòng.|选择相同的行合计数量，或保留各行。
Invalid selection|Lựa chọn không hợp lệ|选择无效
Unencrypted HTTP. Use test data only.|HTTP chưa mã hóa. Chỉ dùng dữ liệu thử.|HTTP 未加密。请仅使用测试数据。
Choose Purchasing or MRO for each item to export. Leave other items blank.|Chọn Purchasing hoặc MRO cho từng sản phẩm cần xuất. Để trống các sản phẩm khác.|为每个要导出的物品选择 Purchasing 或 MRO。其他物品留空。
Select rows from one destination.|Chỉ chọn các dòng cùng nơi nhận.|请选择相同目的地的行。
My drafts|Bản nháp của tôi|我的草稿
Submitted|Ngày gửi|提交日期
Previous|Trang trước|上一页
Next|Trang sau|下一页
Cancel|Quay lại|返回
Complete without export|Hoàn tất không xuất Excel|不导出并完成
This request has no Excel export. Completing it will remove it from Daily Export.|Đơn chưa xuất Excel. Nếu hoàn tất, đơn sẽ không còn trong danh sách xuất.|此申请尚未导出。完成后将无法再通过每日导出生成文件。
Inactive material. Contact an administrator.|Vật liệu đã ngừng dùng. Liên hệ quản trị viên.|物料已停用，请联系管理员。
Equipment changed. Select it again or upload a new photo.|Đã đổi thiết bị. Hãy chọn lại thiết bị hoặc tải ảnh mới.|设备已更改，请重新选择或上传新图片。
Draft changed. Review the latest version before deleting.|Bản nháp đã thay đổi. Hãy xem lại trước khi xóa.|草稿已更改，请查看最新版本后再删除。
Invalid employee ID or password.|Mã nhân viên hoặc mật khẩu không đúng.|员工编号或密码错误。
Create account|Tạo tài khoản|创建账号
Create and sign in|Tạo tài khoản và đăng nhập|创建账号并登录
The first account will be the administrator on this computer.|Tài khoản đầu tiên sẽ là quản trị viên trên máy này.|首个账号将成为本机管理员。
New accounts have employee access.|Tài khoản mới có quyền nhân viên.|新账号具有普通员工权限。
At least 8 characters. Avoid common passwords and personal details.|Ít nhất 8 ký tự. Tránh mật khẩu phổ biến và thông tin cá nhân.|至少输入 8 个字符。请勿使用常见密码或个人信息。
Host and LAN|Máy chủ và mạng LAN|主机与局域网
This computer|Máy chủ|本机
Share with colleagues|Địa chỉ gửi cho đồng nghiệp|发送给同事的访问地址
LAN is off|LAN đang tắt|局域网访问已关闭
Port|Cổng|端口
Host LAN IPv4|IPv4 LAN của máy chủ|主机局域网 IPv4 地址
Leave IPv4 empty to disable LAN. Restart the app after saving.|Để trống IPv4 để tắt LAN. Sau khi lưu, hãy khởi động lại ứng dụng.|将 IPv4 留空可关闭局域网访问。保存后请重启应用。
IT has approved this address and port. HTTP is unencrypted. Use test data only.|IT đã duyệt địa chỉ và cổng này. HTTP chưa mã hóa. Chỉ dùng dữ liệu thử.|IT 部门已批准此地址和端口。HTTP 传输未加密，仅限使用测试数据。
Save network settings|Lưu cấu hình mạng|保存网络设置
Saved. Stop and reopen SLA_RMS.exe to apply changes.|Đã lưu. Dừng và mở lại SLA_RMS.exe để áp dụng.|已保存。请关闭并重新打开 SLA_RMS.exe 使更改生效。
Enter a private IPv4 address assigned to this host.|Nhập địa chỉ IPv4 nội bộ được cấp cho máy chủ này.|请输入分配给本机的内网 IPv4 地址。
Confirm IT approval before enabling LAN.|Cần xác nhận IT đã duyệt trước khi bật LAN.|启用局域网访问前，请确认已获得 IT 部门批准。
Local port unavailable. LAN is off. Choose another port.|Cổng máy chủ không khả dụng. LAN đang tắt. Hãy chọn cổng khác.|本机端口不可用，局域网访问已关闭。请选择其他端口。
LAN unavailable. Check the host IPv4 and port.|LAN không khả dụng. Kiểm tra IPv4 và cổng máy chủ.|局域网不可用。请检查主机 IPv4 地址和端口。
Dashboard|Tổng quan|概览
WORKSPACE|KHÔNG GIAN LÀM VIỆC|工作区
DATABASES|DANH MỤC|基础资料
ACCOUNT|TÀI KHOẢN|账号
Purchase Request|Yêu cầu mua thiết bị|设备采购申请
Material Request|Yêu cầu lĩnh liệu|领料申请
All Requests|Tất cả yêu cầu|全部申请
My Requests|Yêu cầu của tôi|我的申请
Daily Export|Xuất Excel hằng ngày|每日导出
Export History|Lịch sử xuất|导出记录
No.|STT|序号
File name|Tên file|文件名
Export date and time|Ngày giờ xuất|导出时间
Search by file name|Tìm theo tên file|按文件名搜索
From|Từ|开始时间
To|Đến|结束时间
All time|Mọi thời điểm|全部时间
Before 08:00, choose another time range or All time.|Chưa đến 08:00. Chọn khoảng khác hoặc Mọi thời điểm.|当前还未到 08:00，请选择其他时间范围或全部时间。
The start must be before the end.|Thời điểm bắt đầu phải trước thời điểm kết thúc.|开始时间必须早于结束时间。
Equipment Database|Danh mục thiết bị|设备库
Material Database|Danh mục vật tư|物料库
User Management|Quản lý tài khoản|用户管理
System Settings|Cấu hình hệ thống|系统设置
My Profile|Hồ sơ cá nhân|个人资料
Logout|Đăng xuất|退出登录
Employee ID|Mã nhân viên|员工编号
Password|Mật khẩu|密码
Sign In|Đăng nhập|登录
Review Requests|Kiểm tra yêu cầu|查看申请
New Purchase Request|Tạo yêu cầu mua thiết bị|新建设备采购申请
New Material Request|Tạo yêu cầu lĩnh liệu|新建领料申请
Manage Equipment|Quản lý thiết bị|管理设备
Manage Materials|Quản lý vật tư|管理物料
Manage Users|Quản lý nhân viên|管理用户
Recent Requests|Yêu cầu gần đây|最近申请
View all|Xem tất cả|查看全部
New Request|Yêu cầu mới|新申请
Total Requests|Tổng yêu cầu|申请总数
Draft|Bản nháp|草稿
Pending|Chờ xử lý|待处理
In Progress|Đang xử lý|处理中
Completed|Hoàn thành|已完成
Reject|Từ chối|拒绝
Rejected|Đã từ chối|已拒绝
Reject this material request?|Từ chối yêu cầu vật tư này?|确认拒绝此物料申请吗？
Reject this purchase request?|Từ chối đơn mua hàng này?|确认拒绝此采购申请吗？
Delete|Xóa|删除
Remove this equipment from the catalog?|Xóa thiết bị này khỏi danh mục?|从目录中删除此设备？
Equipment removed|Đã xóa thiết bị khỏi danh mục|设备已从目录中删除
Current Stock|Tồn kho hiện tại|当前库存
Partially Exported|Đã xuất một phần|部分已导出
Complete anyway|Vẫn hoàn tất|仍然完成
Some items have not been exported. Completing this request removes them from Daily Export.|Một số mặt hàng chưa được xuất. Nếu hoàn tất đơn, các mặt hàng này sẽ rời Daily Export.|部分物品尚未导出。完成申请后这些物品将从每日导出中移除。
Not Exported|Chưa xuất|未导出
Exported|Đã xuất|已导出
Exported Today|Đã xuất hôm nay|今日已导出
Total Equipment|Tổng thiết bị|设备总数
Total Materials|Tổng vật tư|物料总数
Request ID|Mã phiếu|申请编号
Request Type|Loại yêu cầu|申请类型
Employee|Nhân viên|员工
Item Summary|Mặt hàng|物品摘要
Items|Số dòng|明细行数
Created|Ngày tạo|创建日期
Updated|Cập nhật|更新时间
Status|Trạng thái|状态
Export|Xuất|导出
No requests found|Không có yêu cầu|暂无申请
Add new|Thêm mới|新增
Search|Tìm kiếm|搜索
Search by|Tìm theo|搜索条件
All fields|Tất cả trường|全部字段
Created by|Người tạo|创建人
Updated by|Người cập nhật|更新人
Image|Hình ảnh|图片
Actions|Thao tác|操作
Created by – Employee ID|Mã nhân viên tạo thiết bị|创建人员工编号
All|Tất cả|全部
Active|Đang dùng|已启用
Inactive|Ngừng dùng|已停用
Full Name|Họ tên|姓名
Full name|Họ tên|姓名
Department|Bộ phận|部门
Team|Nhóm|班组
Role|Vai trò|角色
Last login|Đăng nhập gần nhất|上次登录
Item Name|Tên mặt hàng|品名
Specification|Thông số kỹ thuật|规格
Edit|Sửa|编辑
Use|Sử dụng|使用
No results|Không có kết quả|未找到结果
Change password|Đổi mật khẩu|修改密码
Please replace your temporary password.|Vui lòng đổi mật khẩu tạm thời.|请更换临时密码。
Save|Lưu|保存
Reset|Đặt lại|重置
Delete draft|Xóa bản nháp|删除草稿
Start Processing|Bắt đầu xử lý|开始处理
Mark as Complete|Đánh dấu hoàn thành|标记为已完成
Select for Export|Chọn để xuất|选择导出
Purpose of Use|Mục đích sử dụng|用途
Item|Mặt hàng|物品
Remove|Bỏ dòng|移除
Add New Equipment|Thêm thiết bị|新增设备
Add Material|Thêm vật tư|添加物料
Save Draft|Lưu nháp|保存草稿
Review|Xem lại|核对
Submit Request|Gửi yêu cầu|提交申请
All pending requests|Tất cả đơn chờ xử lý|全部待处理申请
Select pending requests for one Excel file. Each item keeps its own row.|Chọn các đơn chờ xử lý để xuất chung một tệp Excel. Mỗi mặt hàng giữ một dòng riêng.|选择待处理申请，导出到同一个 Excel 文件。每项物品单独占一行。
Today|Hôm nay|今天
Merge Selected|Gộp dòng đã chọn|合并所选项
Unmerge|Bỏ gộp|取消合并
⚠ Possible duplicates|⚠ Có thể trùng|⚠ 可能重复
Group|Nhóm|分组
Quantity|Số lượng|数量
Template version|Phiên bản mẫu|模板版本
Register template|Đăng ký mẫu|注册模板
Excel Preview|Xem trước Excel|Excel 预览
Sources|Nguồn|来源
Export Excel|Xuất Excel|导出 Excel
Download|Tải xuống|下载
Excel templates|Biểu mẫu Excel|Excel 模板
Confirm mapping|Xác nhận ánh xạ|确认映射
Inspect|Kiểm tra|检查
Category|Phân loại|类别
Brand|Hãng|品牌
Unit|Đơn vị|单位
Reference Image|Ảnh tham khảo|参考图片
Remarks|Ghi chú|备注
Material Name|Tên liệu|物料名称
Image (optional)|Ảnh (không bắt buộc)|图片（选填）
Required on submission|Bắt buộc khi gửi|提交时必填
An equipment photo is required to submit.|Cần có ảnh thiết bị để gửi đơn.|提交申请时必须提供设备图片。
Material Number|Mã liệu|物料编号
RFQ Date|Ngày hỏi giá|询价日期
Item No.|STT|序号
Specification (including material)|Thông số kỹ thuật (bao gồm chất liệu)|规格描述（包含材质）
Reference Image / Drawing|Ảnh tham khảo / Bản vẽ|参考图片/图纸
Required Quantity|Số lượng yêu cầu|需求数量
Temporary password|Mật khẩu tạm thời|临时密码
Kind|Loại|类型
Since|Từ ngày|起始日期
Until|Đến ngày|截止日期
Request submitted|Đã gửi yêu cầu|申请已提交
Draft saved|Đã lưu nháp|草稿已保存
Saved|Đã lưu|已保存
Add at least one item.|Vui lòng thêm mặt hàng.|请至少添加一项物品。
Similar equipment found. Check the catalog.|Có thiết bị tương tự. Hãy kiểm tra danh mục.|发现相似设备，请检查设备库。
ID, name, number, model|Mã, tên, mã liệu, model|编号、名称、物料编号或型号
Search Equipment Database|Tìm trong danh mục thiết bị|搜索设备库
Enter item name|Nhập tên thiết bị|输入品名
SLA Request Management System|Hệ thống quản lý yêu cầu SLA|SLA 申请管理系统
ADMIN|Quản trị viên|管理员
USER|Nhân viên|员工
Admin|Quản trị viên|管理员
User|Nhân viên|员工
Model|Model|型号
Product Model|Model sản phẩm|产品型号
rows|dòng|行
Back|Quay lại|返回
Choose Excel file|Chọn tệp Excel|选择 Excel 文件
Download current template|Tải mẫu hiện tại|下载当前模板
First data row|Dòng bắt đầu điền dữ liệu|数据起始行
Header row|Dòng tiêu đề|标题行
Sheet|Trang tính|工作表
Use a blank .xlsx template without data, formulas, drawings, macros or footers (max 20 MB).|Dùng mẫu .xlsx trống, không chứa dữ liệu, công thức, hình vẽ, macro hoặc chân bảng (tối đa 20 MB).|请使用无数据、公式、绘图、宏或表尾的空白 .xlsx 模板（最大 20 MB）。
Check column assignments and the first empty row.|Kiểm tra các cột và dòng trống đầu tiên.|请检查列对应关系和首个空白行。
Please choose the file again.|Vui lòng chọn lại tệp.|请重新选择文件。
Confirm and use template|Xác nhận dùng mẫu|确认使用模板
Mapping JSON|Ánh xạ JSON|JSON 映射
Version|Phiên bản|版本
Use a reviewed file in excel_templates/.|Dùng tệp đã kiểm tra trong excel_templates/.|请使用 excel_templates/ 中已审核的文件。
Keep at least one active admin.|Phải giữ ít nhất một quản trị viên đang hoạt động.|请保留至少一个有效的管理员账号。
Required|Bắt buộc|必填
Quantity must be positive.|Số lượng phải lớn hơn 0.|数量必须大于零。
Equipment already exists|Thiết bị đã tồn tại|设备已存在
Equipment unavailable|Thiết bị không khả dụng|设备不可用
Employee ID already exists.|Mã nhân viên đã tồn tại.|员工编号已存在。
Too many attempts. Try again in 5 minutes.|Quá nhiều lần thử. Vui lòng thử lại sau 5 phút.|尝试次数过多，请在 5 分钟后重试。
Use JPEG or PNG up to 5 MB and 12 MP.|Dùng ảnh JPEG hoặc PNG tối đa 5 MB và 12 MP.|请使用不超过 5 MB 和 1200 万像素的 JPEG 或 PNG 图片。
New material|Vật tư mới|新物料
Similar equipment found. Check the catalog.|Có thiết bị tương tự. Hãy kiểm tra danh mục.|发现类似设备，请核对设备库。
Lookup unavailable|Không thể tra cứu|暂时无法查询
Select at least two ungrouped items|Chọn ít nhất hai mặt hàng chưa gộp|请至少选择两项未合并的物品
Different units or specifications|Khác đơn vị hoặc thông số|单位或规格不同
Delete draft?|Xóa bản nháp?|删除草稿？
Show or hide password|Hiện hoặc ẩn mật khẩu|显示或隐藏密码
Appearance|Giao diện|外观
Light Mode|Chế độ sáng|浅色模式
Dark Mode|Chế độ tối|深色模式
Language|Ngôn ngữ|语言
Select all|Chọn tất cả|全选"""
TRANSLATIONS = {"vi": {}, "zh-hans": {}}
for line in MESSAGES.splitlines():
    key, vi, zh = line.split("|")
    TRANSLATIONS["vi"][key] = vi
    TRANSLATIONS["zh-hans"][key] = zh


@register.filter
def tr(value):
    return TRANSLATIONS.get(get_language(), {}).get(str(value), value)
