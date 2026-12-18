from .templatetags.language import tr
from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Exists, OuterRef
from django.http import HttpResponse
from django.shortcuts import redirect, render

from .forms import LocalAccount
from .models import STATES, Equipment, Material, Request, RequestComment, User
from .permissions import audit


class Login(LoginView):
    template_name = "login.html"

    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect(settings.LOGIN_REDIRECT_URL)
        return super().get(request, *args, **kwargs)

    def on_host(self):
        r = self.request
        return (
            r.META.get("REMOTE_ADDR") in {"127.0.0.1", "::1"}
            and r.get_host().split(":")[0].lower() in {"127.0.0.1", "localhost"}
        )

    def can_create(self):
        if not settings.RMS_LOCAL_ACCOUNTS or self.request.user.is_authenticated:
            return False
        if self.on_host():
            return True
        shared = getattr(settings, "PORTABLE_NETWORK", {}).get("shared")
        return (
            shared == f"http://{self.request.get_host()}/"
            and User.objects.filter(role="ADMIN", is_active=True).exists()
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.can_create():
            first = not User.objects.exists()
            mode = self.request.GET.get("mode")
            creating = (
                "signup" in kwargs or mode == "create" or (first and mode != "login")
            )
            context.update(local=True, first=first, creating=creating)
            if creating and "signup" not in kwargs:
                context["signup"] = LocalAccount()
        return context

    def register(self, r):
        if not self.can_create():
            raise PermissionDenied
        form = LocalAccount(r.POST)
        if form.is_valid():
            with transaction.atomic():
                first = not User.objects.exists()
                if first and not self.on_host():
                    raise PermissionDenied
                if first != (r.POST.get("initial") == "1"):
                    return redirect("/login/")
                if User.objects.filter(username=form.instance.username).exists():
                    form.add_error("username", tr("Employee ID already exists."))
                else:
                    account = form.save(commit=False)
                    account.role = "ADMIN" if first else "USER"
                    account.set_password(form.cleaned_data["password"])
                    account.save()
                    audit(account, "Create local account", account, after=account.role)
                    login(r, account)
                    return redirect("/")
        return self.render_to_response(self.get_context_data(signup=form))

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
                tr("Too many attempts. Try again in 5 minutes."), status=429
            )
        if r.POST.get("action") == "register":
            return self.register(r)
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
    cards = [] if admin else [
        ("Total Requests", qs.count(), "files", "/requests/?all=1"),
        ("Draft", qs.filter(status="DRAFT").count(), "file-earmark-text", "/requests/?status=DRAFT"),
    ]
    for state, icon in [
        ("PENDING", "clock"),
        ("IN_PROGRESS", "arrow-repeat"),
        ("COMPLETED", "check-circle"),
    ]:
        label = "New Request" if admin and state == "PENDING" else STATES[state]
        cards.append((label, qs.filter(status=state).count(), icon, f"/requests/?status={state}"))
    if admin:
        cards.extend(
            [
                ("Total Equipment", Equipment.objects.count(), "cpu", None),
                ("Total Materials", Material.objects.count(), "boxes", None),
            ]
        )
    return render(
        r,
        "dashboard.html",
        dict(
            cards=cards,
            rows=qs.annotate(has_comments=Exists(RequestComment.objects.filter(request_id=OuterRef("pk")))).select_related("owner")
            .prefetch_related("items__source", "items__quotation")
            .order_by("-updated")[:8],
            title="Dashboard",
        ),
    )
