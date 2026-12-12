# Đăng ký mẫu
Chưa nhận workbook gốc. Hai workbook DEMO_PR.xlsx và DEMO_MR.xlsx do lệnh demo_templates hoặc demo tạo trong excel_templates có tiêu đề DEMO TEMPLATE. Chúng chỉ kiểm thử kỹ thuật. Không coi vị trí các cột dưới đây là vị trí của công ty.

1. Lưu bản gốc riêng. IT kiểm tra nguồn, công thức, liên kết, định dạng và đối tượng nhúng. Dùng bản sao đã kiểm duyệt trong excel_templates/purchase_request_template.xlsx hoặc excel_templates/material_requisition_template.xlsx. Không thay file đã đăng ký. Dùng tên mới có hậu tố phiên bản khi thay mẫu.
2. Phân tích từng sheet thực tế bằng Excel. Ghi tên sheet, dòng tiêu đề chứa tên cột, dòng trống bắt đầu ghi, chữ cái từng cột, định dạng ngày, vùng in, chiều cao, độ rộng, ô gộp, footer, đối tượng đồ họa và version. Không nhập thông tin quản lý bổ sung khi chưa có vị trí được xác nhận.
3. Vào System Settings, nhập loại, version mới, tên file cục bộ (chỉ chữ ASCII, số, gạch ngang và gạch dưới trước đuôi .xlsx) và JSON. Dưới đây chỉ là ví dụ DEMO.

```json
{"sheet":"DEMO MR","header":2,"start":3,"columns":{"index":"A","number":"B","name":"C","model":"D","specification":"E","quantity":"F"}}
```

```json
{"sheet":"DEMO PR","header":2,"start":3,"date_format":"yyyy-mm-dd","columns":{"index":"A","category":"B","model":"C","brand":"D","name":"E","specification":"F","image":"G","quantity":"H","unit":"I","remarks":"J","rfq":"K"}}
```

4. Inspect để kiểm tra tên cột thật, đối chiếu từng trường rồi Confirm mapping. Hệ thống lưu SHA-256 và từ chối xuất nếu file thay đổi. Không đổi tên tiêu đề hoặc sheet. Chỉ dùng các khóa đã liệt kê. Cột ảnh là image. RFQ để trống khi chưa nhập.
5. Trên database thử, xuất một dòng, nhiều dòng, ảnh, mã có số 0, gộp một phần và chuỗi bắt đầu bằng dấu bằng. So sánh bản gốc với bản xuất trong Excel và Print Preview, gồm font, màu, border, chiều rộng, chiều cao, ô gộp, ngày, phân trang và vùng in. Chỉ chuyển sang vận hành khi người phụ trách xác nhận.

Giới hạn an toàn hiện tại yêu cầu vùng từ start trở xuống trống, không gộp. Dòng mới lấy style dòng mẫu nếu ô chưa có style. Mẫu có footer, dữ liệu cố định bên dưới, drawing, hình có sẵn, VML, ActiveX, macro, liên kết ngoài hoặc đối tượng nhúng không thuộc phạm vi hỗ trợ. OpenPyXL có thể mất shape, extension, thiết lập in đặc thù hoặc cache công thức. Nếu có các cấu trúc này, giữ nguyên file gốc, dừng đăng ký và yêu cầu phân tích riêng. Chưa hỗ trợ xuất Purpose, Employee ID hoặc trường quản lý.
