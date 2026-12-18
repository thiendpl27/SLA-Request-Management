from django import forms
from django.utils import timezone
from django.core.paginator import Paginator
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.forms.models import model_to_dict
from django.http import FileResponse, Http404, HttpResponseBadRequest, JsonResponse
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404, redirect, render

from .forms import FIELDS, localized, master_form
from .models import KINDS, Equipment, Item, Material, Q, User
from .permissions import admin_only, audit

TABLE = {"PR": Equipment, "MR": Material, "users": User}
TITLES = {
    "PR": "Equipment Database",
    "MR": "Material Database",
    "users": "User Management",
}


EQUIPMENT_FILTERS = {
    "name": "name__icontains",
    "model": "model__icontains",
    "creator": "creator__username__exact",
}


def search(kind, q, active=True, *, equipment_field=None):
    model = TABLE.get(kind)
    if not model:
        raise Http404
    rows = model.objects.order_by("-id")
    if active is not None:
        rows = rows.filter(**{"is_active" if model == User else "active": active})
    if q:
        if kind == "PR" and equipment_field in EQUIPMENT_FILTERS:
            return rows.filter(**{EQUIPMENT_FILTERS[equipment_field]: q})
        fields = (
            ["username", "full_name", "team", "department"]
            if model == User
            else [f for f in FIELDS[kind] if f != "image"]
        )
        cond = Q(creator__username=q) if kind == "PR" and equipment_field == "" else Q()
        for field in fields:
            cond |= Q(**{field + "__icontains": q})
        if kind == "PR" and q.upper().removeprefix("EQ-").isdigit():
            cond |= Q(pk=q.upper().removeprefix("EQ-")[:15])
        rows = rows.filter(cond)
    return rows


def catalog(r, kind):
    if kind == "users" and not r.user.admin:
        raise PermissionDenied
    status = r.GET.get("active", "")
    rows = search(
        kind,
        r.GET.get("q", "").strip(),
        {"1": True, "0": False}.get(status) if r.user.admin else True,
        equipment_field=r.GET.get("field", ""),
    )
    if kind in KINDS:
        rows = rows.select_related("creator", "editor")
    page = Paginator(rows, 50).get_page(r.GET.get("page"))
    return render(r, "catalog.html", dict(title=TITLES[kind], kind=kind, rows=page, page=page))


@require_POST
@transaction.atomic
def update_stock(r, kind, pk):
    if kind not in ("PR", "MR"):
        raise Http404
    rows = TABLE[kind].objects.filter(active=True)
    obj = get_object_or_404(rows, pk=pk)
    field = obj._meta.get_field("stock").formfield(required=True, min_value=0)
    try:
        value = field.clean(r.POST.get("stock", "").replace(",", "."))
    except forms.ValidationError:
        messages.error(r, "Enter a nonnegative stock quantity with up to three decimal places.")
    else:
        if (r.POST.get("revision") == obj.updated.isoformat()
                and rows.filter(pk=pk, updated=obj.updated).update(
                    stock=value, editor=r.user, updated=timezone.now())):
            audit(r.user, "Update stock", obj, {"stock": str(obj.stock)}, {"stock": str(value)})
            messages.success(r, "Saved")
        else:
            messages.error(r, "Record changed. Check the latest stock before saving again.")
    query = r.GET.urlencode()
    return redirect(f"/catalog/{kind}/" + ("?" + query if query else ""))


@admin_only
@require_POST
@transaction.atomic
def material_status(r, pk):
    value = r.POST.get("active")
    if value not in ("0", "1"):
        return HttpResponseBadRequest()
    material = get_object_or_404(Material.objects.select_for_update(), pk=pk)
    active = value == "1"
    if material.active != active:
        previous = material.active
        material.active = active
        material.editor = r.user
        material.save(update_fields=["active", "editor", "updated"])
        audit(r.user, "Update", material, {"active": previous}, {"active": active})
    query = r.GET.urlencode()
    return redirect("/catalog/MR/" + ("?" + query if query else ""))


def lookup(r, kind):
    if kind not in KINDS:
        raise Http404
    q = r.GET.get("q", "").strip()
    if kind == "PR" and not q:
        return JsonResponse([], safe=False)
    rows = search(kind, q, equipment_field="name")
    if kind == "MR" and "exact" in r.GET:
        if q and Material.objects.filter(number=q, active=False).exists():
            return JsonResponse([], safe=False, headers={"X-Material-Status": "inactive"})
        rows = rows.filter(number=q)
    return JsonResponse(
        list(
            rows.values(
                "id",
                *[f for f in FIELDS[kind] if f != "image"],
                *(["image"] if kind == "PR" else []),
            )[:15]
        ),
        safe=False,
    )


def photo(r, kind, pk):
    if kind == "item":
        rows = Item.objects.all()
        if r.user.admin:
            rows = rows.filter(~Q(request__status="DRAFT") | Q(request__owner=r.user))
        else:
            rows = rows.filter(request__owner=r.user)
    elif kind in ("master", "material"):
        model = Material if kind == "material" else Equipment
        rows = model.objects.all()
        if not r.user.admin:
            rows = rows.filter(active=True)
    else:
        raise Http404
    obj = get_object_or_404(rows, pk=pk)
    if not obj.image:
        raise Http404
    return FileResponse(obj.image.open(), content_type="image/jpeg")


def record(obj):
    if not obj:
        return None
    fields = (
        ["username", "full_name", "department", "team", "role", "is_active"]
        if isinstance(obj, User)
        else None
    )
    return {k: str(v) for k, v in model_to_dict(obj, fields=fields).items()}


@admin_only
@transaction.atomic
def manage(r, kind, pk=None):
    if kind not in TABLE:
        raise Http404
    model = TABLE[kind]
    obj = get_object_or_404(model, pk=pk) if pk else None
    old = record(obj)
    form = master_form(kind, model)(
        r.POST if r.method == "POST" else None, r.FILES or None, instance=obj
    )
    localized(form)
    if kind == "PR":
        form.fields["category"].required = form.fields["unit"].required = True
    if kind == "MR":
        form.fields["model"].required = True
        if pk is None:
            del form.fields["active"]
    if form.is_valid():
        if model != User:
            if not pk:
                form.instance.creator = r.user
            form.instance.editor = r.user
        obj = form.save()
        audit(r.user, "Update" if pk else "Create", obj, old, record(obj))
        if model == User and old:
            if old["role"] != obj.role:
                audit(r.user, "Change user role", obj, old["role"], obj.role)
            if old["is_active"] == "True" and not obj.is_active:
                audit(r.user, "Deactivate user", obj)
        if model == User and form.cleaned_data["password_new"]:
            audit(r.user, "Set temporary password", obj)
        messages.success(r, "Saved")
        return redirect(f"/catalog/{kind}/")
    return render(r, "form.html", dict(title=TITLES[kind], form=form))


@require_POST
@admin_only
@transaction.atomic
def delete_equipment(r, pk):
    obj = get_object_or_404(Equipment.objects.select_for_update(), pk=pk)
    before = record(obj)
    obj.deleted = True
    obj.active = False
    obj.editor = r.user
    obj.save(update_fields=["deleted", "active", "editor", "updated"])
    audit(r.user, "Delete equipment", obj, before, {"deleted": True})
    messages.success(r, "Equipment removed")
    return redirect("/catalog/PR/")
