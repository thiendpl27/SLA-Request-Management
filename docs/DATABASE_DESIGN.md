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
