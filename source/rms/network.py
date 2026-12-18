"""Network settings for the portable host. Never bind a wildcard interface."""

import os
import tempfile
from pathlib import Path
import ipaddress
import json
import socket

from django.conf import settings

LOCAL = "127.0.0.1"
DEFAULT_PORT = 2707
PRIVATE = tuple(
    ipaddress.ip_network(cidr)
    for cidr in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")
)


def valid_ip(value):
    try:
        address = ipaddress.IPv4Address(value)
    except ValueError:
        return False
    return isinstance(value, str) and any(address in net for net in PRIVATE)


def config_file():
    return settings.BASE_DIR / "data" / "network.json"


def load():
    try:
        obj = json.loads(config_file().read_text(encoding="utf-8"))
        port, ip = obj["port"], obj["ip"]
        if type(port) is int and 1024 <= port <= 65535 and (ip == "" or valid_ip(ip)):
            return {"port": port, "ip": ip}
    except (OSError, ValueError, TypeError, KeyError):
        pass
    return {"port": DEFAULT_PORT, "ip": ""}


def bind(ip, port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        sock.bind((ip, port))
        return sock
    except OSError:
        sock.close()
        raise


def wifi_addresses():
    return {s.strip() for s in os.getenv("RMS_WIFI_IPV4", "").split(",") if valid_ip(s.strip())}


def private_addresses():
    ips = wifi_addresses()
    try:
        entries = socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET, socket.SOCK_STREAM)
        ips.update(addr[0] for *_, addr in entries if valid_ip(addr[0]))
    except OSError:
        pass
    return sorted(ips)


def save(ip, port):
    path = config_file()
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as tmp:
        json.dump({"ip": ip, "port": port}, tmp)
    try:
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


WAIT_ADMIN = "LAN off. Create the first Admin on this PC. LAN will start automatically."


def portable_listeners(admin_ready=False, existing=None):
    config = load()
    ip = ""
    warning = WAIT_ADMIN
    if admin_ready:
        addresses = private_addresses()
        wifi = wifi_addresses().intersection(addresses)
        if config["ip"] in addresses:
            ip = config["ip"]
        elif len(wifi) == 1:
            ip = next(iter(wifi))
        elif len(addresses) == 1:
            ip = addresses[0]
        warning = ("Select the Host IPv4 in System Settings." if addresses else
                   "Connect to Wi-Fi or Ethernet and restart the application.")
    sockets, error = listeners({"port": config["port"], "ip": ip}, existing)
    return sockets, error or ("" if ip else warning)


def listeners(config, existing=None):
    port = config["port"]
    ip = config["ip"]
    try:
        local = existing if existing is not None else bind(LOCAL, port)
    except OSError as exc:
        local = bind(LOCAL, 0)
        # A temporary port was not approved for LAN.
        return [local], f"LAN off. Port {port} unavailable. Stop the other instance or change Port. {exc}"
    if ip:
        try:
            return [local, bind(ip, port)], ""
        except OSError as exc:
            return [local], f"LAN off. Cannot bind {ip}:{port}. Check Host and Port. {exc}"
    return [local], ""
