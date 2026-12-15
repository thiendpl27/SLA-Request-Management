import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock
from django.test import TestCase, override_settings
from rms.models import User
from rms.network import load, listeners, valid_ip


@override_settings(
    PORTABLE_NETWORK={"local": "http://127.0.0.1:2707/", "shared": "", "warning": ""},
    ALLOWED_HOSTS=["localhost", "192.168.1.25"],
)
class NetworkTests(TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.enterContext(self.settings(BASE_DIR=Path(tmp.name)))
        (Path(tmp.name) / "data").mkdir()
        self.client.defaults["HTTP_HOST"] = "localhost"
        self.client.force_login(User.objects.create_user("testadmin", role="ADMIN"))
        self.url = "/settings/network/"
        self.data = {"ip": "192.168.1.25", "port": "8899", "approved": "on"}

    def test_network_settings_removed(self):
        page = self.client.get("/settings/")
        self.assertNotContains(page, "Host and LAN")
        self.assertNotContains(page, "id_port")
        self.assertEqual(self.client.post(self.url, self.data).status_code, 404)
        self.assertEqual(load(), {"ip": "", "port": 2707})

    def test_existing_network_kept(self):
        from rms.network import config_file
        config_file().write_text('{"ip":"192.168.1.25","port":8899}')
        self.assertEqual(load(), {"ip": "192.168.1.25", "port": 8899})

    def test_invalid(self):
        from rms.network import config_file
        for ip in ("0.0.0.0", "8.8.8.8", "127.0.0.1", "169.254.5.3", "::1", "*"):
            self.assertFalse(valid_ip(ip))
        config_file().write_text('{"ip":"0.0.0.0","port":8899}')
        self.assertEqual(load(), {"ip": "", "port": 2707})

    @patch("rms.network.bind")
    def test_fallback(self, bind):
        local, lan = MagicMock(), MagicMock()
        for results, expected in [
            ([local, lan], [local, lan]),
            ([local, OSError()], [local]),
            ([OSError(), local], [local]),
        ]:
            bind.side_effect = results
            sockets, warning = listeners(self.data)
            self.assertEqual(sockets, expected)
            self.assertEqual(bool(warning), len(expected) == 1)

    @patch("rms.network.bind")
    def test_explicit_lan(self, bind):
        from django.conf import settings
        from rms.network import portable_listeners
        path = settings.BASE_DIR / "LAN_Config.ini"
        for ip, ready in [("0.0.0.0", True), ("8.8.8.8", True), ("192.168.1.25", False)]:
            path.write_text(f"[Server]\nMode=LAN\nHost={ip}\nPort=2707")
            sockets, warning = portable_listeners(ready)
            self.assertTrue(warning)
            self.assertEqual(len(sockets), 1)
            bind.assert_called_once_with("127.0.0.1", 2707)
            bind.reset_mock()
        sockets, warning = portable_listeners(True)
        self.assertFalse(warning)
        self.assertEqual(len(sockets), 2)
        bind.assert_called_with("192.168.1.25", 2707)
        path.write_text("[Server]\nMode=Localhost\nHost=192.168.1.25\nPort=2707")
        self.assertEqual(len(portable_listeners(True)[0]), 1)

    @patch("rms.network.bind")
    @patch("rms.network.socket.getaddrinfo")
    def test_auto_requires_one_private_address(self, lookup, bind):
        from django.conf import settings
        from rms.network import portable_listeners
        path = settings.BASE_DIR / "LAN_Config.ini"
        path.write_text("[Server]\nMode=LAN\nHost=Auto\nPort=2707", encoding="utf-8-sig")
        lookup.return_value = [(0, 0, 0, "", (ip, 0)) for ip in
                               ("127.0.0.1", "8.8.8.8", "192.168.1.5", "192.168.1.5")]
        sockets, warning = portable_listeners(True)
        self.assertEqual(len(sockets), 2)
        self.assertFalse(warning)
        bind.assert_called_with("192.168.1.5", 2707)
        for entries in (lookup.return_value + [(0, 0, 0, "", ("10.0.0.1", 0))], []):
            lookup.return_value = entries
            bind.reset_mock()
            sockets, warning = portable_listeners(True)
            self.assertIn("LAN_Config.ini", warning)
            bind.assert_called_once_with("127.0.0.1", 2707)

    @patch("rms.network.bind")
    def test_windows_config_formats_and_retry(self, bind):
        from django.conf import settings
        from rms.network import portable_listeners
        path = settings.BASE_DIR / "LAN_Config.ini"
        for enc in ("utf-8-sig", "utf-16"):
            path.write_text("[Server]\nMode=LAN\nHost=10.20.30.40", encoding=enc)
            self.assertTrue(portable_listeners(False)[1])
            sockets, warning = portable_listeners(True)
            self.assertFalse(warning)
            self.assertEqual(len(sockets), 2)
            bind.assert_called_with("10.20.30.40", 2707)
        path.rename(path.with_suffix(".ini.txt"))
        self.assertIn("Missing", portable_listeners(True)[1])

    @patch("rms.network.bind")
    def test_admin_activation_keeps_local_listener(self, bind):
        from django.conf import settings
        from rms.network import WAIT_ADMIN, portable_listeners
        path = settings.BASE_DIR / "LAN_Config.ini"
        path.write_text("[Server]\nMode=LAN\nHost=192.168.1.25\nPort=2707")
        local, warning = portable_listeners(False)
        self.assertEqual(warning, WAIT_ADMIN)
        bind.reset_mock()
        sockets, warning = portable_listeners(True, existing=local[0])
        self.assertIs(sockets[0], local[0])
        self.assertEqual(len(sockets), 2)
        self.assertFalse(warning)
        bind.assert_called_once_with("192.168.1.25", 2707)
