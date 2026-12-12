import tempfile
import uuid
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
from threading import Barrier
from unittest.mock import patch

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connections
from django.test import Client, TestCase, TransactionTestCase
from openpyxl import load_workbook
from PIL import Image as Picture

from rms.excel import compute, create_demo
from rms.models import Equipment, ExportBatch, ExportRowSource, Material, Request, User


def data(kind="MR", action="submit", **kw):
    values = dict(
        name="Test", quantity="10", specification="A", purpose="Lab", model="N/A"
    )
    values.update(
        dict(number=" 001 ") if kind == "MR" else dict(unit="pcs", category="Tools")
    )
    values.update(kw)
    return {
        "form-TOTAL_FORMS": "1",
        "form-INITIAL_FORMS": "0",
        "token": str(uuid.uuid4()),
        "version": "1",
        "action": action,
        **{"form-0-" + k: v for k, v in values.items()},
    }


class Setup:
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for f in ["excel_templates", "exported_files"]:
            (self.root / f).mkdir()
        self.enterContext(
            self.settings(BASE_DIR=self.root, MEDIA_ROOT=self.root / "media")
        )
        cache.clear()
        self.password = uuid.uuid4().hex
        self.u = User.objects.create_user("001", password=self.password)
        self.b = User.objects.create_user("002")
        self.a = User.objects.create_user("003", role="ADMIN")
        self.client.force_login(self.u)
        self.t = create_demo("MR")

    def add(self, k="MR", **kw):
        resp = self.client.post("/new/" + k + "/", data(k, **kw))
        self.assertEqual(resp.status_code, 302, resp.content[-800:])
        return Request.objects.latest("id")

    def preview(self, items, groups="[]", t=None):
        resp = self.client.post(
            "/export/", dict(items=items, groups=groups, template=(t or self.t).pk)
        )
        self.assertEqual(resp.status_code, 200, resp.content[:200])
        return resp.context["ticket"]


class Flow(Setup, TestCase):
    def test_auth(self):
        self.client.logout()
        for password, code in [("bad", 200), (self.password, 302)]:
            self.assertEqual(
                self.client.post(
                    "/login/", dict(username="001", password=password)
                ).status_code,
                code,
            )
        self.u.is_active = False
        self.u.save()
        self.assertEqual(
            self.client.post(
                "/login/", dict(username="001", password=self.password)
            ).status_code,
            200,
        )
        self.assertEqual(self.client.get("/").status_code, 302)

    def test_rate(self):
        for i in range(16):
            res = self.client.post("/login/", {})
        self.assertEqual(res.status_code, 429)

    def test_pages(self):
        obj = self.add()
        for user in [self.u, self.a]:
            self.client.force_login(user)
            for path in [
                "",
                "new/PR/",
                "new/MR/",
                "requests/",
                f"requests/{obj.pk}/",
                "catalog/PR/",
                "catalog/MR/",
                "profile/",
            ]:
                self.assertEqual(self.client.get("/" + path).status_code, 200, path)
            for path in [
                "settings/",
                "export/",
                "history/",
                "catalog/users/",
                "catalog/users/add/",
                "catalog/PR/add/",
                "catalog/MR/add/",
            ]:
                self.assertEqual(
                    self.client.get("/" + path).status_code,
                    200 if user.admin else 403,
                    path,
                )

    def test_access(self):
        obj = self.add()
        self.client.force_login(self.b)
        for path in ["", "edit/", "state/"]:
            self.assertEqual(
                self.client.post(f"/requests/{obj.pk}/" + path, data()).status_code, 404
            )
        for path in ["export/", "history/1/", "catalog/MR/add/", "catalog/PR/1/"]:
            self.assertEqual(self.client.post("/" + path).status_code, 403)

    def test_draft(self):
        obj = self.add(action="draft", name="", purpose="", quantity="")
        url = f"/requests/{obj.pk}/"
        self.assertFalse(Material.objects.exists())
        self.assertEqual(self.client.get(url + "edit/").status_code, 200)
        self.client.post(url + "edit/", data(action="draft"))
        self.assertFalse(Material.objects.exists())
        self.client.post(
            url + "edit/", {**data(), "version": 2, "form-INITIAL_FORMS": 1}
        )
        self.assertTrue(Material.objects.exists())
        other = self.add(action="draft")
        self.client.post(f"/requests/{other.pk}/state/", {"action": "delete"})
        self.assertEqual(Request.objects.count(), 1)

    def test_pending(self):
        obj = self.add()
        url = f"/requests/{obj.pk}/"
        for action in ("delete", "cancel", "start"):
            self.assertEqual(
                self.client.post(url + "state/", dict(action=action)).status_code, 403
            )
        self.assertEqual(
            self.client.post(url + "edit/", data(name="Changed")).status_code, 302
        )
        self.assertEqual(self.client.post(url + "edit/", data()).status_code, 409)
        self.assertEqual(obj.items.get().name, "Changed")
        self.assertEqual(Material.objects.get().name, "Test")
        for action in ["start", "complete"]:
            self.client.force_login(self.a)
            self.assertEqual(
                self.client.post(url + "state/", dict(action=action)).status_code, 302
            )
            self.client.force_login(self.u)
            self.assertEqual(self.client.post(url + "edit/", data()).status_code, 403)

    def test_empty(self):
        for d in [
            data(quantity="-1"),
            data(quantity="0"),
            data(name=""),
            {**data(), "form-TOTAL_FORMS": "0"},
        ]:
            self.assertEqual(self.client.post("/new/MR/", d).status_code, 200)
        self.assertFalse(Request.objects.exists())

    def test_material(self):
        obj = self.add()
        self.add(specification="B")
        self.assertEqual(Material.objects.get().number, "001")
        self.assertEqual(
            self.client.get("/lookup/MR/?q=001&exact=1").json()[0]["specification"], "A"
        )
        Material.objects.update(specification="C")
        self.assertEqual(obj.items.get().specification, "A")

    def test_equipment(self):
        buf = BytesIO()
        Picture.new("RGB", (32, 32)).save(buf, "PNG")
        obj = self.add(
            "PR",
            image=SimpleUploadedFile("x.png", buf.getvalue(), content_type="image/png"),
        )
        eq = Equipment.objects.get()
        self.assertEqual(self.client.get("/lookup/PR/?q=Test").json()[0]["id"], eq.pk)
        self.add("PR", origin=str(eq.pk), name="Other")
        self.assertEqual(Equipment.objects.get().name, "Test")
        Equipment.objects.update(image="", name="New")
        item = obj.items.get()
        self.assertEqual(item.name, "Test")
        self.assertTrue(Path(item.image.path).exists())
        self.client.force_login(self.a)
        ticket = self.preview([item.id], t=create_demo("PR"))
        self.assertEqual(
            self.client.post("/export/", {"ticket": ticket}).status_code, 302
        )
        wb = load_workbook(
            self.root / "exported_files" / ExportBatch.objects.get().path
        )
        self.assertEqual(len(wb.active._images), 1)
        self.assertIsNone(wb.active["K3"].value)

    def test_export(self):
        ids = [self.add(name="=1+1").items.get().id for _ in range(3)]
        self.client.force_login(self.a)
        ticket = self.preview(ids, str([ids[:2]]))
        for code in (302, 400):
            self.assertEqual(
                self.client.post("/export/", {"ticket": ticket}).status_code, code
            )
        batch = ExportBatch.objects.get()
        self.assertEqual(batch.rows.count(), 2)
        self.assertEqual(ExportRowSource.objects.count(), 3)
        ws = load_workbook(self.root / "exported_files" / batch.path).active
        self.assertEqual([c.value for c in ws[3]], [1, "001", "=1+1", "N/A", "A", 20])
        self.assertEqual(ws["C3"].data_type, "s")
        self.assertEqual(ws["F4"].value, 10)
        self.assertEqual(self.client.get("/history/").status_code, 200)
        resp = self.client.get(f"/history/{batch.pk}/")
        self.assertEqual(resp.status_code, 200)
        list(resp.streaming_content)
        self.assertEqual(ExportBatch.objects.count(), 1)

    def test_partial(self):
        obj = self.add()
        line = obj.items.get()
        line.pk = None
        line.save()
        self.client.force_login(self.a)
        ticket = self.preview([line.pk])
        with patch("rms.excel.generate", side_effect=OSError):
            self.assertEqual(
                self.client.post("/export/", {"ticket": ticket}).status_code, 500
            )
        self.assertFalse(ExportBatch.objects.exists())
        self.client.post("/export/", {"ticket": ticket})
        obj.refresh_from_db()
        self.assertFalse(obj.exported)
        self.assertFalse(obj.editable)
        self.assertEqual(obj.status, "IN_PROGRESS")
        self.client.force_login(self.u)
        self.assertEqual(
            self.client.post(f"/requests/{obj.pk}/edit/", data()).status_code, 403
        )

    def test_draft_export(self):
        i = self.add(action="draft").items.get()
        self.client.force_login(self.a)
        self.assertEqual(
            self.client.post(
                "/export/", dict(template=self.t.pk, items=[i.id])
            ).status_code,
            400,
        )

    def test_unmerge(self):
        items = [self.add().items.get() for _ in range(2)]
        groups = [[i.id for i in items]]
        self.assertEqual(len(compute(items, groups)), 1)
        self.assertEqual(len(compute(items, [])), 2)
        items[0].specification = "B"
        with self.assertRaises(ValueError):
            compute(items, groups)

    def test_last_admin(self):
        self.client.force_login(self.a)
        self.client.post(
            f"/catalog/users/{self.a.pk}/",
            dict(username="003", full_name="Test", role="USER", department="SLA"),
        )
        self.a.refresh_from_db()
        self.assertTrue(self.a.admin and self.a.is_active)

    def test_settings_confirm(self):
        import json

        self.client.force_login(self.a)
        payload = dict(
            kind="MR",
            version="DEMO2",
            path=self.t.path,
            mapping=json.dumps(self.t.mapping),
        )
        response = self.client.post("/settings/", payload)
        payload["confirm"] = response.context["confirm"]
        self.assertTrue(payload["confirm"])
        self.assertEqual(self.client.post("/settings/", payload).status_code, 302)
        self.assertTrue(type(self.t).objects.filter(version="DEMO2").exists())

    def test_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.u)
        self.assertEqual(client.post("/new/MR/", data()).status_code, 403)

    def test_upload_and_private_photo(self):
        bad = SimpleUploadedFile("demo.jpg", b"invalid", content_type="image/jpeg")
        self.assertEqual(
            self.client.post("/new/PR/", data("PR", image=bad)).status_code, 200
        )
        self.assertFalse(Request.objects.exists())
        buf = BytesIO()
        Picture.new("RGB", (30, 30)).save(buf, "PNG")
        obj = self.add(
            "PR",
            action="draft",
            image=SimpleUploadedFile("x.png", buf.getvalue(), content_type="image/png"),
        )
        self.assertFalse(Equipment.objects.exists())
        old = obj.items.get()
        path = old.image.name
        self.client.force_login(self.b)
        self.assertEqual(self.client.get(f"/photo/item/{old.pk}/").status_code, 404)
        self.client.force_login(self.u)
        payload = data("PR")
        payload["form-INITIAL_FORMS"] = 1
        self.assertEqual(
            self.client.post(f"/requests/{obj.pk}/edit/", payload).status_code, 302
        )
        self.assertEqual(obj.items.get().image.name, path)
        self.assertEqual(Equipment.objects.get().image.name, path)

    def test_temporary(self):
        from rms.models import AuditLog

        self.client.force_login(self.a)
        password = uuid.uuid4().hex
        result = self.client.post(
            "/catalog/users/add/",
            dict(
                username="TMP",
                full_name="Temporary Tester",
                department="SLA",
                role="USER",
                password_new=password,
                is_active="on",
            ),
        )
        self.assertEqual(result.status_code, 302)
        self.assertNotIn(password, str(list(AuditLog.objects.values())))
        self.client.force_login(User.objects.get(username="TMP"))
        self.assertEqual(self.client.get("/new/PR/").url, "/profile/")
        new = uuid.uuid4().hex
        self.assertEqual(
            self.client.post(
                "/profile/",
                dict(old_password=password, new_password1=new, new_password2=new),
            ).status_code,
            302,
        )
        self.assertEqual(self.client.get("/new/PR/").status_code, 200)

    def test_mixed_unit(self):
        items = [self.add("PR", unit=unit).items.get() for unit in ("pcs", "kg")]
        with self.assertRaises(ValueError):
            compute(items, [[i.id for i in items]])

    def test_multi(self):
        payload = data()
        payload["form-TOTAL_FORMS"] = 2
        payload.update(
            {
                key.replace("-0-", "-1-"): value
                for key, value in data(number="002").items()
                if "-0-" in key
            }
        )
        self.assertEqual(self.client.post("/new/MR/", payload).status_code, 302)
        self.assertEqual(Request.objects.get().items.count(), 2)
        self.assertEqual(Material.objects.count(), 2)


class Concurrent(Setup, TransactionTestCase):
    def race(self, jobs):
        barrier = Barrier(2)

        def run(job):
            client = Client()
            client.force_login(job[0])
            barrier.wait(timeout=10)
            try:
                return client.post(*job[1:]).status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(2) as pool:
            return sorted(pool.map(run, jobs))

    def test_same_code(self):
        self.assertEqual(
            self.race([(u, "/new/MR/", data()) for u in (self.u, self.b)]), [302, 302]
        )
        self.assertEqual(Material.objects.count(), 1)
        self.assertEqual(Request.objects.count(), 2)

    def test_double_click(self):
        self.assertEqual(self.race([(self.u, "/new/MR/", data())] * 2), [302, 302])
        self.assertEqual(Request.objects.count(), 1)

    def test_export_race(self):
        i = self.add().items.get()
        jobs = []
        self.b.role = "ADMIN"
        self.b.save()
        for user in [self.a, self.b]:
            self.client.force_login(user)
            jobs.append((user, "/export/", dict(ticket=self.preview([i.pk]))))
        self.assertEqual(self.race(jobs), [302, 400])
        self.assertEqual(ExportBatch.objects.count(), 1)

    def test_edit_race(self):
        obj = self.add()
        url = f"/requests/{obj.pk}/"
        codes = self.race(
            [
                (self.a, url + "state/", {"action": "start"}),
                (self.u, url + "edit/", data(name="B")),
            ]
        )
        self.assertIn(codes, [[302, 302], [302, 403]])
        obj.refresh_from_db()
        self.assertEqual(obj.status, "IN_PROGRESS")
