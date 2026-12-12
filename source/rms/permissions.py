from functools import wraps

from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect

from .models import AuditLog


def admin_only(view):
    @wraps(view)
    def check(request, *a, **kw):
        if not request.user.admin:
            raise PermissionDenied
        return view(request, *a, **kw)

    return check


class Access:
    def __init__(self, get_response):
        self.next = get_response

    def __call__(self, r):
        if r.path not in ["/login/", "/logout/", "/language/"]:
            if not r.user.is_authenticated:
                return redirect("/login/")
            if r.user.temporary and r.path != "/profile/":
                return redirect("/profile/")
        response = self.next(r)
        response["Cache-Control"] = "private, no-store"
        return response


def audit(user, action, obj, before=None, after=None):
    AuditLog.objects.create(
        actor=user,
        action=action,
        target=f"{type(obj).__name__}:{obj.pk}",
        before=before,
        after=after,
    )
