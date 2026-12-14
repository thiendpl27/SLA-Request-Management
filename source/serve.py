import ipaddress
import os
import sys

from django.conf import settings
from waitress import serve

os.environ["RMS_LOCAL_ACCOUNTS"] = "0" if "--lan" in sys.argv else "1"
from config.wsgi import application

if __name__ == "__main__":
    host = "127.0.0.1"
    if "--lan" in sys.argv:
        if not settings.SESSION_COOKIE_SECURE:
            sys.exit("LAN requires an approved HTTPS proxy and RMS_TLS=1. Waitress does not provide TLS.")
        host = os.getenv("RMS_BIND", "")
        try:
            addr = ipaddress.IPv4Address(host)
        except ValueError:
            sys.exit("Set RMS_BIND to an approved private IPv4 address in .env")
        if host not in settings.ALLOWED_HOSTS or not any(
            addr in ipaddress.ip_network(net)
            for net in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")
        ):
            sys.exit("Check RMS_BIND and RMS_HOSTS. Use approved RFC1918 IP.")
    port = int(os.getenv("RMS_PORT", "8080"))
    if not settings.SESSION_COOKIE_SECURE:
        print("WARNING: unencrypted HTTP. Use DEMO data only unless approved by IT.")
    print(f"Waitress on {host}:{port}", flush=True)
    serve(
        application,
        host=host,
        port=port,
        threads=6,
        max_request_body_size=32 * 1024 * 1024,
        url_scheme="https" if settings.SESSION_COOKIE_SECURE else "http",
    )
