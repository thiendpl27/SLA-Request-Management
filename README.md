# SLA Request Management System · V1.0

SLA RMS giúp nhân viên lập đơn mua thiết bị, lĩnh vật tư và theo dõi tiến độ xử lý. Mỗi đơn có thể gồm nhiều mặt hàng cùng loại. Bạn có thể dùng lại thông tin đã lưu và điều chỉnh thông số cho từng lần yêu cầu.

## Chạy thử trên máy cá nhân

1. [Tải SLA RMS cho Windows x64](https://github.com/thiendpl27/SLA-Request-Management/raw/refs/heads/main/downloads/SLA_RMS_Portable_x64.zip) và giải nén toàn bộ tệp ZIP vào một thư mục riêng.
2. Mở **SLA_RMS.exe**. Nếu trình duyệt chưa mở, dùng Edge hoặc Chrome truy cập [http://127.0.0.1:2707/](http://127.0.0.1:2707/). Nếu cổng này đang bận, xem địa chỉ mới nhất trong `logs/launcher.log`.
3. Lần đầu sử dụng, chọn **Create account** và nhập mã nhân viên, họ tên, mật khẩu. Tài khoản đầu tiên có quyền Admin. Nếu đã có tài khoản, chọn **Sign In**.
4. Đóng trình duyệt vẫn để ứng dụng chạy nền. Mở **Stop_SLA_RMS.exe** để dừng hoàn toàn.

> Bản dùng thử sử dụng HTTP chưa mã hóa. Chỉ dùng tài khoản và dữ liệu thử nghiệm.

## Chọn đúng loại đơn

| Bạn cần làm gì? | Chọn trên Dashboard |
| --- | --- |
| Mua thiết bị như quạt, chuột hoặc tủ đựng dụng cụ | **New Purchase Request** |
| Lĩnh vật tư như FPC, dây cáp hoặc đầu nối | **New Material Request** |
| Tìm lại đơn đã lưu hoặc kiểm tra tiến độ | **My Requests** trên thanh bên |

## Mua thiết bị · Purchase Request

1. Trong **Search Equipment Database**, nhập một phần **Item Name**. Ví dụ, gõ `ca` để tìm *Storage Cabinet*. Ô này chỉ gợi ý theo tên. Nếu bạn chỉ biết model, hãy tra tại **Equipment Database** rồi chọn **Use**.
2. Chọn thiết bị để điền sẵn thông tin. Nếu chưa có trong danh mục, nhập trực tiếp vào dòng hiện tại. Điền nhóm thiết bị (**Category**), tên (**Item Name**), thông số (**Specification**) và đơn vị (**Unit**). Có thể ghi **N/A** khi không có Model hoặc Brand.
3. Kiểm tra **Reference Image / Drawing**. Mỗi thiết bị **phải có ảnh khi gửi**. Dùng ảnh đã lưu hoặc chọn ảnh JPEG/PNG tối đa 5 MB và 12 megapixel.
4. Nhập trực tiếp số lượng lớn hơn 0 vào **Required Quantity**. Ghi mục đích tại **Purpose of Use** và ghi chú thêm tại **Remarks** nếu cần.
5. **RFQ Date** mặc định là hôm nay theo giờ Việt Nam. Chọn lại nếu ngày hỏi giá khác ngày lập đơn.
6. Chọn **Add New Equipment** để thêm thiết bị tiếp theo vào cùng đơn. Dùng **Remove** để bỏ một dòng trước khi gửi.

Khi Model và Brand trùng nhau, hệ thống dùng lại mã thiết bị. Nếu thiếu Model hoặc Brand, hệ thống đối chiếu thêm tên khi bạn nhập mới. Thay đổi ảnh hoặc thông số trên đơn chỉ áp dụng cho đơn đó. Danh mục gốc và các đơn trước vẫn giữ thông tin cũ.

## Lĩnh vật tư · Material Request

1. Nhập đầy đủ **Material Number**, kể cả các số 0 ở đầu. Ví dụ, mã `00123` khác mã `123`.
2. Nếu mã đã có, kiểm tra tên, model và thông số được điền sẵn. Với mã mới, nhập **Material Name**, **Model** hoặc **N/A** và **Specification**.
3. Điền **Quantity** lớn hơn 0 và **Purpose of Use** cho từng vật tư. Ảnh là tùy chọn.
4. Chọn **Add Material** để thêm vật tư vào cùng đơn.

Thiết bị và mã liệu mới được lưu vào danh mục khi gửi đơn thành công. Lưu nháp chưa tạo mục mới trong danh mục.

## Lưu, gửi và theo dõi đơn

- **Save Draft** lưu đơn đang nhập. Để tiếp tục, mở **My Requests**, chọn **Draft**, mở mã đơn rồi bấm **Edit**. Nút đỏ **Delete draft** yêu cầu xác nhận trước khi xóa.
- **Review** cho phép kiểm tra các dòng. Chọn **Edit** để sửa hoặc **Submit Request** để gửi. Sau khi gửi, bạn có thể tìm lại đơn bằng mã như `PR-00001`.
- **Dashboard** hiển thị số đơn theo trạng thái và danh sách gần đây. Bấm vào thẻ trạng thái để mở danh sách tương ứng.
- **My Requests** chỉ hiển thị đơn của bạn. Tìm theo mã đơn, tên mặt hàng, mã liệu hoặc model. Có thể lọc theo loại đơn, trạng thái và ngày. **Nếu thiếu đơn cũ, chọn All time** hoặc mở rộng khoảng ngày vì trang mặc định lọc hôm nay.

| Trạng thái | Ý nghĩa và thao tác của bạn |
| --- | --- |
| **Draft** | Bản nháp. Có thể sửa, xóa hoặc gửi. |
| **Pending** | Đã gửi, đang chờ xử lý. Có thể sửa nếu Admin chưa bắt đầu xử lý và chưa xuất Excel. |
| **In Progress** | Đang xử lý. Bạn có thể xem chi tiết. |
| **Completed** | Admin đã xác nhận hoàn tất. |
| **Rejected** | Admin đã từ chối đơn mua. Liên hệ Admin kèm mã đơn nếu cần biết thêm. |

Bạn không thể xóa hoặc hủy đơn đã gửi. Nếu trạng thái thay đổi trong lúc bạn đang sửa, hãy tải lại trang để xem thông tin mới nhất.

## Tra cứu và tài khoản

- **Equipment Database** hỗ trợ tìm theo tên thiết bị, model hoặc mã nhân viên tạo bản ghi. Xem ảnh, hãng và thông số trước khi chọn **Use**.
- **Material Database** giúp tra mã liệu và kiểm tra thông số trước khi lập đơn. Bấm ảnh ở cột **Image** sau **Specification** để xem ảnh lớn.
- **My Profile** cho phép đổi mật khẩu. Chọn **Logout** khi dùng xong trên máy dùng chung.
- Ở đầu trang, chọn English, 简体中文 hoặc Tiếng Việt. Biểu tượng mặt trời và mặt trăng dùng để chuyển giao diện sáng hoặc tối.

## Chức năng của Admin

- **All Requests** — Mở đơn để xem từng mặt hàng. Chọn **Mark as Complete** khi đã xử lý xong. Với đơn mua đang Pending hoặc In Progress, có thể chọn **Reject** và xác nhận. Tệp Excel đã xuất trước đó vẫn được giữ nguyên.
- **Daily Export** — Chọn loại đơn và khoảng ngày. Chọn **All pending requests** để tìm cả đơn chờ từ ngày trước. Đánh dấu các đơn cùng loại rồi chọn **Excel Preview**. Mỗi mặt hàng giữ một dòng riêng trong cùng tệp. Xuất thành công sẽ chuyển đơn Pending sang In Progress. Nếu cần Excel, hãy xuất trước khi đánh dấu hoàn tất.
- **Export History** — Tìm theo tên tệp hoặc khoảng thời gian và bấm tên tệp để tải lại. Mở rộng khoảng giờ nếu cần tìm lần xuất trước 8 giờ sáng.
- **System Settings** — Tải mẫu hiện tại bằng **Download current template**. Để thay mẫu, chọn tệp Excel trống, bấm **Inspect**, kiểm tra trang tính và các cột rồi chọn **Confirm and use template**. Daily Export tự dùng mẫu đang áp dụng cho loại đơn đã chọn.
- **Material Database** — Khi thêm hoặc sửa vật tư, Admin có thể chọn ảnh JPEG hoặc PNG ở ô **Image** rồi bấm **Save**. Ảnh không bắt buộc, tối đa 5 MB và 12 megapixel.
- **User Management** — Tạo tài khoản, phân quyền, đặt lại mật khẩu hoặc vô hiệu hóa tài khoản. Admin cũng có thể cập nhật và vô hiệu hóa thiết bị, vật tư trong hai danh mục.

## Dữ liệu và cập nhật

Ứng dụng lưu tài khoản và đơn trong thư mục `data`, ảnh trong `media`, mẫu Excel trong `excel_templates` và các tệp đã xuất trong `exported_files` trên máy của bạn.

Trước khi cập nhật, hãy dừng ứng dụng và sao lưu toàn bộ thư mục cũ. Giải nén bản mới vào thư mục riêng. Trước lần mở đầu tiên, sao chép bốn thư mục dữ liệu trên và tệp `.env` nếu có từ cùng bản sao lưu. Nếu chỉ dùng trên máy cá nhân, bỏ qua tệp cấu hình mạng cũ `data/network.json` khi sao chép.
