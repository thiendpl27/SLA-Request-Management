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

    @patch("rms.network.private_addresses", return_value=["192.168.1.25"])
    def test_host_settings(self, _):
        self.assertContains(self.client.get("/settings/"), 'name="port"')
        self.assertRedirects(self.client.post(self.url, self.data), "/settings/")
        self.assertEqual(load(), {"ip": "192.168.1.25", "port": 8899})
        for bad in ({"port": "80"}, {"ip": "10.0.0.7"}, {"ip": "0.0.0.0"}):
            self.client.post(self.url, self.data | bad)
            self.assertEqual(load(), {"ip": "192.168.1.25", "port": 8899})
        self.assertEqual(self.client.post(self.url, self.data, REMOTE_ADDR="192.168.1.4").status_code, 403)
        self.client.force_login(User.objects.create_user("employee"))
        self.assertEqual(self.client.post(self.url, self.data).status_code, 403)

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
    @patch("rms.network.private_addresses", return_value=["192.168.1.25"])
    def test_first_admin_enables_lan(self, addresses, bind):
        from rms.network import WAIT_ADMIN, portable_listeners
        local, warning = portable_listeners(False)
        self.assertEqual(warning, WAIT_ADMIN)
        bind.reset_mock()
        sockets, warning = portable_listeners(True, existing=local[0])
        self.assertIs(sockets[0], local[0])
        self.assertEqual(len(sockets), 2)
        self.assertFalse(warning)
        bind.assert_called_once_with("192.168.1.25", 2707)

    @patch("rms.network.bind")
    @patch("rms.network.wifi_addresses", return_value=set())
    @patch("rms.network.private_addresses")
    def test_adapters_and_host_change(self, addresses, wifi, bind):
        from rms.network import portable_listeners, save
        for ips in ([], ["10.0.0.1", "192.168.1.25"]):
            addresses.return_value = ips
            sockets, warning = portable_listeners(True)
            self.assertEqual(len(sockets), 1)
            self.assertTrue(warning)
        wifi.return_value = {"192.168.1.25"}
        portable_listeners(True)
        bind.assert_called_with("192.168.1.25", 2707)
        save("10.0.0.1", 8899)
        portable_listeners(True)
        bind.assert_called_with("10.0.0.1", 8899)
        addresses.return_value = ["192.168.1.77"]
        portable_listeners(True)
        bind.assert_called_with("192.168.1.77", 8899)

    @patch("rms.network.socket.getaddrinfo")
    @patch("rms.network.wifi_addresses", return_value=set())
    def test_only_private_ipv4(self, wifi, lookup):
        from rms.network import private_addresses
        lookup.return_value = [((ip, 0),) for ip in ["127.0.0.1","8.8.8.8","192.168.1.5"]]
        self.assertEqual(private_addresses(), ["192.168.1.5"])
