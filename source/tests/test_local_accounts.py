from uuid import uuid4

from django.core.cache import cache
from django.db import connection, transaction
from django.test import Client, TestCase, override_settings

from rms.models import User


@override_settings(RMS_LOCAL_ACCOUNTS=True, ALLOWED_HOSTS=["localhost"])
class LocalAccounts(TestCase):
    def setUp(self):
        cache.clear()
        self.client = Client(HTTP_HOST="localhost")
        self.pwd = uuid4().hex

    def create(self, code, initial, **kwargs):
        return self.client.post(
            "/login/",
            dict(
                action="register",
                username=code,
                full_name="Nguyễn Văn Minh",
                password=self.pwd,
                initial=initial,
                role="ADMIN",
                is_superuser="1",
            ),
            **kwargs,
        )

    def test_returning_employee_and_logout(self):
        from django.conf import settings
        User.objects.create_user("admin", role="ADMIN")
        User.objects.create_user("employee", password=self.pwd)
        login = self.client.post("/login/", {"username": "employee", "password": self.pwd})
        self.assertRedirects(login, "/")
        cookie = login.cookies[settings.SESSION_COOKIE_NAME]
        self.assertTrue(cookie["expires"])
        reopened = Client(HTTP_HOST="localhost")
        reopened.cookies[settings.SESSION_COOKIE_NAME] = cookie.value
        self.assertTemplateUsed(reopened.get("/"), "dashboard.html")
        for path in ("/login/", "/login/?mode=create", "/login/?next=/requests/"):
            self.assertRedirects(reopened.get(path), "/")
        self.assertRedirects(reopened.post("/logout/"), "/login/")
        for client in (self.client, reopened):
            page = client.get("/", follow=True)
            self.assertRedirects(page, "/login/")
            self.assertContains(page, "Sign In")
            self.assertContains(page, "Create account")

    def test_first_and_next(self):
        self.assertContains(self.client.get("/login/"), "id_full_name")
        self.assertRedirects(self.create("001", "1"), "/")
        self.client.logout()
        self.assertRedirects(self.create("002", "0"), "/")
        admin, employee = User.objects.order_by("id")
        self.assertEqual((admin.role, employee.role), ("ADMIN", "USER"))
        self.assertFalse(employee.is_superuser)
        self.assertEqual(employee.full_name, "Nguyễn Văn Minh")
        with connection.cursor() as c:
            for store, code in [("admin_account", "001"), ("user_account", "002")]:
                c.execute(f"SELECT employee_id,password_hash FROM {store}.accounts")
                rows = c.fetchall()
                self.assertEqual([r[0] for r in rows], [code])
                self.assertNotIn(self.pwd, rows[0][1])
                self.assertTrue(rows[0][1].startswith("pbkdf2_"))
        self.client.logout()
        self.assertTrue(self.client.login(username="002", password=self.pwd))
        self.client.logout()
        self.assertEqual(self.create("002", "0").status_code, 200)
        self.assertEqual(User.objects.count(), 2)

    def test_no_remote_or_stale_admin(self):
        self.assertEqual(
            self.create("A", "1", REMOTE_ADDR="192.168.1.5").status_code, 403
        )
        with self.settings(RMS_LOCAL_ACCOUNTS=False):
            self.assertEqual(self.create("A", "1").status_code, 403)
        self.create("A", "1")
        self.client.logout()
        self.create("B", "1")
        self.assertEqual(User.objects.count(), 1)

    def test_role_change_and_lookup(self):
        self.create("A", "1")
        self.client.logout()
        u = User.objects.get()
        with transaction.atomic():
            u.role = "USER"
            u.save()
            with connection.cursor() as c:
                c.execute("SELECT COUNT(*) FROM admin_account.accounts")
                self.assertEqual(c.fetchone()[0], 0)
                self.assertTrue(u.check_password(self.pwd))
                c.execute("UPDATE user_account.accounts SET active=0")
                self.assertFalse(self.client.login(username="A", password=self.pwd))

    def test_invalid_password_and_csrf(self):
        self.pwd = "123"
        self.assertEqual(self.create("A", "1").status_code, 200)
        self.client = Client(enforce_csrf_checks=True, HTTP_HOST="localhost")
        self.assertEqual(self.create("A", "1").status_code, 403)
        self.assertFalse(User.objects.exists())

    @override_settings(ALLOWED_HOSTS=["localhost", "192.168.1.10"],
                       PORTABLE_NETWORK={"shared": "http://192.168.1.10:2707/"})
    def test_lan_signup_only_employee(self):
        remote = dict(HTTP_HOST="192.168.1.10:2707", REMOTE_ADDR="192.168.1.11")
        self.assertEqual(self.create("A", "1", **remote).status_code, 403)
        self.create("A", "1")
        self.client.logout()
        self.assertContains(self.client.get("/login/", **remote), "Create account")
        with self.settings(RMS_LOCAL_ACCOUNTS=False):
            self.assertEqual(self.create("B", "0", **remote).status_code, 403)
        self.assertEqual(self.create("B", "0", **remote).status_code, 302)
        employee = User.objects.get(username="B")
        self.assertEqual(employee.role, "USER")
        self.assertFalse(employee.is_superuser)
