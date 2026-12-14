import logging
from datetime import timedelta
from pathlib import PureWindowsPath

from django import forms
from django.conf import settings
from django.core import signing
from django.db import transaction
from django.http import FileResponse, Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import localized
from .excel import compute, merge_rows, ordered, publish
from .templatetags.language import tr
from .template_admin import current
from .models import KINDS, ExportBatch, Item, Request
from .permissions import admin_only


class Range(forms.Form):
    kind = forms.ChoiceField(choices=KINDS)
    since = forms.DateField(
        required=False, widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})
    )
    until = forms.DateField(
        required=False, widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})
    )


def available(kind):
    return (
        Item.objects.filter(
            request_id__in=Request.objects.filter(kind=kind, status="PENDING")
            .exclude(items__source__isnull=False)
        )
        .select_related("request__owner")
        .order_by("request_id", "id")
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
    today = timezone.localdate().isoformat()
    filters = r.GET.copy()
    filters.setdefault("kind", "PR")
    if not any(key in filters for key in ("all", "id", "since", "until")):
        filters.update({"since": today, "until": today})
    form = Range(filters)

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
    return render(
        r,
        "daily.html",
        dict(
            title="Daily Export",
            items=items,
            form=form,
            kind=kind,
            today=today,
            has_template=current(kind) is not None,
        ),
    )


def review(r):
    reviewing = "ticket" in r.POST
    if reviewing:
        payload = signing.loads(r.POST["ticket"], salt="whole-requests", max_age=900)
        if payload["admin"] != r.user.pk:
            raise ValueError("Invalid preview")
    else:
        payload = dict(
            ids=sorted(int(n) for n in r.POST.getlist("requests")),
            admin=r.user.pk,
        )
    kinds = list(Request.objects.filter(pk__in=payload["ids"]).values_list("kind", flat=True).distinct())
    if len(kinds) != 1:
        raise ValueError("Select requests of the same type")
    t = current(kinds[0])
    if not t or (reviewing and payload["template"] != t.pk):
        raise ValueError("Check the template in System Settings and preview again.")
    payload["template"] = t.pk
    if "groups" in r.POST or "items" in r.POST:
        raise ValueError("Select whole requests")
    items = list(available(t.kind).filter(request_id__in=payload["ids"]))
    if not items or sorted({i.request_id for i in items}) != payload["ids"]:
        raise ValueError("Select pending requests of the same type")
    snapshot = [[i.pk, i.request.version] for i in items]
    groups = payload.setdefault("merges", [])
    error = ""
    rows = merge_rows(compute(items), groups)
    if reviewing:
        if snapshot != payload["snapshot"]:
            raise ValueError("Requests changed. Preview again.")
        action = r.POST.get("action", "export")
        selected = [int(pk) for pk in r.POST.getlist("selected")]
        if action == "merge":
            if len(selected) < 2:
                error = tr("Select at least two ungrouped items")
            else:
                try:
                    rows = merge_rows(compute(items), groups + [selected])
                except ValueError as exc:
                    error = tr(str(exc))
                else:
                    groups.append(selected)
        elif action == "undo" and groups:
            groups.pop()
            rows = merge_rows(compute(items), groups)
        elif action == "export":
            if selected:
                error = tr("Merge or clear the selection before exporting.")
            else:
                publish(r.user, t, rows)
                return redirect("/history/")
        else:
            raise ValueError("Invalid action")
    payload["snapshot"] = snapshot
    keys = ordered(t)
    data = [(s, [v[k] for k in keys]) for s, v in rows]
    return render(
        r,
        "preview.html",
        dict(
            title="Excel Preview",
            data=data,
            merged=bool(groups),
            error=error,
            keys=[t.mapping.get("labels", {}).get(key, key) for key in keys],
            t=t,
            ticket=signing.dumps(payload, salt="whole-requests"),
        ),
    )


def history_time():
    fmt = "%Y-%m-%dT%H:%M"
    return forms.DateTimeField(
        required=False,
        input_formats=[fmt],
        widget=forms.DateTimeInput(format=fmt, attrs={"type": "datetime-local"}),
    )


class HistoryFilter(forms.Form):
    since = history_time()
    until = history_time()


@admin_only
def history(r):
    query = r.GET.get("q", "").strip()
    needle = query.casefold()
    now = timezone.localtime()
    start = now.replace(hour=8, minute=0, second=0, microsecond=0)
    fmt = "%Y-%m-%dT%H:%M"
    defaults = {"since": start.strftime(fmt), "until": now.strftime(fmt)}
    if r.GET.get("all") == "1":
        values = {}
    elif "since" in r.GET or "until" in r.GET or query:
        values = r.GET
    else:
        values = defaults
    form = HistoryFilter(values)
    rows = []
    warning = ""
    if form.is_valid():
        since, until = form.cleaned_data["since"], form.cleaned_data["until"]
        batches = ExportBatch.objects.only("path", "created").order_by(
            "-created", "-pk"
        )
        if since and until and since > until:
            warning = (
                "Before 08:00, choose another time range or All time."
                if since == start and until == now.replace(second=0, microsecond=0)
                else "The start must be before the end."
            )
            batches = batches.none()
        if since:
            batches = batches.filter(created__gte=since)
        if until:
            # Include every second of the selected end minute.
            batches = batches.filter(
                created__lt=min(until, now) + timedelta(minutes=1), created__lte=now
            )
        for batch in batches.iterator():
            filename = PureWindowsPath(batch.path).name
            if needle in filename.casefold():
                exported = timezone.localtime(batch.created).strftime(
                    "%d/%m/%Y %H:%M:%S"
                )
                rows.append((batch.pk, filename, exported))
    return render(
        r,
        "history.html",
        dict(
            title="Export History",
            rows=rows,
            query=query,
            filters=form,
            warning=warning,
        ),
    )


@admin_only
def download(r, pk):
    batch = get_object_or_404(ExportBatch, pk=pk)
    path = settings.BASE_DIR / "exported_files" / batch.path
    if not path.is_file():
        raise Http404
    return FileResponse(path.open("rb"), as_attachment=True)
