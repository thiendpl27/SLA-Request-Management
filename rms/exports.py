import json
import logging
from collections import Counter

from django import forms
from django.conf import settings
from django.core import signing
from django.db import transaction
from django.http import FileResponse, Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .excel import compute, ordered, publish, validate
from .models import KINDS, ExcelTemplate, ExportBatch, Item
from .permissions import admin_only, audit


class TemplateForm(forms.ModelForm):
    class Meta:
        model = ExcelTemplate
        fields = ["kind", "version", "path", "mapping"]
        labels = {"path": "Local XLSX filename", "mapping": "Mapping JSON"}


@admin_only
def setup(r):
    form = TemplateForm(r.POST or None)
    headers = None
    if form.is_valid():
        t = form.instance
        try:
            ws = validate(t.kind, t.path, t.mapping)
            headers = [
                (
                    k,
                    t.mapping["columns"][k],
                    ws[t.mapping["columns"][k] + str(t.mapping["header"])].value,
                )
                for k in ordered(t)
            ]
            if r.POST.get("confirm") == signing.Signer().signature(
                json.dumps(t.mapping, sort_keys=True)
            ):
                with transaction.atomic():
                    t.save()
                    audit(r.user, "Register template", t)
                return redirect("/settings/")
        except Exception as e:
            form.add_error(None, str(e))
    return render(
        r,
        "settings.html",
        dict(
            title="System Settings",
            form=form,
            templates=ExcelTemplate.objects.all(),
            headers=headers,
            confirm=signing.Signer().signature(
                json.dumps(form.instance.mapping, sort_keys=True)
            )
            if headers
            else "",
        ),
    )


class Range(forms.Form):
    kind = forms.ChoiceField(choices=KINDS)
    since = forms.DateField(
        required=False, widget=forms.DateInput(attrs={"type": "date"})
    )
    until = forms.DateField(
        required=False, widget=forms.DateInput(attrs={"type": "date"})
    )


def available(kind):
    return (
        Item.objects.filter(source=None, request__kind=kind)
        .exclude(request__status="DRAFT")
        .select_related("request__owner")
        .order_by("id")
    )


@admin_only
def daily(r):
    if r.method == "POST":
        try:
            with transaction.atomic():
                return review(r)
        except (
            ValueError,
            TypeError,
            KeyError,
            OverflowError,
            signing.BadSignature,
            Http404,
        ) as e:
            return HttpResponseBadRequest(str(e), content_type="text/plain")
        except Exception:
            logging.getLogger("django.request").exception("Export failed")
            return HttpResponse("Export failed. Check template and disk.", status=500)
    form = Range(r.GET or {"kind": "PR"})
    from .forms import localized

    localized(form)
    if not form.is_valid():
        return HttpResponseBadRequest()
    d = form.cleaned_data
    kind = d["kind"]
    items = available(kind)
    for key, lookup in [("since", "gte"), ("until", "lte")]:
        if d[key]:
            items = items.filter(**{"request__submitted__date__" + lookup: d[key]})
    if r.GET.get("id", "").isdecimal():
        items = items.filter(request_id=r.GET["id"][:15])
    keys = [
        lambda i: i.number or i.name.casefold().strip(),
        lambda i: i.number or i.equipment_id,
    ]
    for key in keys:
        counts = Counter(key(i) for i in items)
        for i in items:
            if key(i) and counts[key(i)] > 1:
                i.duplicate = True
    return render(
        r,
        "daily.html",
        dict(
            title="Daily Export",
            items=items,
            form=form,
            kind=kind,
            today=timezone.localdate().isoformat(),
            templates=ExcelTemplate.objects.filter(kind=kind).order_by("-pk"),
        ),
    )


def review(r):
    final = "ticket" in r.POST
    if final:
        payload = signing.loads(r.POST["ticket"], salt="preview", max_age=900)
        if payload["admin"] != r.user.pk:
            raise ValueError("Invalid preview")
    else:
        payload = dict(
            ids=[int(n) for n in r.POST.getlist("items")],
            groups=json.loads(r.POST.get("groups", "[]")),
            template=int(r.POST["template"]),
            admin=r.user.pk,
        )
    t = get_object_or_404(ExcelTemplate, pk=payload["template"])
    items = list(available(t.kind).filter(pk__in=payload["ids"]))
    if len(items) != len(payload["ids"]):
        raise ValueError("Selection changed or already exported")
    rows = compute(items, payload["groups"])
    if final:
        publish(r.user, t, rows)
        return redirect("/history/")
    keys = ordered(t)
    data = [(s, [v[k] for k in keys]) for s, v in rows]
    return render(
        r,
        "preview.html",
        dict(
            title="Excel Preview",
            data=data,
            keys=[t.mapping.get("labels", {}).get(key, key) for key in keys],
            t=t,
            ticket=signing.dumps(payload, salt="preview"),
        ),
    )


@admin_only
def history(r):
    return render(
        r,
        "history.html",
        dict(
            title="Export History",
            rows=ExportBatch.objects.select_related("admin", "template")
            .prefetch_related("rows__sources__item__request")
            .order_by("-id"),
        ),
    )


@admin_only
def download(r, pk):
    batch = get_object_or_404(ExportBatch, pk=pk)
    path = settings.BASE_DIR / "exported_files" / batch.path
    if not path.is_file():
        raise Http404
    return FileResponse(path.open("rb"), as_attachment=True)
