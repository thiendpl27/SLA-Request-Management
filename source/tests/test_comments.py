from django.test import TestCase

from rms.models import User, Request
from .test_rms import data


class CommentTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("employee")
        self.admin = User.objects.create_user("admin", role="ADMIN")
        self.client.force_login(self.admin)
        self.obj = Request.objects.create(owner=self.owner, status="PENDING", kind="MR")
        self.url = f"/requests/{self.obj.pk}/"

    def comment(self, body="Check <quantity>", version=1):
        return self.client.post(self.url + "state/", dict(
            action="comment", version=version, comment=body))

    def test_owner_review_and_submit(self):
        self.assertRedirects(self.comment(), self.url)
        self.assertEqual(self.comment().status_code, 409)
        self.client.force_login(self.owner)
        for url in ("/", "/requests/?all=1", self.url, self.url + "edit/"):
            self.assertContains(self.client.get(url), "Admin comments")
        self.assertContains(self.client.get(self.url), "Check &lt;quantity&gt;")
        self.assertEqual(self.comment(version=2).status_code, 403)
        payload = data()
        self.assertEqual(self.client.post(self.url + "edit/", payload).status_code, 409)
        payload["version"] = 2
        self.assertRedirects(self.client.post(self.url + "edit/", payload), self.url)
        self.assertEqual(self.obj.comments.count(), 1)
        self.client.force_login(User.objects.create_user("other"))
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_rejected_comment_never_unlocks(self):
        self.obj.kind = "PR"
        self.obj.status = "REJECTED"
        self.obj.save()
        self.assertRedirects(self.comment("Incorrect model"), self.url)
        self.client.force_login(self.owner)
        self.assertContains(self.client.get(self.url), "Incorrect model")
        self.assertEqual(self.client.get(self.url + "edit/").status_code, 403)
        self.assertEqual(self.client.post(self.url + "edit/", data()).status_code, 403)

    def test_validation_and_closed_states(self):
        for body in (" ", "a" * 2001):
            self.comment(body)
        for state in ("IN_PROGRESS", "COMPLETED", "DRAFT"):
            self.obj.status = state
            self.obj.save()
            self.assertIn(self.comment().status_code, (403, 404))
        self.assertFalse(self.obj.comments.exists())

    def test_unread_only_cleared_by_owner_opening_detail(self):
        self.assertRedirects(self.comment(), self.url)
        path = "/requests/unread/"
        self.assertEqual(self.client.get(path).json(), [])
        self.client.force_login(User.objects.create_user("unrelated"))
        self.assertEqual(self.client.get(path).json(), [])
        self.client.force_login(self.owner)
        self.assertContains(self.client.get("/"), 'id="unread-comments"')
        self.assertContains(self.client.get("/requests/?all=1"), f'data-unread-id="{self.obj.pk}"')
        self.assertEqual(self.client.get(path).json(), [self.obj.pk])
        self.assertContains(self.client.get(self.url), "Check &lt;quantity&gt;")
        self.assertEqual(self.client.get(path).json(), [])
        self.client.force_login(self.admin)
        self.comment("New", 2)
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get(path).json(), [self.obj.pk])
