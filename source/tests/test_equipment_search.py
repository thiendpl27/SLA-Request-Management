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
        self.assertEqual(self.results("creator", "0012", active="0"), ["Old fan"])
        page = self.client.get("/catalog/PR/?active=0")
        self.assertContains(page, "field=creator&amp;q=0012&amp;active=0")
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
            self.assertContains(page, 'scope="col"', count=14)
            self.assertContains(page, '<th scope="col">Specification</th>\n        <th scope="col">Image</th>')
            for value in ("Cooling fan", "Cooling", "Koonie", "F491", "pcs", "Demo Editor"):
                self.assertContains(page, f"<td>{value}</td>")
            self.assertContains(page, f'src="/photo/master/{item.pk}/"')
            self.assertContains(page, "Demo Creator")
            self.assertContains(page, f'href="/new/PR/?item={item.pk}"')
            self.assertEqual(f'href="{item.pk}/"' in page.content.decode(), user.admin)
            self.assertContains(self.client.get("/catalog/PR/?q=missing"), 'colspan="14"')
