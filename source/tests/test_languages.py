from django.test import TestCase
from django.utils import timezone

from rms.models import User
from rms.purchase import PURCHASE_FIELDS
from rms.templatetags.language import TRANSLATIONS


class LanguageTests(TestCase):
    def choose(self, code):
        response = self.client.post("/language/", {"language": code, "next": "/login/"})
        self.assertEqual(response.cookies["django_language"].value, code)

    def test_version_on_login_and_dashboard(self):
        from rms import __version__
        label = f"<small>V{__version__}</small>"
        self.assertContains(self.client.get("/login/"), label)
        self.client.force_login(User.objects.create_user("version-check"))
        self.assertContains(self.client.get("/"), label)

    def test_language_switch(self):
        page = self.client.get("/login/", HTTP_ACCEPT_LANGUAGE="vi")
        self.assertContains(page, 'lang="en"')
        self.assertContains(page, "简体中文")
        self.choose("zh-hans")
        self.assertContains(self.client.get("/login/"), "登录")
        self.client.force_login(User.objects.create_user("test-admin", role="ADMIN"))
        for url, label in [
            ("/", "概览"), ("/catalog/PR/", "设备库"), ("/settings/", "选择 Excel 文件"),
            ("/new/MR/", "物料编号"), ("/requests/", "全部申请"), ("/history/", "导出时间"),
            ("/export/", "每日导出"),
        ]:
            self.assertContains(self.client.get(url), label)
        self.choose("vi")
        self.assertContains(self.client.get("/"), "Tổng quan")
        self.choose("en")
        self.assertContains(self.client.get("/"), "Dashboard")

    def test_purchase_order_and_language(self):
        self.client.force_login(User.objects.create_user("employee"))
        for code in ["en", "zh-hans", "vi"]:
            self.choose(code)
            form = self.client.get("/new/PR/").context["fs"].forms[0]
            keys = [f.name for f in form.visible_fields() if f.name != "DELETE"]
            self.assertEqual(keys, list(PURCHASE_FIELDS)[1:] + ["purpose"])
            for key, label in PURCHASE_FIELDS.items():
                if key == "specification":
                    label = "Specification"
                if key != "index":
                    self.assertEqual(form.fields[key].label, TRANSLATIONS.get(code, {}).get(label, label))
            self.assertEqual(form["rfq"].value(), timezone.localdate())
            self.assertEqual(form.fields["quantity"].widget.input_type, "text")
            self.assertEqual(form.fields["quantity"].widget.attrs["inputmode"], "decimal")
