"""Network settings for the portable host. Never bind a wildcard interface."""

import configparser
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


def private_addresses():
    entries = socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET, socket.SOCK_STREAM)
    return sorted({addr[0] for *_, addr in entries if valid_ip(addr[0])})


def portable_listeners(admin_ready=False):
    # Old network.json may supply a local port, never consent to share.
    local = {"port": load()["port"], "ip": ""}
    path = settings.BASE_DIR / "LAN_Config.ini"
    if not path.exists():
        return listeners(local)
    parser = configparser.ConfigParser(interpolation=None)
    try:
        with path.open(encoding="utf-8-sig") as stream:
            parser.read_file(stream)
        server = parser["Server"]
        port = server.getint("Port")
        if port is None or not 1024 <= port <= 65535:
            raise ValueError
        local["port"] = port
        mode = server["Mode"].lower()
        if mode == "localhost":
            return listeners(local)
        host = server["Host"]
        auto = host.lower() == "auto"
        if mode != "lan" or not (auto or valid_ip(host)):
            raise ValueError
        if not admin_ready:
            warning = "LAN off. Create an active administrator locally and restart."
        else:
            if auto:
                addresses = private_addresses()
                if len(addresses) != 1:
                    sockets, error = listeners(local)
                    hint = ", ".join(addresses) or "ipconfig"
                    return sockets, error or f"LAN off. Set Host in LAN_Config.ini and restart. IPv4: {hint}"
                host = addresses[0]
            return listeners({"ip": host, "port": port})
    except (OSError, ValueError, KeyError, configparser.Error):
        warning = "LAN off. Check Mode, Host and Port in LAN_Config.ini."
    sockets, error = listeners(local)
    return sockets, error or warning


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
