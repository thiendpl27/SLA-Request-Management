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
    def test_admin_excel_shortcut_only_opens_current_request(self):
        for kind in ("PR", "MR"):
            self.client.force_login(self.u)
            args = {"image": fan_photo()} if kind == "PR" else {}
            obj = self.add(kind, **args)
            self.add(kind, **({"image": fan_photo()} if kind == "PR" else {}))
            path = f"/requests/{obj.pk}/"
            link = f'class="btn btn-light" href="/export/?kind={kind}&amp;id={obj.pk}"'
            self.assertNotContains(self.client.get(path), link)
            self.client.force_login(self.a)
            html = self.client.get(path).content.decode()
            self.assertLess(html.index(link), html.index("Mark as Complete"))
            page = self.client.get(f"/export/?kind={kind}&id={obj.pk}")
            self.assertEqual(list(page.context["items"]), list(obj.items.all()))
            self.assertFalse(ExportBatch.objects.exists())
        self.assertContains(self.client.get("/"), 'class="btn btn-light" href="/export/"')


    def test_photo_warning_is_not_permanently_visible(self):
        page = self.client.get("/new/PR/")
        self.assertNotContains(page, "Required on submission")
        self.assertContains(page, 'data-required="An equipment photo is required to submit."')

    def test_compact_user_detail_and_admin_owner(self):
        self.u.full_name = "Demo Owner"
        self.u.save()
        for kind in ("PR", "MR"):
            self.client.force_login(self.u)
            obj = self.add(kind, **({"image": fan_photo()} if kind == "PR" else {}))
            path = f"/requests/{obj.pk}/"
            page = self.client.get(path)
            self.assertNotContains(page, "<p>Demo Owner</p>")
            self.assertNotContains(page, " → ")
            self.assertContains(page, obj.code)
            self.client.force_login(self.a)
            self.assertContains(self.client.get(path), "<p>Demo Owner</p>")

    def test_user_filter_buttons(self):
        for path in ("/requests/", "/catalog/PR/", "/catalog/MR/"):
            page = self.client.get(path, {"q": "Fan"})
            self.assertContains(page, '<button class="btn btn-light">Search</button>')
            self.assertContains(page, '<a class="btn btn-light" href=".">Reset</a>')


    def test_missing_fields_keep_request_open_and_allow_drafts(self):
        for kind, required in [('PR', 'image'), ('MR', 'number')]:
            url = f"/new/{kind}/"
            payload = data(kind, purpose=" ", name="Training item")
            page = self.client.post(url, payload)
            self.assertContains(page, 'id="request-warning"')
            self.assertContains(page, 'value="Training item"')
            form = page.context["fs"].forms[0]
            for field in ("purpose", required):
                self.assertIn("data-required", form.fields[field].widget.attrs)
            self.assertIn("purpose", form.errors)
            self.assertFalse(Request.objects.filter(kind=kind).exists())
            payload["action"] = "draft"
            self.assertRedirects(self.client.post(url, payload), "/drafts/")
            self.assertIsNone(Request.objects.get(kind=kind).serial)

    def test_drafts_in_menu_are_private_and_unnumbered(self):
        other = Request.objects.create(kind="MR", owner=self.b)
        pr = self.add("PR", action="draft")
        url = "/drafts/"
        self.assertRedirects(self.client.post("/new/MR/", data(action="draft")), url)
        mr = Request.objects.latest("pk")
        self.assertIsNone(mr.serial)
        page = self.client.get(url)
        self.assertNotContains(page, 'class="tools filters"')
        self.assertContains(self.client.get("/requests/"), 'class="tools filters"')
        self.assertContains(page, f'href="/requests/{mr.pk}/"')
        self.assertNotContains(page, f'href="/requests/{other.pk}/"')
        self.assertContains(page, f'href="/requests/{pr.pk}/"')
        self.assertNotContains(self.client.get("/new/PR/"), f'href="/requests/{pr.pk}/"')
        self.assertNotContains(self.client.get("/drafts/?kind=PR"), f'href="/requests/{mr.pk}/"')
        edit = f"/requests/{mr.pk}/edit/"
        self.assertContains(page, f'href="{edit}"')
        self.client.post(edit, {**data(), "form-INITIAL_FORMS": 1})
        self.assertNotContains(self.client.get(url), f'href="/requests/{mr.pk}/"')
        mr.refresh_from_db()
        self.assertEqual((mr.code, mr.status), ("MR-00001", "PENDING"))
        self.client.force_login(self.a)
        drafts = [self.add(action="draft") for _ in range(4)]
        page = self.client.get(url)
        self.assertNotContains(page, 'class="tools filters"')
        self.assertContains(self.client.get("/requests/"), 'class="tools filters"')
        self.assertNotContains(page, f'href="/requests/{other.pk}/"')
        self.assertContains(page, f'href="/requests/{drafts[0].pk}/"')
        self.assertContains(page, f'href="/requests/{drafts[-1].pk}/"')
        self.assertNotContains(page, f'href="/requests/{pr.pk}/"')
        self.assertContains(page, f'href="/requests/{drafts[0].pk}/edit/"')
        for user in (self.u, self.a):
            self.client.force_login(user)
            nav = self.client.get(url).content.decode().split("</nav>")[0]
            self.assertLess(nav.index('href="/new/MR/"'), nav.index('href="/drafts/"'))
            self.assertLess(nav.index('href="/drafts/"'), nav.index('href="/requests/"'))

    def test_submit_order_across_employees(self):
        draft = self.add(action="draft")
        self.client.force_login(self.b)
        self.assertEqual(self.add().code, "MR-00001")
        self.client.force_login(self.u)
        url = f"/requests/{draft.pk}/edit/"
        self.assertEqual(self.client.post(url, data(quantity="0")).status_code, 200)
        draft.refresh_from_db()
        self.assertIsNone(draft.serial)
        self.assertEqual(self.client.post(url, {**data(), "form-INITIAL_FORMS": 1}).status_code, 302)
        draft.refresh_from_db()
        self.assertEqual(draft.code, "MR-00002")
        self.client.post(url, {**data(), "version": 2, "form-INITIAL_FORMS": 1, "form-0-purpose": "Revised"})
        draft.refresh_from_db()
        self.assertEqual(draft.version, 3)
        self.assertEqual(draft.code, "MR-00002")
        self.assertEqual(self.add().code, "MR-00003")

    def test_independent_request_codes(self):
        first = self.add("PR", image=fan_photo())
        second = self.add("PR", image=fan_photo())
        material = self.add()
        self.assertEqual([first.code, second.code, material.code],
                         ["PR-00001", "PR-00002", "MR-00001"])
        for obj in (first, material):
            page = self.client.get("/requests/", {"q": obj.code.lower()})
            self.assertEqual(list(page.context["rows"]), [obj])
            self.assertContains(self.client.get(f"/requests/{obj.pk}/"), obj.code)
        draft = self.add(action="draft")
        self.assertIsNone(draft.serial)
        draft.delete()
        self.assertEqual(self.add().code, "MR-00002")
        self.client.force_login(self.a)
        self.assertContains(self.client.get("/export/?kind=MR&all=1"), material.code)

    def test_material_actions_and_quantity(self):
        mat = self.add(model="P1").items.get().material
        edit = f"/catalog/MR/{mat.pk}/"
        use = f"/new/MR/?item={mat.pk}"
        page = self.client.get("/catalog/MR/")
        self.assertContains(page, f'href="{use}"')
        self.assertNotContains(page, f'href="{mat.pk}/"')
        self.assertEqual(self.client.get(edit).status_code, 403)
        form = self.client.get(use).context["fs"][0]
        for key in ("model", "number", "name", "specification"):
            self.assertEqual(form[key].value(), getattr(mat, key))
        self.assertEqual(form.fields["quantity"].widget.input_type, "text")
        self.assertEqual(form.fields["quantity"].widget.attrs["inputmode"], "decimal")
        self.client.force_login(self.a)
        page = self.client.get("/catalog/MR/")
        self.assertContains(page, f'href="{mat.pk}/"')
        self.assertContains(page, f'href="{use}"')
        self.assertRedirects(self.client.post(edit, dict(number="001", name="Cable",
            specification="Updated", model="P1", active="on")), "/catalog/MR/")
        self.assertEqual(self.client.get(use).context["fs"][0]["name"].value(), "Cable")
        self.assertEqual(Item.objects.get().name, "Test")
        Material.objects.update(active=False)
        self.assertNotContains(self.client.get("/catalog/MR/"), f'href="{use}"')
        self.assertEqual(self.client.get(use).status_code, 404)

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
            self.assertNotContains(listing, f'href="/requests/{obj.pk}/"')
        self.assertContains(self.client.get("/requests/?drafts=1"), f'href="/requests/{own.pk}/"')
        self.assertEqual(self.client.get(f"/requests/{draft.pk}/").status_code, 404)
        self.assertEqual(self.client.get(f"/photo/item/{draft.items.get().pk}/").status_code, 404)

    def test_exact_request_code_and_filters(self):
        obj = self.add()
        for query, expected in [(obj.code.lower(), 1), (str(obj.pk), 1),
                                (obj.code.replace("MR", "PR"), 0), ("Test", 1)]:
            self.assertEqual(len(self.client.get("/requests/", {"q": query}).context["rows"]), expected)
        self.client.force_login(self.a)
        self.assertContains(self.client.get("/requests/?since=2099-01-01"), obj.code)

    def test_my_requests_all_dates_newest_created_first(self):
        old = self.add()
        recent = self.add()
        Request.objects.filter(pk=old.pk).update(
            created=timezone.now()-timedelta(days=10), updated=timezone.now())
        for url in ("/requests/", "/requests/?since=2099-01-01"):
            page = self.client.get(url)
            self.assertEqual(list(page.context["rows"]), [recent, old])
            for name in ("since", "until"):
                self.assertNotContains(page, f'name="{name}"')
            self.assertNotContains(page, 'href="?all=1"')

    def test_daily_includes_old_submissions(self):
        obj = self.add()
        Request.objects.filter(pk=obj.pk).update(created=timezone.now() - timedelta(days=5), submitted=timezone.now() - timedelta(days=5))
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
        for _ in range(52):
            Request.objects.create(kind="MR", owner=self.u)
        self.assertEqual(len(self.client.get("/requests/?page=2").context["rows"]), 2)

    def test_legacy_lan_is_ignored_by_portable(self):
        with patch("rms.network.load", return_value={"ip": "192.168.1.5", "port": 2707}), patch("rms.network.bind") as bind:
            portable_listeners()
            bind.assert_called_once_with("127.0.0.1", 2707)


class SeparateExportRows(Setup, TestCase):
    def batch(self):
        requests = [self.add(quantity=str(q)) for q in (20, 30, 50)]
        self.client.force_login(self.a)
        return self.preview([r.pk for r in requests]), [r.items.get().pk for r in requests]

    def test_identical_materials_keep_separate_rows_and_sources(self):
        ticket, ids = self.batch()
        self.assertEqual(self.client.post("/export/", {"ticket": ticket}).status_code, 302)
        batch = ExportBatch.objects.get()
        rows = batch.rows.order_by("position")
        self.assertEqual([row.quantity for row in rows], [20, 30, 50])
        self.assertEqual([row.sources.get().item_id for row in rows], ids)
        ws = load_workbook(self.root / "exported_files" / batch.path).active
        self.assertEqual([ws[f"F{i}"].value for i in range(3, 6)], [20, 30, 50])
        self.assertEqual(self.client.post("/export/", {"ticket": ticket}).status_code, 400)

    def test_stale_preview(self):
        ticket, _ = self.batch()
        Request.objects.update(version=2)
        self.assertEqual(self.client.post("/export/", dict(ticket=ticket)).status_code, 400)
        self.assertFalse(ExportBatch.objects.exists())

    def test_history_filter_buttons_share_style(self):
        self.client.force_login(self.a)
        page = self.client.get("/history/")
        self.assertContains(page, 'class="btn btn-light"', count=3)

    def test_removed_actions_cannot_export(self):
        ticket, ids = self.batch()
        for action in ("merge", "undo", "export"):
            response = self.client.post("/export/", dict(ticket=ticket, action=action, selected=ids))
            self.assertEqual(response.status_code, 400)
        self.assertFalse(ExportBatch.objects.exists())

    def test_purchase_destinations_preview_each_item(self):
        first = self.add("PR", image=fan_photo()).items.get()
        second = self.add("PR", origin=first.equipment_id, unit="kg").items.get()
        self.client.force_login(self.a)
        for kind in ("PR", "MRO"):
            create_demo(kind)
            page = self.client.post("/export/", {f"route_{i.pk}": kind for i in (first, second)})
            self.assertEqual(len(page.context["data"]), 2)
            self.assertNotContains(page, 'name="selected"')
            self.assertNotContains(page, 'value="merge"')
            self.assertNotContains(page, 'value="undo"')
            self.assertContains(page, 'value="export"')
