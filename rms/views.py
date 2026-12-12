from django.contrib.auth.views import LoginView, PasswordChangeView
from django.core.cache import cache
from django.http import HttpResponse
from django.shortcuts import render
from django.utils.timezone import localdate

from .models import STATES, Equipment, Material, Request, User
from .permissions import audit


class Login(LoginView):
    template_name = "login.html"

    def post(self, r, *a, **kw):
        key = "attempts:" + r.META.get("REMOTE_ADDR", "")
        cache.add(key, 0, 300)
        try:
            count = cache.incr(key)
        except ValueError:
            cache.add(key, 1, 300)
            count = 1
        if count > 15:
            return HttpResponse(
                "Too many attempts. Try again in 5 minutes.", status=429
            )
        result = super().post(r, *a, **kw)
        if result.status_code == 302:
            cache.delete(key)
        return result


class Profile(PasswordChangeView):
    template_name = "form.html"
    success_url = "/"
    extra_context = {"title": "Change password"}

    def form_valid(self, form):
        result = super().form_valid(form)
        user = self.request.user
        User.objects.filter(pk=user.pk).update(temporary=False)
        audit(user, "Change password", user)
        return result


def dashboard(r):
    admin = r.user.admin
    qs = (
        Request.objects.exclude(status="DRAFT")
        if admin
        else Request.objects.filter(owner=r.user)
    )
    today = localdate()
    cards = (
        [
            (
                "New Requests Today",
                qs.filter(submitted__date=today).count(),
                "calendar2-plus",
            )
        ]
        if admin
        else [
            ("Total Requests", qs.count(), "files"),
            ("Draft", qs.filter(status="DRAFT").count(), "file-earmark-text"),
        ]
    )
    for state, icon in zip(
        ["PENDING", "IN_PROGRESS", "COMPLETED"],
        ["clock", "arrow-repeat", "check-circle"],
    ):
        cards.append((STATES[state], qs.filter(status=state).count(), icon))
    if admin:
        cards.extend(
            [
                (
                    "Not Exported",
                    qs.filter(items__source=None).distinct().count(),
                    "file-earmark-arrow-up",
                ),
                (
                    "Exported Today",
                    qs.filter(items__source__row__batch__created__date=today)
                    .distinct()
                    .count(),
                    "file-earmark-check",
                ),
                ("Total Equipment", Equipment.objects.count(), "cpu"),
                ("Total Materials", Material.objects.count(), "boxes"),
            ]
        )
    return render(
        r,
        "dashboard.html",
        dict(
            cards=cards,
            rows=qs.select_related("owner")
            .prefetch_related("items__source")
            .order_by("-updated")[:8],
            title="Dashboard",
        ),
    )
