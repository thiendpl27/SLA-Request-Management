from django.test import TestCase
from rms.models import (User, Request, AuditLog, ExcelTemplate, ExportBatch,
                        ExportRow, ExportRowSource)


class RejectionTests(TestCase):
    kind = "PR"

    def setUp(self):
        self.admin = User.objects.create_user("admin", role="ADMIN")
        self.owner = User.objects.create_user("owner")
        self.obj = Request.objects.create(owner=self.owner, kind=self.kind, status="PENDING")
        self.url = f"/requests/{self.obj.pk}/"
        self.client.force_login(self.admin)

    def post(self, action="reject", version=1):
        return self.client.post(self.url + "state/", dict(action=action, version=version))

    def test_unread_rejections_are_private_and_acknowledged_individually(self):
        path = "/requests/unread/"
        other = Request.objects.create(owner=self.owner, kind=self.kind, status="PENDING")
        self.assertRedirects(self.post(), self.url)
        self.assertEqual(self.client.post(f"/requests/{other.pk}/state/",
                                         {"action": "reject", "version": 1}).status_code, 302)
        self.assertFalse(self.obj.comments.exists())
        self.assertEqual(self.client.get(path).json(), [])
        self.client.force_login(User.objects.create_user("unrelated"))
        self.assertEqual(self.client.get(path).json(), [])
        self.client.force_login(self.owner)
        self.assertContains(self.client.get("/requests/"), f'data-unread-id="{self.obj.pk}"')
        self.assertCountEqual(self.client.get(path).json(), [self.obj.pk, other.pk])
        self.client.get(self.url)
        self.assertEqual(self.client.get(path).json(), [other.pk])
        self.client.get(f"/requests/{other.pk}/")
        self.assertEqual(self.client.get(path).json(), [])

    def test_reject_pending(self):
        self.assertContains(self.client.get(self.url), 'value="reject"')
        self.assertEqual(self.post(version=0).status_code, 409)
        self.assertRedirects(self.post(), self.url)
        self.assertTrue(AuditLog.objects.filter(actor=self.admin, action="reject",
                        target=f"Request:{self.obj.pk}", after="REJECTED").exists())
        for action in ("reject", "complete", "start"):
            self.assertEqual(self.post(action, 2).status_code, 403)
        self.assertNotContains(self.client.get(f"/export/?kind={self.kind}&all=1"), self.obj.code)
        self.client.force_login(self.owner)
        for path in (self.url, "/", "/requests/?status=REJECTED"):
            self.assertContains(self.client.get(path), "Rejected")
        self.assertEqual(self.client.get(self.url + "edit/").status_code, 403)

    def test_export_preserved(self):
        self.obj.status = "IN_PROGRESS"
        self.obj.save()
        template = ExcelTemplate.objects.create(kind=self.kind, mapping={}, version="demo")
        batch = ExportBatch.objects.create(template=template, admin=self.admin, count=1)
        row = ExportRow.objects.create(batch=batch, quantity=1, position=1)
        item = self.obj.items.create(quantity=1)
        ExportRowSource.objects.create(row=row, item=item)
        self.assertRedirects(self.post(), self.url)
        self.obj.refresh_from_db()
        self.assertEqual(self.obj.status, "REJECTED")
        self.assertTrue(self.obj.exported)
        self.assertEqual(self.obj.items.get().source.row.batch, batch)

    def test_denied(self):
        self.client.force_login(self.owner)
        self.assertNotContains(self.client.get(self.url), 'value="reject"')
        self.assertEqual(self.post().status_code, 403)
        self.client.force_login(self.admin)
        for status in ("DRAFT", "COMPLETED"):
            self.obj.status = status
            self.obj.save()
            self.assertIn(self.post().status_code, (403, 404))
        self.assertFalse(AuditLog.objects.filter(action="reject").exists())

    def test_pending_actions(self):
        self.obj.items.create(quantity=1)
        page = self.client.get(self.url)
        self.assertContains(page, "Mark as Complete")
        self.assertContains(page, 'btn-danger" name="action" value="reject"')
        for label in ("Start Processing", "Select for Export", "Not Exported", "· v1"):
            self.assertNotContains(page, label)
        self.assertEqual(self.post("complete", 0).status_code, 409)
        self.assertContains(self.post("complete"), "Complete without export")
        self.obj.refresh_from_db()
        self.assertEqual(self.obj.status, "PENDING")
        self.assertRedirects(self.client.post(self.url + "state/", dict(
            action="complete", version=self.obj.version, confirm_unexported="1"
        )), self.url)
        self.obj.refresh_from_db()
        self.assertEqual(self.obj.status, "COMPLETED")
        self.assertIsNotNone(self.obj.completed)


class MaterialRejectionTests(RejectionTests):
    kind = "MR"

    def test_confirmation_names_material(self):
        self.assertContains(self.client.get(self.url), "Reject this material request?")
