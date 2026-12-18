from datetime import timedelta

from django.test import TestCase
from django.utils.timezone import now

from rms.models import Request, User


class DashboardTests(TestCase):
    def test_application_name(self):
        title = "SLA Purchase Request Management System"
        self.assertContains(self.client.get("/login/"), title)
        self.client.force_login(User.objects.create_user("employee01"))
        self.assertContains(self.client.get("/"), title)

    def test_draft_filter_only_in_my_requests(self):
        self.client.force_login(User.objects.create_user("admin01", role="ADMIN"))
        page = self.client.get("/requests/")
        self.assertNotContains(page, 'value="DRAFT"')
        for state in ("PENDING", "IN_PROGRESS", "COMPLETED", "REJECTED"):
            self.assertContains(page, f'value="{state}"')
        self.client.force_login(User.objects.create_user("employee01"))
        self.assertContains(self.client.get("/requests/?status=DRAFT"), 'value="DRAFT" selected')

    def test_unprocessed_across_days_and_owners(self):
        admin = User.objects.create_user("admin01", role="ADMIN")
        employee = User.objects.create_user("employee01")
        pending = Request.objects.create(owner=employee, kind="PR", status="PENDING",
                                         submitted=now() - timedelta(days=3))
        Request.objects.create(owner=admin, kind="MR", status="PENDING", submitted=now())
        for status in ("DRAFT", "IN_PROGRESS", "COMPLETED"):
            Request.objects.create(owner=employee, kind="MR", status=status)
        self.client.force_login(admin)
        page = self.client.get("/")
        cards = page.context["cards"]
        self.assertEqual([(k, v) for k, v, _, _ in cards], [
            ("New Request", 2), ("In Progress", 1), ("Completed", 1),
            ("Total Equipment", 0), ("Total Materials", 0)])
        self.assertContains(page, '/requests/?status=PENDING')
        for label in ("Manage Equipment", "Manage Materials", "Manage Users"):
            self.assertNotContains(page, label)
        self.client.post(f"/requests/{pending.pk}/state/", {"action": "start"})
        self.assertEqual(self.client.get("/").context["cards"][0][1], 1)
        self.client.force_login(employee)
        self.assertEqual(self.client.get("/").context["cards"][2][0], "Pending")

    def test_material_request_label(self):
        employee = User.objects.create_user("employee02")
        self.client.force_login(employee)
        item = Request.objects.create(owner=employee, kind="MR")
        self.assertContains(self.client.get("/"), "New Material Request")
        for url in ["/", "/new/MR/", "/requests/", f"/requests/{item.pk}/"]:
            page = self.client.get(url)
            self.assertContains(page, "Material Request")
            self.assertNotContains(page, "Material Requisition")
        self.client.cookies["django_language"] = "vi"
        self.assertContains(self.client.get("/"), "Tạo yêu cầu lĩnh liệu")

    def test_compact_admin_list_only(self):
        admin = User.objects.create_user("manager", role="ADMIN")
        employee = User.objects.create_user("staff")
        obj = Request.objects.create(owner=employee, kind="MR", status="PENDING")
        self.client.force_login(admin)
        response = self.client.get("/requests/?exported=1&status=PENDING")
        self.assertContains(response, obj.code)
        self.assertContains(response, "<th>", count=7)
        link = f'href="/requests/{obj.pk}/"'
        for text in ('name="exported"', '<th>Updated</th>', '<th>Export</th>',
                     'bi-chevron-right',):
            self.assertNotContains(response, text)
        self.assertContains(response, link)
        self.assertContains(response, f'data-link="/requests/{obj.pk}/"')
        self.assertContains(self.client.get("/"), link)
        self.client.force_login(employee)
        personal = self.client.get("/requests/")
        self.assertContains(personal, link)
        self.assertContains(personal, "<th>Updated</th>")

    def test_status_links_counts_and_names_for_both_roles(self):
        admin = User.objects.create_user("ADM-998", role="ADMIN", full_name="Demo Manager")
        user = User.objects.create_user("EMP-778", full_name="Test Employee", team="Team X")
        for owner in [admin, user]:
            for state in ["PENDING", "IN_PROGRESS", "COMPLETED", "DRAFT"]:
                Request.objects.create(owner=owner, kind="PR", status=state)
        for account in [admin, user]:
            self.client.force_login(account)
            dashboard = self.client.get("/")
            self.assertNotContains(dashboard, "EMP-778")
            for _, count, _, url in dashboard.context["cards"]:
                if not url:
                    continue
                self.assertContains(dashboard, f'href="{url}"')
                result = self.client.get(url)
                rows = list(result.context["rows"])
                self.assertEqual(len(rows), count)
                self.assertTrue(rows)
                if "status=" in url:
                    self.assertEqual({obj.status for obj in rows}, {url.split("=")[1]})
                if account.admin:
                    self.assertContains(result, "Test Employee")
                    self.assertNotContains(result, "Team X")
                    self.assertNotContains(result, "EMP-778")
                else:
                    self.assertTrue(all(obj.owner == user for obj in rows))
            obj = Request.objects.filter(owner=user).first()
            detail = self.client.get(f"/requests/{obj.pk}/")
            self.assertContains(detail, "Test Employee")
            self.assertNotContains(detail, "EMP-778")

    def test_all_dates_for_admin_and_daily_export(self):
        from django.utils.timezone import localdate
        from rms.models import Item

        admin = User.objects.create_user("manager-date", role="ADMIN")
        self.client.force_login(admin)
        yesterday = now() - timedelta(days=1)
        old = Request.objects.create(owner=admin, kind="PR", status="PENDING", submitted=yesterday)
        Request.objects.filter(pk=old.pk).update(created=yesterday)
        item = Item.objects.create(request=old, name="Older fan")
        for lang in ("en", "vi", "zh-hans"):
            self.client.cookies["django_language"] = lang
            for url in ("/requests/", "/export/", "/export/?kind=PR"):
                page = self.client.get(url)
                self.assertNotContains(page, 'name="since"')
                self.assertNotContains(page, 'name="until"')
                self.assertContains(page, old.code)
        for url in ("/requests/?status=PENDING", "/requests/?all=1", "/requests/?since=&until="):
            self.assertContains(self.client.get(url), old.code)
        for url in ("/export/?kind=PR&all=1", f"/export/?kind=PR&id={old.id}"):
            self.assertIn(item, self.client.get(url).context["items"])
