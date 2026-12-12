# SLA Request Management System — V1.0, bản đánh giá

## Tải bản chạy ngay trên Windows 10/11 x64

**[Tải SLA_RMS_Portable_x64.zip (28,6 MB)](https://github.com/thiendpl27/SLA-Request-Management/raw/refs/heads/main/downloads/SLA_RMS_Portable_x64.zip)**

Giải nén toàn bộ, mở SLA_RMS.exe và tạo Admin lần đầu. Giữ cửa sổ mở. Nếu trình duyệt chưa mở, nhập URL hiển thị trong cửa sổ. Gói này đã có Python. EXE chưa ký số, chỉ dùng dữ liệu thử trên localhost. Đã thử qua Wine, chưa nghiệm thu Windows thật.

[Thư mục tải về](downloads/) còn có bản Offline gồm mã nguồn và thư viện dành cho Python 3.12 x64, cùng mã SHA-256. Hướng dẫn cài bằng script bên dưới áp dụng cho bản Offline.


Ứng dụng nội bộ quản lý yêu cầu mua thiết bị và lĩnh liệu. Bản này dành cho kiểm thử DEMO. Chưa nghiệm thu Windows, LAN và Excel gốc. Không dùng thông tin thật trên HTTP khi chưa được IT duyệt.

## Chạy thử trên Windows x64

Cài Python 3.12 x64 kèm Python Launcher theo quy trình IT. Giải nén ở thư mục có quyền ghi. Mở Command Prompt tại thư mục chứa manage.py và chạy lần lượt.

```bat
scripts\setup_offline.bat
scripts\init_database.bat
.venv\Scripts\python.exe manage.py demo
scripts\start_local.bat
```

Mở http://127.0.0.1:8080/ trong Edge hoặc Chrome. Lệnh demo yêu cầu người chạy tự đặt hai mật khẩu cho DEMO-ADMIN và DEMO-USER. Mỗi mật khẩu nhập hai lần, ký tự không hiện khi gõ. Dừng bằng Ctrl+C. Nếu dùng máy phát triển có Internet được phép, có thể thay setup_offline bằng setup_online.

## Cơ sở dữ liệu trống

Giải nén sang thư mục mới, cài và init như trên. Thay lệnh demo bằng `.venv\Scripts\python.exe manage.py createsuperuser`. Username là Employee ID. Đăng ký mẫu qua System Settings. Lệnh `manage.py demo_templates` chỉ tạo mẫu minh họa cho môi trường thử. Không dùng mẫu này cho phiếu thật.

## Phát triển và kiểm thử

Python 3.12, Django 5.2 LTS, SQLite, Pillow, OpenPyXL, Waitress, WhiteNoise. Bootstrap 5.3.8 và Bootstrap Icons 1.13.1 ở static/vendor kèm giấy phép. Không cần npm hoặc CDN.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py test
python manage.py demo
python serve.py
```

Trên Windows chạy `.venv\Scripts\python.exe manage.py test` trong bản cài riêng. Bộ test dùng data/test.sqlite3 và thư mục tạm. Không đặt dữ liệu thật vào file test.

## Cấu trúc

- config chứa cấu hình và URL. rms chứa models, migrations, forms, validators, permissions, views, catalog, requests, services, exports, excel và management commands.
- templates và static chứa giao diện. staticfiles do collectstatic sinh ra.
- scripts, tests, docs và IMPLEMENTATION_PLAN.md phục vụ cài đặt, kiểm thử và vận hành.
- data, media, logs, excel_templates, exported_files, backups được tạo khi cần. wheelhouse nằm trong bộ ZIP offline, được loại khỏi Git.

Đọc [triển khai](docs/DEPLOYMENT_GUIDE.md), [cài offline](docs/OFFLINE_INSTALLATION.md), [người dùng](docs/USER_GUIDE.md), [quản trị](docs/ADMIN_GUIDE.md), [mapping Excel](docs/EXCEL_TEMPLATE_MAPPING.md), [kiểm thử](docs/TEST_REPORT.md) và [giới hạn](docs/KNOWN_ISSUES.md).
