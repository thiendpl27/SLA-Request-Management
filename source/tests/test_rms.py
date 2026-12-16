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
        dict(number=" 001 ") if kind == "MR" else dict(unit="pcs", category="IM02")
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


def fan_photo():
    buf = BytesIO()
    Picture.new("RGB", (32, 32)).save(buf, "PNG")
    return SimpleUploadedFile("fan.png", buf.getvalue(), content_type="image/png")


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

    def preview(self, requests, t=None):
        if Request.objects.filter(pk__in=requests, kind="PR").count() == len(requests):
            post = {f"route_{i.pk}": "PR" for req in Request.objects.filter(pk__in=requests)
                    for i in req.items.all()}
        else:
            post = dict(requests=requests, template=(t or self.t).pk)
        resp = self.client.post("/export/", post)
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
        self.client.post(f"/requests/{other.pk}/state/", {"action": "delete", "version": other.version})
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
            obj.refresh_from_db()
            self.client.force_login(self.a)
            self.assertEqual(
                self.client.post(url + "state/", dict(action=action, version=obj.version, confirm_unexported="1")).status_code, 302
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

    def test_product_model_and_admin_switch(self):
        mat = self.add(model="VB5010").items.get().material
        path = "/catalog/MR/"
        url = f"{path}{mat.pk}/status/"
        page = self.client.get(path)
        self.assertContains(page, "<th>Product Model</th><th>Material Number</th><th>Item Name</th>")
        self.assertContains(page, "<td>VB5010</td><td>001</td><td>Test</td>")
        self.assertNotContains(page, 'role="switch"')
        self.assertEqual(self.client.post(url, {"active": "0"}).status_code, 403)
        self.assertContains(self.client.get("/new/MR/"), "Product Model")
        self.assertNotContains(self.client.get("/new/PR/"), "Product Model")
        self.client.force_login(self.a)
        self.assertContains(self.client.get(path), 'aria-checked="true"')
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertEqual(self.client.post(url, {}).status_code, 400)
        for value in ("0", "0", "1"):
            self.assertRedirects(self.client.post(url + "?q=001", {"active": value}), path + "?q=001")
            mat.refresh_from_db()
            self.assertEqual(mat.active, value == "1")
            self.assertEqual(mat.editor, self.a)
            self.assertEqual(bool(self.client.get("/lookup/MR/?q=001").json()), mat.active)

    def test_new_material_is_active(self):
        self.client.force_login(self.a)
        url = "/catalog/MR/add/"
        self.assertNotContains(self.client.get(url), 'name="active"')
        values = dict(number="001", name="Cable", specification="A", model="N/A")
        self.assertRedirects(self.client.post(url, values), "/catalog/MR/")
        mat = Material.objects.get()
        self.assertTrue(mat.active)
        edit = f"/catalog/MR/{mat.pk}/"
        self.assertContains(self.client.get(edit), 'name="active"')
        self.assertRedirects(self.client.post(edit, values), "/catalog/MR/")
        mat.refresh_from_db()
        self.assertFalse(mat.active)

    def test_material_catalog_image(self):
        url = "/catalog/MR/add/"
        values = dict(number="001", name="Cable", specification="A", model="N/A", active="on")
        self.assertEqual(self.client.post(url, values).status_code, 403)
        self.client.force_login(self.a)
        self.assertContains(self.client.get(url), 'name="image"')
        self.client.post(url, dict(values, image=SimpleUploadedFile("bad.png", b"bad")))
        self.assertFalse(Material.objects.exists())
        self.assertRedirects(self.client.post(url, dict(values, image=fan_photo())), "/catalog/MR/")
        mat = Material.objects.get()
        photo = f"/photo/material/{mat.pk}/"
        self.assertContains(self.client.get("/catalog/MR/"), photo)
        self.client.post(f"/catalog/MR/{mat.pk}/", values)
        self.assertEqual(Material.objects.get().image.name, mat.image.name)
        self.client.force_login(self.u)
        self.assertEqual(self.client.get(photo).status_code, 200)
        Material.objects.update(active=False)
        self.assertEqual(self.client.get(photo).status_code, 404)
        self.client.force_login(self.a)
        self.assertRedirects(self.client.post(url, dict(values, number="002")), "/catalog/MR/")
        self.assertFalse(Material.objects.get(number="002").image)

    def test_material(self):
        obj = self.add()
        self.add(specification="B")
        self.assertEqual(Material.objects.get().number, "001")
        self.assertEqual(
            self.client.get("/lookup/MR/?q=001&exact=1").json()[0]["specification"], "A"
        )
        Material.objects.update(specification="C")
        self.assertEqual(obj.items.get().specification, "A")

    def test_equipment_identity(self):
        first = self.add("PR", brand="Koonie", model="F491", image=fan_photo()).items.get()
        self.client.force_login(self.b)
        other = self.add("PR", brand=" koonie ", model="f491", image=fan_photo(),
                         specification="Wow").items.get()
        self.assertEqual(other.equipment_id, first.equipment_id)
        self.assertEqual(other.specification, "Wow")
        self.assertEqual(Equipment.objects.get().specification, "A")
        self.assertEqual(other.equipment.creator, self.u)
        self.assertNotEqual(other.image.name, first.image.name)
        for brand, model in [("Koonie", "F492"), ("Other", "F491")]:
            line = self.add("PR", origin=first.equipment_id, brand=brand, model=model, image=fan_photo()).items.get()
            self.assertEqual((line.equipment.brand, line.equipment.model), (brand, model))
        self.assertEqual(Equipment.objects.count(), 3)
        self.client.force_login(self.a)
        page = self.client.post("/catalog/PR/add/", dict(name="Fan", model="F491",
            brand="Koonie", category="IM02", specification="X", unit="pcs", active="on"))
        self.assertContains(page, "Equipment already exists")
        self.assertEqual(Equipment.objects.count(), 3)

    def test_missing_identity(self):
        self.add("PR", image=fan_photo())
        self.add("PR", image=fan_photo(), model="", brand="N/A")
        self.add("PR", image=fan_photo(), name="Different")
        self.assertEqual(Equipment.objects.count(), 2)

    def test_purchase_lookup_only_matches_item_name(self):
        for name in ("Storage Cabinet", "Wired Mouse"):
            Equipment.objects.create(name=name, creator=self.u, editor=self.u,
                                     model="CA", brand="CA", category="CA",
                                     specification="Cable")
        for q in ("ca", " CA ", "bin"):
            rows = self.client.get("/lookup/PR/", {"q": q}).json()
            self.assertEqual([item["name"] for item in rows], ["Storage Cabinet"])
        self.assertEqual(self.client.get("/lookup/PR/?q=").json(), [])
        self.assertContains(self.client.get("/catalog/PR/?q=ca"), "Wired Mouse")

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
        ticket = self.preview([item.request_id], t=create_demo("PR"))
        self.assertEqual(
            self.client.post("/export/", {"ticket": ticket}).status_code, 302
        )
        wb = load_workbook(
            self.root / "exported_files" / ExportBatch.objects.get().path
        )
        self.assertEqual(len(wb.active._images), 1)
        self.assertEqual(wb.active["K3"].value.date(), item.rfq)

    def test_export(self):
        ids = [self.add(name="=1+1").pk for _ in range(3)]
        self.client.force_login(self.a)
        ticket = self.preview(ids)
        for code in (302, 400):
            self.assertEqual(
                self.client.post("/export/", {"ticket": ticket}).status_code, code
            )
        batch = ExportBatch.objects.get()
        self.assertEqual(batch.rows.count(), 3)
        self.assertEqual(ExportRowSource.objects.count(), 3)
        ws = load_workbook(self.root / "exported_files" / batch.path).active
        self.assertEqual([c.value for c in ws[3]], [1, "001", "=1+1", "N/A", "A", 10])
        self.assertEqual(ws["C3"].data_type, "s")
        self.assertEqual(ws["F4"].value, 10)
        self.assertEqual(self.client.get("/history/").status_code, 200)
        resp = self.client.get(f"/history/{batch.pk}/")
        self.assertEqual(resp.status_code, 200)
        list(resp.streaming_content)
        self.assertEqual(ExportBatch.objects.count(), 1)

    def test_history_search(self):
        from django.utils.timezone import localtime

        self.client.force_login(self.a)
        for path in ["private-folder/Alpha.xlsx", "second/Beta.xlsx"]:
            batch = ExportBatch.objects.create(
                admin=self.a, template=self.t, path=path, count=1
            )
        page = self.client.get("/history/?all=1")
        self.assertEqual(page.content.count(b"<th") - page.content.count(b"<thead"), 3)
        self.assertNotContains(page, "<details")
        self.assertNotContains(page, "private-folder")
        self.assertLess(
            page.content.index(b"Beta.xlsx"), page.content.index(b"Alpha.xlsx")
        )
        self.assertContains(
            page, localtime(batch.created).strftime("%d/%m/%Y %H:%M:%S")
        )
        result = self.client.get("/history/", {"q": " ALph "})
        self.assertContains(result, "Alpha.xlsx")
        self.assertNotContains(result, "Beta.xlsx")
        self.assertContains(
            self.client.get("/history/", {"q": "private-folder"}), "No results"
        )

    def test_history_time_range(self):
        from datetime import datetime
        from django.utils.timezone import make_aware

        self.client.force_login(self.a)
        for i, time in enumerate(["07:59:59", "08:00:00", "09:10:59", "11:00:00"]):
            batch = ExportBatch.objects.create(
                admin=self.a, template=self.t, path=f"dir/File{i}.xlsx", count=1
            )
            when = make_aware(datetime.fromisoformat("2026-12-12T" + time))
            ExportBatch.objects.filter(pk=batch.pk).update(created=when)
        with patch(
            "rms.exports.timezone.now",
            return_value=make_aware(datetime(2026, 12, 12, 10, 30)),
        ):
            page = self.client.get("/history/")
            self.assertEqual(
                [v[1] for v in page.context["rows"]], ["File2.xlsx", "File1.xlsx"]
            )
            self.assertContains(page, "2026-12-12T08:00")
            self.assertContains(page, "2026-12-12T10:30")
            filters = {
                "since": "2026-12-12T09:00",
                "until": "2026-12-12T09:10",
                "q": "file",
            }
            self.assertEqual(
                len(self.client.get("/history/", filters).context["rows"]), 1
            )
            self.assertEqual(
                len(
                    self.client.get(
                        "/history/", filters | {"all": "1", "q": "file0"}
                    ).context["rows"]
                ),
                1,
            )
            self.assertTrue(
                self.client.get(
                    "/history/", filters | {"until": "2026-12-11T10:00"}
                ).context["warning"]
            )
        with patch(
            "rms.exports.timezone.now",
            return_value=make_aware(datetime(2026, 12, 12, 7)),
        ):
            self.assertContains(self.client.get("/history/"), "Before 08:00")

    def test_whole_request(self):
        obj = self.add()
        line = obj.items.get()
        line.pk = None
        line.save()
        self.client.force_login(self.a)
        ticket = self.preview([obj.pk])
        with patch("rms.excel.generate", side_effect=OSError):
            self.assertEqual(
                self.client.post("/export/", {"ticket": ticket}).status_code, 500
            )
        self.assertFalse(ExportBatch.objects.exists())
        self.client.post("/export/", {"ticket": ticket})
        obj.refresh_from_db()
        self.assertTrue(obj.exported)
        self.assertEqual(ExportRowSource.objects.count(), 2)
        self.assertFalse(obj.editable)
        self.assertEqual(obj.status, "IN_PROGRESS")
        self.client.force_login(self.u)
        self.assertEqual(
            self.client.post(f"/requests/{obj.pk}/edit/", data()).status_code, 403
        )

    def test_settings_template_only(self):
        obj = self.add()
        self.client.force_login(self.a)
        self.assertNotContains(self.client.get("/export/?kind=MR"), 'name="template"')
        response = self.client.post("/export/", {"requests": [obj.pk], "template": "invalid"})
        self.assertEqual(response.context["t"], self.t)
        ticket = response.context["ticket"]
        self.t.pk = None
        self.t.version = "next"
        self.t.save()
        self.assertEqual(self.client.post("/export/", {"ticket": ticket}).status_code, 400)
        preview = self.client.post("/export/", {"requests": [obj.pk]})
        self.assertEqual(preview.context["t"], self.t)

    def test_draft_export(self):
        i = self.add(action="draft").items.get()
        self.client.force_login(self.a)
        self.assertEqual(
            self.client.post(
                "/export/", dict(template=self.t.pk, requests=[i.request_id])
            ).status_code,
            400,
        )

    def test_only_pending_and_unchanged(self):
        obj = self.add()
        self.client.force_login(self.a)
        ticket = self.preview([obj.id])
        for state in ("IN_PROGRESS", "COMPLETED"):
            Request.objects.filter(pk=obj.pk).update(status=state)
            page = self.client.post("/export/", {"requests": [obj.pk], "template": self.t.pk})
            self.assertEqual(page.status_code, 400)
        Request.objects.filter(pk=obj.pk).update(status="PENDING", version=10)
        self.assertEqual(self.client.post("/export/", {"ticket": ticket}).status_code, 400)
        self.assertFalse(ExportBatch.objects.exists())

    def test_last_admin(self):
        self.client.force_login(self.a)
        self.client.post(
            f"/catalog/users/{self.a.pk}/",
            dict(username="003", full_name="Test", role="USER", department="SLA"),
        )
        self.a.refresh_from_db()
        self.assertTrue(self.a.admin and self.a.is_active)

    def test_settings_confirm(self):
        from openpyxl import Workbook
        from rms.excel import generate
        from rms.template_admin import current

        wb = Workbook()
        ws = wb.active
        ws.title = "Material"
        ws.append(["TEST"])
        ws.append(["Quantity/Số lượng", "Material Number/Mã liệu", None, "Model",
                   "Specification/Thông số", "Material name/Tên liệu", "Item No."])
        buf = BytesIO()
        wb.save(buf)
        raw = buf.getvalue()
        def upload():
            return self.client.post("/settings/", {
                "kind": "MR", "workbook": SimpleUploadedFile("test.xlsx", raw)
            })

        url = "/settings/template/MR/"
        self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(upload().status_code, 403)
        items = [self.add(number=n).items.get() for n in ["001", "002"]]
        self.client.force_login(self.a)
        old = b"".join(self.client.get(url).streaming_content)
        response = upload()
        self.assertEqual(current("MR"), self.t)
        form = response.context["mapping"]
        payload = {k: field.initial for k, field in form.fields.items()}
        self.assertEqual(payload, dict(start=3, quantity="A", number="B", model="D",
                                       specification="E", name="F", index="G"))
        payload.update(activate=1, upload_token=response.context["upload_token"])
        self.assertEqual(self.client.post("/settings/", dict(payload, model="A")).status_code, 200)
        self.assertEqual(current("MR"), self.t)
        self.assertEqual(self.client.post("/settings/", payload).status_code, 302)
        self.assertEqual(b"".join(self.client.get(url).streaming_content), raw)
        self.assertEqual((self.root / "excel_templates" / self.t.path).read_bytes(), old)
        path = generate(current("MR"), compute(items))
        output = load_workbook(self.root / "exported_files" / path)["Material"]
        self.assertEqual([c.value for c in output[3]], [10, "001", None, "N/A", "A", "Test", 1])
        self.assertEqual(output["B4"].value, "002")
        self.assertEqual(output["G4"].value, 2)
        self.assertEqual(b"".join(self.client.get(url).streaming_content), raw)

    def test_bad_upload_keeps_current(self):
        self.client.force_login(self.a)
        for name in ("x.xlsx", "x.exe"):
            page = self.client.post("/settings/", {
                "kind": "MR", "workbook": SimpleUploadedFile(name, b"invalid")
            })
            self.assertContains(page, "blank .xlsx template")
        self.assertEqual(type(self.t).objects.count(), 1)

    def test_purchase_template(self):
        from rms.template_admin import current
        from rms.excel import generate
        item = self.add("PR", image=self.photo()).items.get()
        self.client.force_login(self.a)
        original = create_demo("PR")
        raw = b"".join(self.client.get("/settings/template/PR/").streaming_content)
        response = self.client.post("/settings/", {
            "kind": "PR", "workbook": SimpleUploadedFile("purchase.xlsx", raw)
        })
        form = response.context["mapping"]
        payload = {k: field.initial for k, field in form.fields.items()}
        payload.update(activate=1, upload_token=response.context["upload_token"])
        self.assertEqual(self.client.post("/settings/", payload).status_code, 302)
        self.assertNotEqual(current("PR"), original)
        path = generate(current("PR"), compute([item]))
        ws = load_workbook(self.root / "exported_files" / path).active
        self.assertEqual(len(ws._images), 1)
        self.assertEqual(ws._images[0].anchor._from.col, 6)
        self.assertEqual(ws["E3"].value, "Test")
        self.assertEqual(ws["K3"].value.date(), item.rfq)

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

    def photo(self):
        buf = BytesIO()
        Picture.new("RGB", (30, 30)).save(buf, "PNG")
        return SimpleUploadedFile("item.png", buf.getvalue(), content_type="image/png")

    def test_required_photo_per_purchase_line(self):
        payload = data("PR", image=self.photo())
        payload["form-TOTAL_FORMS"] = 2
        payload.update({k.replace("-0-", "-1-"): v for k, v in data("PR").items() if "-0-" in k})
        response = self.client.post("/new/PR/", payload)
        self.assertContains(response, "An equipment photo is required")
        self.assertFalse(Request.objects.exists())
        self.assertFalse(Equipment.objects.exists())
        self.assertEqual(self.add("PR", action="draft").status, "DRAFT")

    def test_material_photo_optional(self):
        self.assertFalse(self.add().items.get().image)
        item = self.add(image=self.photo()).items.get()
        self.assertTrue(Path(item.image.path).is_file())
        self.assertEqual(item.purpose, "Lab")

    def test_mixed_unit(self):
        items = [self.add("PR", unit=unit, image=self.photo()).items.get() for unit in ("pcs", "kg")]
        self.assertEqual([v["unit"] for _, v in compute(items)], ["pcs", "kg"])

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
    def tearDown(self):
        with connections["default"].cursor() as cursor:
            for store in ("admin_account", "user_account"):
                cursor.execute(f"DELETE FROM {store}.accounts")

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

    def test_same_equipment(self):
        jobs = [(u, "/new/PR/", data("PR", brand="Koonie", model="F491", image=fan_photo()))
                for u in (self.u, self.b)]
        self.assertEqual(self.race(jobs), [302, 302])
        self.assertEqual(Equipment.objects.count(), 1)
        self.assertEqual(Request.objects.count(), 2)

    def test_concurrent_draft_submissions(self):
        jobs = []
        for user in (self.u, self.b):
            self.client.force_login(user)
            draft = self.add(action="draft")
            self.assertIsNone(draft.serial)
            jobs.append((user, f"/requests/{draft.pk}/edit/", {**data(), "form-INITIAL_FORMS": 1}))
        self.assertEqual(self.race(jobs), [302, 302])
        rows = Request.objects.order_by("submitted", "serial")
        self.assertEqual([row.code for row in rows], ["MR-00001", "MR-00002"])

    def test_same_code(self):
        self.assertEqual(
            self.race([(u, "/new/MR/", data()) for u in (self.u, self.b)]), [302, 302]
        )
        self.assertEqual(Material.objects.count(), 1)
        self.assertEqual(Request.objects.count(), 2)

        self.assertEqual(sorted(r.code for r in Request.objects.all()), ["MR-00001", "MR-00002"])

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
            jobs.append((user, "/export/", dict(ticket=self.preview([i.request_id]))))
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
