import re
import uuid

from django.core.paginator import Paginator

from django import forms
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Exists, OuterRef, Q
from django.http import Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import FIELDS, lines, localized
from .models import KINDS, STATES, Equipment, Item, Material, Request, RequestComment
from .permissions import audit
from .services import save_lines


class Filters(forms.Form):
    q = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"placeholder": "ID, name, number, model"}),
    )
    kind = forms.ChoiceField(
        choices=[("", "Request Type"), *KINDS.items()], required=False
    )
    status = forms.ChoiceField(
        choices=[("", "Status"), *STATES.items()], required=False
    )
    employee = forms.CharField(
        required=False, widget=forms.TextInput(attrs={"placeholder": "Employee"})
    )
    team = forms.CharField(
        required=False, widget=forms.TextInput(attrs={"placeholder": "Team"})
    )


def scoped(user):
    rows = Request.objects.annotate(has_comments=Exists(RequestComment.objects.filter(request_id=OuterRef("pk")))).select_related("owner").prefetch_related("items__source", "items__quotation")
    if user.admin:
        return rows.filter(~Q(status="DRAFT") | Q(owner=user))
    return rows.filter(owner=user)


def listing(r, own_drafts=False):
    rows = scoped(r.user).prefetch_related(None).prefetch_related("items")
    filters = r.GET.copy()
    filters.pop("page", None)
    own_drafts = own_drafts or r.GET.get("drafts") == "1"
    form = localized(Filters(filters))
    if own_drafts:
        rows = rows.filter(owner=r.user, status="DRAFT")
        del form.fields["status"]
    elif r.user.admin:
        rows = rows.exclude(status="DRAFT")
        status = form.fields["status"]
        status.choices = [(key, label) for key, label in status.choices if key != "DRAFT"]
    if own_drafts or not r.user.admin:
        for k in ["employee", "team"]:
            del form.fields[k]
    if form.is_valid():
        d = form.cleaned_data
        q = d["q"]
        if q:
            cond = (
                Q(items__name__icontains=q)
                | Q(items__number__icontains=q)
                | Q(items__model__icontains=q)
            )
            code = re.fullmatch(r"(PR|MR)-([0-9]{1,18})", q.upper())
            if code:
                cond = Q(kind=code[1], serial=int(code[2]))
            elif q.isdecimal() and len(q) < 19:
                cond |= Q(serial=int(q))
            rows = rows.filter(cond)
        for k, f in [
            ("kind", "kind"),
            ("status", "status"),
            ("team", "owner__team__icontains"),
        ]:
            if d.get(k):
                rows = rows.filter(**{f: d[k]})
        if d.get("employee"):
            rows = rows.filter(
                Q(owner__username__icontains=d["employee"])
                | Q(owner__full_name__icontains=d["employee"])
            )
    else:
        rows = rows.none()
    order = "-updated" if r.user.admin or own_drafts else "-created"
    page = Paginator(rows.distinct().order_by(order, "-pk"), 50).get_page(r.GET.get("page"))
    return render(
        r,
        "list.html",
        dict(
            title="My drafts" if own_drafts else ("All Requests" if r.user.admin else "My Requests"),
            rows=page, page=page, own_drafts=own_drafts,
            form=form,
        ),
    )


def unread_comments(r):
    from django.http import JsonResponse
    comments = RequestComment.objects.filter(unread=True).values("request_id")
    ids = Request.objects.filter(owner=r.user).filter(
        Q(rejection_unread=True) | Q(pk__in=comments)
    ).values_list("pk", flat=True)
    return JsonResponse(list(ids), safe=False)


def detail(r, pk):
    obj = get_object_or_404(scoped(r.user), pk=pk)
    comments = list(obj.comments.select_related("author"))
    response = render(r, "detail.html", dict(title=obj.code or "Draft", obj=obj, comments=comments))
    if r.method == "GET" and obj.owner_id == r.user.pk:
        if obj.rejection_unread:
            Request.objects.filter(pk=obj.pk, owner=r.user).update(rejection_unread=False)
        obj.comments.filter(pk__in=[c.pk for c in comments if c.unread]).update(unread=False)
    return response


@transaction.atomic
def edit(r, kind=None, pk=None):
    post = r.method == "POST"
    if pk:
        obj = get_object_or_404(Request, pk=pk, owner=r.user)
        if not obj.editable:
            raise PermissionDenied
        if post and str(obj.version) != r.POST.get("version"):
            return HttpResponse("Stale version. Reload.", status=409)
        kind = obj.kind
    else:
        if kind not in KINDS:
            raise Http404
        obj = Request(owner=r.user, kind=kind)
        if post:
            try:
                obj.token = uuid.UUID(r.POST.get("token", ""))
            except ValueError:
                return HttpResponseBadRequest()
            existing = Request.objects.filter(token=obj.token).first()
            if existing:
                if existing.owner != r.user:
                    raise PermissionDenied
                return redirect(f"/requests/{existing.pk}/")
    old = list(obj.items.all()) if pk else []
    if not post and not pk and r.GET.get("item", "").isdecimal():
        master = get_object_or_404(
            Equipment if kind == "PR" else Material, pk=r.GET["item"][:15], active=True
        )
        old = [
            Item(
                **{k: getattr(master, k) for k in FIELDS[kind]},
                equipment=master if kind == "PR" else None,
            )
        ]
    draft = r.POST.get("action") == "draft"
    if draft and obj.status != "DRAFT":
        raise PermissionDenied
    fs = lines(kind, r, old, draft)
    if post and r.POST.get("action") not in ("submit", "draft"):
        return HttpResponseBadRequest()
    if post and fs.is_valid():
        if draft or any(
            f.cleaned_data and not f.cleaned_data.get("DELETE") for f in fs
        ):
            save_lines(r, obj, fs, old, draft)
            messages.success(r, "Draft saved" if draft else "Request submitted")
            if draft:
                return redirect("/drafts/")
            return redirect(f"/requests/{obj.pk}/")
        messages.error(r, "Add at least one item.")
    for idx, f in enumerate(fs):
        if getattr(f, "device", None) and f.device.image and (
            idx >= len(old) or old[idx].equipment_id != f.device.pk or not old[idx].image
        ):
            f.photo = f"/photo/master/{f.device.pk}/"
        elif idx < len(old) and old[idx].image and not getattr(f, "identity_changed", False) and (
            not post or old[idx].equipment_id == getattr(getattr(f, "device", None), "pk", None)
        ):
            f.photo = (
                f"/photo/item/{old[idx].pk}/"
                if pk
                else f"/photo/master/{old[idx].equipment_id}/"
            )
    return render(r, "editor.html", dict(title=KINDS[kind], obj=obj, fs=fs))


@require_POST
@transaction.atomic
def transition(r, pk):
    obj = get_object_or_404(scoped(r.user), pk=pk)
    action = r.POST.get("action")
    if action == "delete" and obj.owner == r.user and obj.status == "DRAFT":
        if r.POST.get("version") != str(obj.version):
            messages.error(r, "Draft changed. Review the latest version before deleting.")
            return redirect(f"/requests/{pk}/")
        audit(r.user, "Delete draft", obj)
        obj.delete()
        return redirect("/drafts/")
    if not r.user.admin:
        raise PermissionDenied
    if action == "comment":
        if not obj.commentable:
            raise PermissionDenied
        if r.POST.get("version") != str(obj.version):
            return HttpResponse("Request changed. Reload before commenting.", status=409)
        body = r.POST.get("comment", "").strip()
        if not body or len(body) > 2000 or "\x00" in body:
            messages.error(r, "Enter a comment of up to 2,000 characters.")
            return redirect(f"/requests/{pk}/")
        comment = obj.comments.create(author=r.user, body=body, version=obj.version, unread=True)
        obj.version += 1
        obj.save(update_fields=["updated", "version"])
        audit(r.user, "Comment", obj, after={"comment_id": comment.pk})
        messages.success(r, "Comment sent")
        return redirect(f"/requests/{pk}/")
    prev = obj.status
    if action == "start" and prev == "PENDING":
        obj.started = timezone.now()
        obj.status = "IN_PROGRESS"
    elif action == "reject" and obj.rejectable:
        if r.POST.get("version") != str(obj.version):
            return HttpResponse("Request changed. Reload before rejecting.", status=409)
        obj.status = "REJECTED"
        obj.rejection_unread = True
    elif action == "complete" and prev in ("PENDING", "IN_PROGRESS"):
        if r.POST.get("version") != str(obj.version):
            return HttpResponse("Request changed. Reload before completing.", status=409)
        if not obj.exported and r.POST.get("confirm_unexported") != "1":
            return render(r, "detail.html", dict(title=obj.code, obj=obj, comments=obj.comments.select_related("author"), confirm_complete=True))
        obj.completed = timezone.now()
        obj.status = "COMPLETED"
    else:
        raise PermissionDenied
    obj.version += 1
    obj.save()
    audit(r.user, action, obj, prev, obj.status)
    return redirect(f"/requests/{pk}/")
