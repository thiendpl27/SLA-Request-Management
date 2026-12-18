from unittest.mock import patch

from django.test import TestCase
from openpyxl import load_workbook

from rms.excel import create_demo, generate
from rms.models import ExportBatch, QuotationSource, ExportRowSource
from .test_rms import Setup, fan_photo


class Routing(Setup, TestCase):
    def test_excel_export_label(self):
        for path in ("/", "/export/"):
            page = self.client.get(path)
            self.assertContains(page, "Excel Export", count=2 if path == "/" else 3)

    def setUp(self):
        super().setUp()
        create_demo("PR")
        create_demo("MRO")
        self.req = self.add("PR", image=fan_photo())
        self.a1 = self.req.items.get()
        self.a2 = self.req.items.create(name="Pump", category="Tools", unit="pcs",
            quantity=3, purpose="Demo", specification="ABC", image=self.a1.image)
        self.client.force_login(self.a)
        self.split = {f"route_{self.a1.pk}": "PR", f"route_{self.a2.pk}": "MRO"}

    def post(self, **values):
        return self.client.post("/export/", values)

    def test_split_then_purchase(self):
        self.assertContains(self.client.get("/export/?kind=PR&all=1"), 'type="radio"', count=4)
        page = self.post(**self.split)
        self.assertContains(page, "Purchasing")
        self.assertContains(page, "MRO")
        ticket = page.context["ticket"]
        merge = self.post(ticket=ticket, action="merge", selected=[self.a1.pk, self.a2.pk])
        self.assertEqual(merge.status_code, 400)
        self.assertEqual(self.post(ticket=ticket).status_code, 302)
        self.req.refresh_from_db()
        self.assertEqual(self.req.status, "IN_PROGRESS")
        self.assertTrue(self.req.exported)
        self.assertFalse(self.req.editable)
        self.assertEqual(self.post(ticket=ticket).status_code, 400)
        self.assertEqual(ExportBatch.objects.count(), 2)
        for batch in ExportBatch.objects.all():
            wb = load_workbook(self.root / "exported_files" / batch.path)
            self.assertEqual(wb.active.max_row, 3)
            col = batch.template.mapping["columns"]["name"]
            name = "Pump" if batch.template.kind == "MRO" else self.a1.name
            self.assertEqual(wb.active[col+"3"].value, name)
        page = self.client.get("/export/?kind=PR&all=1")
        self.assertContains(page, 'type="radio"', count=1)
        for item in (self.a1, self.a2):
            self.assertEqual(self.post(**{f"route_{item.pk}": "MRO"}).status_code, 400)
        second = self.post(**{f"route_{self.a2.pk}": "PR"}).context["ticket"]
        self.assertEqual(self.post(ticket=second).status_code, 302)
        self.assertTrue(self.req.exported)
        self.assertEqual(QuotationSource.objects.count(), 1)
        self.assertEqual(ExportRowSource.objects.count(), 2)
        self.assertNotContains(self.client.get("/export/?kind=PR&all=1"), 'type="radio"')

    def test_rollback(self):
        ticket = self.post(**self.split).context["ticket"]
        def fail_second(t, rows):
            if t.kind == "MRO":
                raise OSError
            return generate(t, rows)
        with patch("rms.excel.generate", side_effect=fail_second):
            self.assertEqual(self.post(ticket=ticket).status_code, 500)
        self.assertFalse(ExportBatch.objects.exists())
        self.assertFalse(list((self.root / "exported_files").rglob("*.xlsx")))
        self.req.refresh_from_db()
        self.assertEqual(self.req.status, "PENDING")

    def test_partial_and_permissions(self):
        self.assertEqual(self.post(**{f"route_{self.a1.pk}":["PR","MRO"]}).status_code,400)
        ticket = self.post(**{f"route_{self.a1.pk}":"PR"}).context["ticket"]
        self.assertEqual(self.post(ticket=ticket).status_code,302)
        self.assertContains(self.client.get("/export/?kind=PR&all=1"), 'type="radio"', count=2)
        self.client.force_login(self.u)
        self.assertEqual(self.post(**self.split).status_code,403)

    def test_export_status_and_completion(self):
        self.assertContains(self.client.get("/"), "Not Exported")
        for n, item in enumerate([self.a1, self.a2], 1):
            ticket = self.post(**{f"route_{item.pk}": "MRO"}).context["ticket"]
            self.assertEqual(self.post(ticket=ticket).status_code, 302)
            self.req.refresh_from_db()
            expected = "Partially Exported" if n == 1 else "Exported"
            self.assertEqual(self.req.export_status, expected)
            self.assertContains(self.client.get("/"), f"<td>{expected}</td>")
            response = self.client.post(f"/requests/{self.req.pk}/state/",
                dict(action="complete", version=self.req.version))
            if n == 1:
                self.assertContains(response, "Some items have not been exported")
            else:
                self.assertEqual(response.status_code, 302)
        self.req.refresh_from_db()
        self.assertEqual(self.req.status, "COMPLETED")

    def test_bilingual_categories_on_request_and_admin_forms(self):
        from rms.forms import CATEGORIES
        for account, url in [(self.u, "/new/PR/"), (self.a, "/new/PR/"),
                             (self.a, "/catalog/PR/add/"),
                             (self.a, f"/catalog/PR/{self.a1.equipment_id}/")]:
            self.client.force_login(account)
            page = self.client.get(url)
            self.assertContains(page, "IM01 Jigs and molds / 治具模具")
            for code, description in CATEGORIES.items():
                english, chinese = description.split(" / ")
                self.assertTrue(english.isascii() and not chinese.isascii())
                self.assertContains(page, f"{code} {description}")

    def test_category_select(self):
        from .test_rms import data
        page = self.client.get("/new/PR/")
        self.assertContains(page, '<select name="form-0-category"')
        for n in range(1, 12):
            self.assertContains(page, f'value="IM{n:02}"')
        invalid = self.client.post("/new/PR/", data("PR", category="IM12", image=fan_photo()))
        self.assertIn("category", invalid.context["fs"].forms[0].errors)
        self.assertEqual(self.a1.category, "IM02")

    def test_rfq_uses_creation_date(self):
        from datetime import timedelta
        from django.utils import timezone
        from .test_rms import data
        self.assertEqual(self.a1.rfq, timezone.localdate(self.req.created))
        self.client.force_login(self.u)
        self.req.created -= timedelta(days=2)
        self.req.save(update_fields=["created"])
        result = self.client.post(f"/requests/{self.req.pk}/edit/",
            data("PR", image=fan_photo(), rfq="2000-01-01"))
        self.assertEqual(result.status_code, 302)
        self.assertEqual(self.req.items.get().rfq, timezone.localdate(self.req.created))
