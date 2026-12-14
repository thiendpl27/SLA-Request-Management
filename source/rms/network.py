"""Network settings for the portable host. Never bind a wildcard interface."""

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


def portable_listeners():
    # Retain a custom local port, never reactivate a previous LAN address.
    return listeners({"port": load()["port"], "ip": ""})


def listeners(config):
    port = config["port"]
    ip = config["ip"]
    try:
        local = bind(LOCAL, port)
    except OSError:
        local = bind(LOCAL, 0)
        # A temporary port was not approved for LAN.
        return [local], "Local port unavailable. LAN is off. Choose another port."
    if ip:
        try:
            return [local, bind(ip, port)], ""
        except OSError:
            return [local], "LAN unavailable. Check the host IPv4 and port."
    return [local], ""
