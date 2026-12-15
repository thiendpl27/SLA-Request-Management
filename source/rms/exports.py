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
    if kind == "PR":
        return Item.objects.filter(
            request__kind="PR", request__status__in=["PENDING", "IN_PROGRESS"],
            source__isnull=True,
        ).select_related("request__owner", "quotation").order_by("request_id", "pk")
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
        generated = []
        try:
            try:
                with transaction.atomic():
                    return review(r, generated)
            except Exception:
                for path in generated:
                    path.unlink(missing_ok=True)
                raise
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
            has_template=current(kind) is not None or (kind == "PR" and current("MRO") is not None),
        ),
    )


def selection(post):
    if "groups" in post or "items" in post:
        raise ValueError("Invalid selection")
    routes = {}
    for key in post:
        if key.startswith("route_"):
            pk = int(key[6:])
            values = post.getlist(key)
            if pk in routes or len(values) != 1 or values[0] not in ("PR", "MRO"):
                raise ValueError("Invalid destination")
            routes[pk] = values[0]
    if routes:
        if "requests" in post:
            raise ValueError("Mixed selection")
        return {"routes": sorted([pk, route] for pk, route in routes.items())}
    ids = sorted(int(n) for n in post.getlist("requests"))
    if not ids or len(ids) != Request.objects.filter(kind="MR", pk__in=ids).count():
        raise ValueError("Choose a destination per purchase item")
    return {"ids": ids}


def batches(payload):
    if "routes" in payload:
        routes = dict(payload["routes"])
        items = list(available("PR").filter(pk__in=routes))
        if len(items) != len(routes):
            raise ValueError("Items changed. Preview again.")
        parts = {}
        for item in items:
            target = routes[item.pk]
            if target == "MRO" and hasattr(item, "quotation"):
                raise ValueError("Already exported to MRO")
            parts.setdefault(target, []).append(item)
    else:
        items = list(available("MR").filter(request_id__in=payload["ids"]))
        if sorted({i.request_id for i in items}) != payload["ids"]:
            raise ValueError("Select pending requests")
        parts = {"MR": items}
    result = {}
    snapshot = []
    for kind, lines in parts.items():
        t = current(kind)
        if not t:
            raise ValueError("Check the template in System Settings and preview again.")
        snapshot.append([t.pk, [[i.pk, i.request.version] for i in lines]])
        result[kind] = (t, lines)
    if payload.setdefault("snapshot", snapshot) != snapshot:
        raise ValueError("Requests or templates changed. Preview again.")
    return result


def review(r, generated):
    reviewing = "ticket" in r.POST
    salt = "routed-export-v1"
    if reviewing:
        payload = signing.loads(r.POST["ticket"], salt=salt, max_age=900)
        if payload["admin"] != r.user.pk:
            raise ValueError("Invalid preview")
    else:
        payload = dict(selection(r.POST), admin=r.user.pk, merges=[])
    parts = batches(payload)
    groups = payload["merges"]
    error = ""

    def build():
        return [(t, merge_rows(compute(lines), [ids for route, ids in groups if route == kind]))
                for kind, (t, lines) in parts.items()]

    if reviewing:
        action = r.POST.get("action", "export")
        selected = [int(pk) for pk in r.POST.getlist("selected")]
        if action == "merge":
            matches = [k for k, (_, lines) in parts.items()
                       if set(selected).issubset({i.pk for i in lines})]
            if len(selected) < 2:
                error = tr("Select at least two ungrouped items")
            elif len(matches) != 1:
                error = tr("Select rows from one destination.")
            else:
                groups.append([matches[0], selected])
                try:
                    build()
                except ValueError as exc:
                    groups.pop()
                    error = tr(str(exc))
        elif action == "undo" and groups:
            groups.pop()
        elif action == "export":
            if selected:
                error = tr("Merge or clear the selection before exporting.")
            else:
                for template, rows in build():
                    publish(r.user, template, rows, generated)
                return redirect("/history/?all=1" if "routes" in payload else "/history/")
        else:
            raise ValueError("Invalid action")
    sheets = []
    for t, rows in build():
        keys = ordered(t)
        sheets.append(dict(t=t, data=[(s, [v[k] for k in keys]) for s, v in rows],
                           keys=[t.mapping.get("labels", {}).get(k, k) for k in keys]))
    return render(r, "preview.html", dict(
        title="Excel Preview", sheets=sheets, merged=bool(groups), error=error,
        can_merge=any(len(sheet["data"]) > 1 for sheet in sheets),
        ticket=signing.dumps(payload, salt=salt, compress=True), **sheets[0],
    ))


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
