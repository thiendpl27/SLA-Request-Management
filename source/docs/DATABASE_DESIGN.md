# Schema
```mermaid
erDiagram
 User ||--o{ Request : owns
 User ||--o{ AuditLog : acts
 User ||--o{ Equipment : creates
 User ||--o{ Material : creates
 Request ||--o{ Item : contains
 Equipment o|--o{ Item : origin
 Material o|--o{ Item : origin
 ExcelTemplate ||--o{ ExportBatch : formats
 User ||--o{ ExportBatch : exports
 ExportBatch ||--|{ ExportRow : contains
 ExportRow ||--|{ ExportRowSource : traces
 Item ||--o| ExportRowSource : once
```
Khóa chính số tự tăng. Request.token UUID duy nhất chống gửi lặp, version chống ghi cũ. Item chứa bản sao trường danh mục và đường dẫn ảnh bất biến. Material.number duy nhất. Item có nguồn xuất khi đã xuất. Phiếu xuất đủ khi mọi dòng có nguồn. AuditLog lưu JSON trước/sau. Chi tiết cột và index trong rms/migrations.

## Tệp xác thực cục bộ
SQLite ATTACH liên kết admin_account.sqlite3 và user_account.sqlite3 trong cùng thư mục data với rms.sqlite3. Mỗi file có bảng accounts gồm user_id, employee_id, full_name, password_hash và active. Mã và họ tên cũng nằm trong hồ sơ nghiệp vụ rms_user. Trường password của hồ sơ lưu dấu kiểm tra vô hiệu với bộ xác thực mặc định. Đăng nhập tra cứu file đúng vai trò và kiểm tra mật khẩu băm Django. Ghi tài khoản, chuyển vai trò và đổi mật khẩu dùng cùng giao dịch SQLite. Giữ chế độ rollback journal mặc định, không bật WAL. Không sửa bằng tay. Migration 0002 chuyển mật khẩu băm cũ và vô hiệu phiên cũ. Cần bảo vệ quyền ghi toàn bộ thư mục bằng NTFS.
