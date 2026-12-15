"""First run and local server for the extracted Windows application."""

import os
import ctypes
import threading
import time
import traceback
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


STOP = ROOT / "_internal" / "stop.request"
OPEN = ROOT / "_internal" / "open.request"


closing = threading.Event()
finished = threading.Event()


def console_control(event):
    if event not in (0, 1, 2):  # Ctrl+C, Ctrl+Break, window close
        return False
    closing.set()
    if event == 2:
        # Windows terminates the process when this callback returns.
        finished.wait(4)
    return True


def notify(message):
    ctypes.windll.user32.MessageBoxW(None, message, "SLA RMS", 0x40)


def main():
    import msvcrt

    os.chdir(ROOT)
    from rms import __version__
    print(f"SLA RMS V{__version__} - Windows x64 - DEMO")
    with open(ROOT / "_internal" / "running.lock", "a+b") as lock:
        stopping = "--stop" in sys.argv
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            if stopping:
                STOP.touch()
                for _ in range(150):
                    time.sleep(0.1)
                    try:
                        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                        return 0
                    except OSError:
                        continue
                notify("Máy chủ vẫn đang dừng. Hãy kiểm tra lại trước khi cập nhật.")
            else:
                OPEN.touch()
            return 0
        if stopping:
            return 0
        kernel = ctypes.windll.kernel32
        kernel.SetConsoleTitleW("SLA RMS - Server")
        handler = ctypes.WINFUNCTYPE(ctypes.c_int, ctypes.c_uint)(console_control)
        if not kernel.SetConsoleCtrlHandler(handler, True):
            raise ctypes.WinError()
        status("Starting SLA RMS")
        STOP.unlink(missing_ok=True)
        OPEN.unlink(missing_ok=True)
        from storage import before_upgrade
        build_id = (ROOT / "_internal/build.sha256").read_text(encoding="ascii").strip()
        try:
            saved = before_upgrade(ROOT, build_id)
        except Exception:
            notify("Backup failed. Update stopped. Check disk space and logs/launcher.log.")
            raise
        if saved:
            print("Verified pre-update backup:", saved)
        os.environ["RMS_LOCAL_ACCOUNTS"] = "1"
        from config.wsgi import application
        from django.core.management import call_command
        from rms.models import ExcelTemplate, User

        print("Preparing database / Khoi tao du lieu...")
        call_command("migrate", interactive=False, verbosity=0)
        if not ExcelTemplate.objects.filter(kind="MRO").exists():
            call_command("demo_templates")
        from django.conf import settings
        from rms.network import portable_listeners

        (ROOT / "data/installed-build").write_text(build_id, encoding="ascii")
        local_signup = settings.RMS_LOCAL_ACCOUNTS
        while not STOP.exists() and not closing.is_set():
            revision = config_revision()
            ready = User.objects.filter(is_active=True, role="ADMIN").exists()
            sockets, warning = portable_listeners(ready)
            settings.RMS_LOCAL_ACCOUNTS = local_signup and len(sockets) == 1
            if not serve(application, sockets, warning, revision):
                break
        STOP.unlink(missing_ok=True)
        status("STOPPED")
    return 0


def config_revision():
    try:
        return (ROOT / "LAN_Config.ini").read_bytes()
    except OSError:
        return None


def status(message):
    print(message)
    if sys.__stdout__:
        try:
            print(message, file=sys.__stdout__, flush=True)
        except (OSError, ValueError):
            pass
    try:
        (ROOT / "LAN_Status.txt").write_text(
            time.strftime("%Y-%m-%d %H:%M:%S") + "\n" + message + "\n", encoding="utf-8-sig"
        )
    except OSError as exc:
        print("Cannot write LAN_Status.txt:", exc)


def serve(application, sockets, warning, revision):
    from django.conf import settings
    from waitress import create_server, wasyncore

    url = f"http://127.0.0.1:{sockets[0].getsockname()[1]}/"
    settings.ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
    shared = ""
    if len(sockets) == 2:
        ip, port = sockets[1].getsockname()
        settings.ALLOWED_HOSTS.append(ip)
        shared = f"http://{ip}:{port}/"
    settings.PORTABLE_NETWORK = dict(local=url, shared=shared, warning=warning)
    channels = {}
    server = create_server(application, map=channels, sockets=sockets, threads=6,
                           max_request_body_size=32 * 1024 * 1024)
    report = [f"Host PC: {url}", f"Config: {ROOT / 'LAN_Config.ini'}"]
    if shared:
        report += [f"LAN: {shared}", "HTTP - Test data only. Verify access on another device."]
    else:
        report.append(warning or "Localhost only. Set Mode = LAN to share.")
    report.append("Keep this window open. Press Ctrl+C or close it to stop ALL connections.")
    status("\n".join(report))
    first = True
    try:
        while channels and not STOP.exists() and not closing.is_set():
            if first or OPEN.exists():
                reopen = OPEN.exists()
                OPEN.unlink(missing_ok=True)
                if reopen and (config_revision() != revision or warning):
                    status("Reloading LAN_Config.ini")
                    return True
                first = False
                try:
                    os.startfile(url)
                    if warning:
                        os.startfile(str(ROOT / "LAN_Status.txt"))
                except OSError:
                    print("Open manually:", url)
            wasyncore.loop(timeout=0.3, map=channels, count=1)
    finally:
        server.task_dispatcher.shutdown(cancel_pending=False, timeout=10)
        wasyncore.close_all(channels)
    return False


if __name__ == "__main__":
    logs = ROOT / "logs"
    logs.mkdir(exist_ok=True)
    sys.stdout = sys.stderr = open(logs / "launcher.log", "a", encoding="utf-8", buffering=1)
    try:
        sys.exit(main())
    except Exception:
        status("Startup failed. Check logs/launcher.log.")
        traceback.print_exc()
        sys.exit(1)
    finally:
        finished.set()
