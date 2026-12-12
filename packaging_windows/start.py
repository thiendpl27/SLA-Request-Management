"""First run and local server for the extracted Windows application."""
import os
import sys
from getpass import getpass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def first_user():
    from django.contrib.auth.password_validation import validate_password
    from django.core.exceptions import ValidationError
    from django.db import transaction
    from rms.models import User
    from rms.permissions import audit

    if User.objects.exists():
        return
    print("FIRST RUN / TAO QUAN TRI VIEN - DEMO")
    print("Use a new test password. Input is hidden / Mat khau khong hien khi go.")
    while True:
        username = input("Employee ID / Ma nhan vien: ").strip()
        name = input("Full name / Ho ten: ").strip()
        admin = User(username=username, full_name=name, role="ADMIN")
        try:
            admin.full_clean(exclude=["password"])
            password = getpass("Password / Mat khau: ")
            validate_password(password, admin)
            if password != getpass("Repeat / Nhap lai: "):
                print("Passwords differ. Try again.")
                continue
        except ValidationError as exc:
            print(" ".join(exc.messages))
            continue
        admin.set_password(password)
        with transaction.atomic():
            if not User.objects.exists():
                admin.save()
                audit(admin, "Create initial admin", admin)
        return


def main():
    import msvcrt
    os.chdir(ROOT)
    print("SLA RMS V1.0 - Windows x64 - DEMO")
    with open(ROOT / "_internal" / "running.lock", "a+b") as lock:
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("Already running / Ung dung dang chay. Check the first window.")
            return 1
        from config.wsgi import application
        from django.core.management import call_command
        from waitress import create_server
        from rms.models import ExcelTemplate

        print("Preparing database / Khoi tao du lieu...")
        call_command("migrate", interactive=False, verbosity=0)
        if not ExcelTemplate.objects.exists():
            call_command("demo_templates")
        first_user()
        port = int(os.environ.get("RMS_PORT", "8080"))
        try:
            server = create_server(application, host="127.0.0.1", port=port, threads=6,
                                   max_request_body_size=32 * 1024 * 1024)
        except OSError:
            server = create_server(application, host="127.0.0.1", port=0, threads=6,
                                   max_request_body_size=32 * 1024 * 1024)
        url = f"http://127.0.0.1:{server.effective_port}/"
        print("Open / Truy cap:", url)
        print("HTTP - TEST DATA ONLY / Chi dung du lieu thu.")
        print("Keep this window open / Giu cua so nay. Ctrl+C de dung.")
        try:
            os.startfile(url)
        except OSError:
            print("Please open the URL above in Edge or Chrome.")
        server.run()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        pass
