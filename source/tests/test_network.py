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
