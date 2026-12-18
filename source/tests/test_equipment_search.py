from django.test import TestCase
from rms.models import Equipment, User


class EquipmentSearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user("0012")
        cls.admin = User.objects.create_user("12", role="ADMIN")
        for name, model, creator, active in [
            ("Cooling fan", "F491", cls.owner, True),
            ("F491 case", "Fan-1", cls.admin, True),
            ("Old fan", "F491", cls.owner, False),
        ]:
            Equipment.objects.create(name=name, model=model, creator=creator,
                                     editor=cls.admin, active=active)

    def results(self, field, q, **params):
        response = self.client.get("/catalog/PR/", dict(field=field, q=q, **params))
        return [item.name for item in response.context["rows"]]

    def test_search_columns(self):
        for user in (self.owner, self.admin):
            self.client.force_login(user)
            self.assertEqual(self.results("name", " f49 ", active="1"), ["F491 case"])
            self.assertEqual(self.results("model", "f49", active="1"), ["Cooling fan"])
            self.assertEqual(self.results("creator", "12"), ["F491 case"])
            self.assertEqual(self.results("creator", " 0012 ", active="1"), ["Cooling fan"])
            self.assertEqual(self.results("", "0012", active="1"), ["Cooling fan"])

    def test_status_and_creator_link(self):
        self.client.force_login(self.owner)
        self.assertEqual(self.results("creator", "0012", active="0"), ["Cooling fan"])
        self.client.force_login(self.admin)
        self.assertEqual(self.results("creator", "0012", active="0"), ["Cooling fan"])
        page = self.client.get("/catalog/PR/?active=0")
        self.assertContains(page, "field=creator&amp;q=0012")
        self.assertNotContains(self.client.get("/catalog/MR/"), 'name="field"')

    def test_separate_equipment_columns(self):
        self.owner.full_name = "Demo Creator"
        self.owner.save()
        self.admin.full_name = "Demo Editor"
        self.admin.save()
        item = Equipment.objects.get(name="Cooling fan")
        Equipment.objects.filter(pk=item.pk).update(
            category="Cooling", brand="Koonie", specification="USB 5V",
            image="sample.jpg", unit="pcs",
        )
        for user in (self.owner, self.admin):
            self.client.force_login(user)
            page = self.client.get("/catalog/PR/?field=name&q=Cooling")
            self.assertContains(page, 'scope="col"', count=10)
            self.assertContains(page, '<th scope="col" class="text-center">Current Stock</th>\n        <th scope="col">Unit</th>')
            for value in ("Cooling fan", "Cooling", "Koonie", "F491", "pcs"):
                self.assertContains(page, f"<td>{value}</td>")
            self.assertContains(page, f'src="/photo/master/{item.pk}/"')
            self.assertEqual('class="catalog-action"' in page.content.decode(), user.admin)
            self.assertContains(page, "Demo Creator")
            self.assertContains(page, f'href="/new/PR/?item={item.pk}"')
            self.assertEqual(f'href="{item.pk}/"' in page.content.decode(), user.admin)
            self.assertContains(self.client.get("/catalog/PR/?q=missing"), 'colspan="10"')

    def test_admin_remove_preserves_requests(self):
        from rms.models import Request
        eq = Equipment.objects.get(name="Cooling fan")
        req = Request.objects.create(owner=self.owner, kind="PR", status="PENDING")
        item = req.items.create(name=eq.name, equipment=eq, quantity=2)
        url = f"/catalog/PR/{eq.pk}/delete/"
        self.client.force_login(self.owner)
        self.assertEqual(self.client.post(url).status_code, 403)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertRedirects(self.client.post(url), "/catalog/PR/")
        self.assertNotIn(eq.name, self.results("name", "Cooling"))
        item.refresh_from_db()
        self.assertEqual(item.equipment.name, eq.name)
        self.assertEqual(self.client.get(f"/new/PR/?item={eq.pk}").status_code, 404)

    def test_inventory_fields_in_both_catalogs(self):
        from rms.models import Material
        for kind, model, extra in [
            ("PR", Equipment, dict(category="IM02", brand="Demo")),
            ("MR", Material, dict(number="00081")),
        ]:
            path = f"/catalog/{kind}/"
            self.client.force_login(self.admin)
            data = dict(name="Valve", model="V3", specification="Hidden specification",
                        unit="pcs", active="on", **extra)
            self.assertRedirects(self.client.post(path+"add/", data), path)
            obj = model.objects.get(name="Valve")
            self.assertIsNone(obj.stock)
            edit = f"{path}{obj.pk}/"
            for url in (path + "add/", path):
                page = self.client.get(url)
                self.assertContains(page, 'type="text" name="stock"')
                self.assertContains(page, 'inputmode="decimal"')
            self.assertNotContains(self.client.get(edit), 'name="stock"')
            self.assertNotContains(self.client.get(edit), 'name="active"')
            self.assertNotContains(page, '>Status</th>')
            self.assertContains(page, 'class="stock-edit"')
            for stock in ("2.125", "0"):
                self.assertRedirects(self.client.post(edit+"stock/", dict(revision=obj.updated.isoformat(), stock=stock)), path)
                obj.refresh_from_db()
                self.assertEqual(float(obj.stock), float(stock))
            self.client.force_login(self.owner)
            self.assertEqual(self.client.post(edit, dict(data, stock=50)).status_code, 403)
            page = self.client.get(path)
            self.assertContains(page, 'class="text-danger">0</strong>')
            self.assertContains(page, 'class="text-center">Current Stock</th>')
            self.assertContains(page, 'class="stock-edit"')
            self.assertContains(page, f'value="{obj.updated.isoformat()}"')
            url = edit + "stock/"
            payload = {"revision": obj.updated.isoformat(), "stock": "2.125", "name": "Changed"}
            self.assertRedirects(self.client.post(url, payload), path)
            self.client.post(url, dict(payload, stock="99"))
            obj.refresh_from_db()
            self.assertEqual(float(obj.stock), 2.125)
            self.assertEqual(obj.name, "Valve")
            self.assertEqual(obj.editor, self.owner)
            for bad in ("-1", "", "1.2345"):
                self.client.post(url, {"revision": obj.updated.isoformat(), "stock": bad})
                obj.refresh_from_db()
                self.assertEqual(float(obj.stock), 2.125)
            self.assertContains(page, "<td>pcs</td>")
            self.assertNotContains(page, "Hidden specification")
            for label in ("Created", "Updated", "Updated by", "Specification"):
                self.assertNotContains(page, f">{label}</th>")
