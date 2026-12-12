# Cài ngoại tuyến
- Trên máy Windows có Internet được duyệt, chạy scripts\prepare_offline.bat từ bộ mã nguồn. Script lấy wheel đã ghim cho CPython 3.12 win_amd64, không biên dịch từ source. Bộ ZIP thử nghiệm đã chứa 11 wheel. Python Launcher và Python 3.12 x64 do IT chuẩn bị riêng.
- Nếu proxy, TLS hoặc Zscaler từ chối, giữ nguyên kiểm tra chứng chỉ, đề nghị IT cấp kho mirror nội bộ hoặc chuyển wheel đã kiểm duyệt. Không tải dữ liệu công ty ra ngoài.
- Chỉ chuyển bản phát hành sạch kèm wheelhouse, static/vendor và giấy phép. Không mang theo .venv, .env, .git, data, logs hoặc file nghiệp vụ. Kiểm tra checksum ZIP theo kênh tin cậy.
- Trên Host, giải nén và chạy scripts\setup_offline.bat. Kiểm tra bằng `.venv\Scripts\python.exe -m pip check`. Chạy tiếp README hoặc hướng dẫn restore. Khi kiểm chứng ngoại tuyến, tắt đường Internet theo chính sách, giữ loopback/LAN, mở cửa sổ riêng tư và kiểm tra đăng nhập, icon, hai loại phiếu, tra cứu, xuất và tải lại.
