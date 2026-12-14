from datetime import timedelta
from unittest.mock import patch

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.utils import timezone
from openpyxl import load_workbook

from rms.excel import create_demo
from rms.models import ExportBatch, Item, Material, Request
from rms.network import portable_listeners

from .test_rms import Setup, data, fan_photo


class RequestSafety(Setup, TestCase):
    def test_change_device_cannot_reuse_previous_photo(self):
        a, b = [
            self.add("PR", model=model, brand="Demo", image=fan_photo()).items.get()
            for model in ("A", "B")
        ]
        payload = data("PR", model="B", brand="Demo", origin=a.equipment_id)
        self.assertContains(self.client.post("/new/PR/", payload), "photo is required")
        self.assertEqual(Request.objects.count(), 2)
        payload["form-0-origin"] = b.equipment_id
        self.assertEqual(self.client.post("/new/PR/", payload).status_code, 302)
        line = Request.objects.latest("pk").items.get()
        self.assertEqual(line.image.name, b.image.name)
        self.assertNotEqual(line.image.name, a.image.name)
        self.assertEqual(line.equipment_id, b.equipment_id)

    def test_changed_draft_identity_invalidates_old_upload(self):
        obj = self.add("PR", action="draft", image=fan_photo(), model="A")
        payload = data("PR", model="B")
        payload["form-INITIAL_FORMS"] = 1
        edit = f"/requests/{obj.pk}/edit/"
        self.assertContains(self.client.post(edit, payload), "photo is required")
        self.assertEqual(obj.items.get().model, "A")
        payload["action"] = "draft"
        self.assertEqual(self.client.post(edit, payload).status_code, 302)
        self.assertFalse(obj.items.get().image)

    def test_material_switch_and_inactive_lookup(self):
        obj = self.add(action="draft", number="001", image=fan_photo())
        payload = data(number="002")
        payload["form-INITIAL_FORMS"] = 1
        self.assertEqual(self.client.post(f"/requests/{obj.pk}/edit/", payload).status_code, 302)
        self.assertFalse(obj.items.get().image)
        Material.objects.update(active=False)
        result = self.client.get("/lookup/MR/?exact=1&q=002")
        self.assertEqual(result.json(), [])
        self.assertEqual(result["X-Material-Status"], "inactive")
        self.assertNotIn("X-Material-Status", self.client.get("/lookup/MR/?exact=1&q=003"))
        self.assertContains(self.client.post("/new/MR/", data(number="002")), "Inactive")

    def test_delete_requires_latest_draft(self):
        obj = self.add(action="draft")
        url = f"/requests/{obj.pk}/"
        self.client.post(url + "edit/", data(action="draft", quantity="42"))
        for version in ("", "1"):
            self.client.post(url + "state/", dict(action="delete", version=version))
            self.assertEqual(obj.items.get().quantity, 42)
        self.client.post(url + "state/", dict(action="delete", version=2))
        self.assertFalse(Request.objects.exists())

    def test_admin_queue_and_draft_privacy(self):
        draft = self.add(action="draft", image=fan_photo())
        self.client.force_login(self.a)
        own = self.add(action="draft")
        listing = self.client.get("/requests/?all=1")
        for obj in [draft, own]:
            self.assertNotContains(listing, obj.code)
        self.assertContains(self.client.get("/requests/?drafts=1"), own.code)
        self.assertEqual(self.client.get(f"/requests/{draft.pk}/").status_code, 404)
        self.assertEqual(self.client.get(f"/photo/item/{draft.items.get().pk}/").status_code, 404)

    def test_exact_request_code_and_filters(self):
        obj = self.add()
        for query, expected in [(obj.code.lower(), 1), (str(obj.pk), 1),
                                (obj.code.replace("MR", "PR"), 0), ("Test", 1)]:
            self.assertEqual(len(self.client.get("/requests/", {"q": query}).context["rows"]), expected)
        self.assertFalse(self.client.get("/requests/?since=bad").context["rows"])

    def test_daily_uses_submission_day(self):
        obj = self.add()
        Request.objects.filter(pk=obj.pk).update(created=timezone.now() - timedelta(days=5))
        self.client.force_login(self.a)
        page = self.client.get("/export/?kind=MR")
        self.assertContains(page, obj.code)
        self.assertContains(page, "Submitted")
        self.assertNotContains(page, "<th>Created</th>")

    def test_pagination_and_eager_loading(self):
        Material.objects.bulk_create([
            Material(number=str(i), creator=self.u, editor=self.u, name="Cable")
            for i in range(52)
        ])
        with CaptureQueriesContext(connection) as queries:
            page = self.client.get("/catalog/MR/?q=Cable")
        self.assertLess(len(queries), 10)
        self.assertEqual(len(page.context["rows"]), 50)
        self.assertContains(page, "q=Cable&amp;page=2")
        self.assertEqual(len(self.client.get("/catalog/MR/?q=Cable&page=2").context["rows"]), 2)
        Request.objects.bulk_create([Request(kind="MR", owner=self.u) for _ in range(52)])
        self.assertEqual(len(self.client.get("/requests/?page=2").context["rows"]), 2)

    def test_legacy_lan_is_ignored_by_portable(self):
        with patch("rms.network.load", return_value={"ip": "192.168.1.5", "port": 2707}), patch("rms.network.bind") as bind:
            portable_listeners()
            bind.assert_called_once_with("127.0.0.1", 2707)


class Consolidation(Setup, TestCase):
    def batch(self):
        requests = [self.add(quantity=str(q)) for q in (20, 30, 50)]
        self.client.force_login(self.a)
        return self.preview([r.pk for r in requests]), [r.items.get().pk for r in requests]

    def merge(self, ticket, ids):
        return self.client.post("/export/", dict(ticket=ticket, action="merge", selected=ids))

    def test_partial_merge_export_and_trace(self):
        ticket, ids = self.batch()
        page = self.merge(ticket, ids[:2])
        self.assertEqual(len(page.context["data"]), 2)
        self.assertFalse(ExportBatch.objects.exists())
        ticket = page.context["ticket"]
        self.assertEqual(self.client.post("/export/", {"ticket": ticket}).status_code, 302)
        batch = ExportBatch.objects.get()
        rows = batch.rows.order_by("position")
        self.assertEqual([row.quantity for row in rows], [50, 50])
        self.assertEqual(set(rows[0].sources.values_list("item_id", flat=True)), set(ids[:2]))
        self.assertEqual(list(Item.objects.order_by("pk").values_list("quantity", flat=True)), [20, 30, 50])
        ws = load_workbook(self.root / "exported_files" / batch.path).active
        self.assertEqual([ws["F3"].value, ws["F4"].value, ws["A4"].value], [50, 50, 2])
        self.assertEqual(self.client.post("/export/", {"ticket": ticket}).status_code, 400)

    def test_full_merge_undo_and_stale(self):
        ticket, ids = self.batch()
        merged = self.merge(ticket, ids).context
        self.assertEqual(len(merged["data"]), 1)
        self.assertEqual(merged["data"][0][1][-1], 100)
        undone = self.client.post("/export/", dict(ticket=merged["ticket"], action="undo"))
        self.assertEqual(len(undone.context["data"]), 3)
        Request.objects.update(version=2)
        self.assertEqual(self.client.post("/export/", dict(ticket=merged["ticket"])).status_code, 400)
        self.assertFalse(ExportBatch.objects.exists())

    def test_invalid_selections(self):
        ticket, ids = self.batch()
        for invalid in ([ids[0]], [ids[0], ids[0]], [ids[0], 999999]):
            self.assertTrue(self.merge(ticket, invalid).context["error"])
        grouped = self.merge(ticket, ids[:2]).context
        self.assertTrue(self.merge(grouped["ticket"], ids[1:]).context["error"])
        self.assertFalse(ExportBatch.objects.exists())

    def test_reject_different_units(self):
        first = self.add("PR", image=fan_photo()).items.get()
        second = self.add("PR", origin=first.equipment_id, unit="kg").items.get()
        create_demo("PR")
        self.client.force_login(self.a)
        ticket = self.preview([first.request_id, second.request_id])
        page = self.merge(ticket, [first.pk, second.pk])
        self.assertContains(page, "Different units or specifications")
        self.assertEqual(len(page.context["data"]), 2)
