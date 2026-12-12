"""First run and local server for the extracted Windows application."""

import os
import ctypes
import time
import traceback
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


STOP = ROOT / "_internal" / "stop.request"
OPEN = ROOT / "_internal" / "open.request"


def notify(message):
    ctypes.windll.user32.MessageBoxW(None, message, "SLA RMS", 0x40)


def main():
    import msvcrt

    os.chdir(ROOT)
    print("SLA RMS V1.0 - Windows x64 - DEMO")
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
        STOP.unlink(missing_ok=True)
        OPEN.unlink(missing_ok=True)
        os.environ["RMS_LOCAL_ACCOUNTS"] = "1"
        from config.wsgi import application
        from django.core.management import call_command
        from waitress import create_server
        from rms.models import ExcelTemplate

        print("Preparing database / Khoi tao du lieu...")
        call_command("migrate", interactive=False, verbosity=0)
        if not ExcelTemplate.objects.exists():
            call_command("demo_templates")
        from django.conf import settings
        from rms.network import listeners, load

        config = load()
        sockets, warning = listeners(config)
        port = sockets[0].getsockname()[1]
        url = f"http://127.0.0.1:{port}/"
        shared = ""
        if len(sockets) == 2:
            ip = config["ip"]
            settings.ALLOWED_HOSTS = ["localhost", "127.0.0.1", ip]
            shared = f"http://{ip}:{port}/"
        else:
            settings.ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
        settings.PORTABLE_NETWORK = dict(local=url, shared=shared, warning=warning)
        server = create_server(
            application,
            sockets=sockets,
            threads=6,
            max_request_body_size=32 * 1024 * 1024,
        )
        if warning:
            print(warning)
        if shared:
            print("LAN / Dia chi cho dong nghiep:", shared)
        print("Open / Truy cap:", url)
        print("HTTP - TEST DATA ONLY / Chi dung du lieu thu.")
        from waitress import wasyncore

        channels = server.map if hasattr(server, "map") else server._map
        first = True
        try:
            while channels and not STOP.exists():
                if first or OPEN.exists():
                    first = False
                    OPEN.unlink(missing_ok=True)
                    try:
                        os.startfile(url)
                    except OSError:
                        notify("Mở bằng Edge hoặc Chrome: " + url)
                wasyncore.loop(timeout=0.5, map=channels, count=1)
        finally:
            server.task_dispatcher.shutdown(cancel_pending=False, timeout=10)
            wasyncore.close_all(channels)
            STOP.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    logs = ROOT / "logs"
    logs.mkdir(exist_ok=True)
    sys.stdout = sys.stderr = open(logs / "launcher.log", "a", encoding="utf-8", buffering=1)
    try:
        sys.exit(main())
    except Exception:
        traceback.print_exc()
        sys.exit(1)
