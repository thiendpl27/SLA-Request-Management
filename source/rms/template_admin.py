"""Admin-only workbook upload, header inspection and versioned activation."""
from collections import defaultdict
from pathlib import Path
import re
import unicodedata
import uuid
from zipfile import BadZipFile, ZipFile

from defusedxml.ElementTree import fromstring

from django import forms
from django.conf import settings
from django.core import signing
from django.db import transaction
from django.http import FileResponse, Http404
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET
from openpyxl.styles.numbers import is_date_format

from .excel import folder, inspect_file, validate
from .models import ExcelTemplate, EXPORT_KINDS
from .permissions import admin_only, audit
from . import network
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.core.exceptions import PermissionDenied
from .purchase import PURCHASE_FIELDS
from .templatetags.language import TRANSLATIONS, tr

FIELDS = {"MRO": PURCHASE_FIELDS, "PR": PURCHASE_FIELDS, "MR": {
    "index": "Item No.", "number": "Material Number", "name": "Material Name",
    "model": "Model", "specification": "Specification", "quantity": "Quantity",
}}
ALIASES = {
    "index": ["No.", "STT", "Item No", "序号"],
    "name": ["Name", "Tên liệu", "Tên vật tư", "品名"],
    "model": ["询价型号", "詢價型號"],
    "brand": ["询价品牌", "詢價品牌"],
    "category": ["類別"],
    "specification": ["Specification", "Thông số", "规格描述", "規格描述（包含材質）"],
    "quantity": ["Quantity", "Số lượng", "需求數量"],
    "image": ["Image", "Reference Image", "参考图片/图档", "参考图片/图纸", "參考圖片/圖檔"],
    "rfq": ["询价日期", "詢價日期"],
    "unit": ["單位"],
    "remarks": ["備註"],
}
ERROR = "Use a blank .xlsx template without data, formulas, drawings, macros or footers (max 20 MB)."
SALT = "workbook-upload-v1"


def normalized(text):
    return re.sub(r"[\W_]", "", unicodedata.normalize("NFKC", text).casefold())


def suggest(key, label, options):
    terms = [label, *ALIASES.get(key, [])]
    terms.extend(lang.get(label, label) for lang in TRANSLATIONS.values())
    names = {normalized(term) for term in terms}
    matches = [col for col, text in options if any(
        normalized(part) in names for part in [text, *text.split("/")]
    )]
    return matches[0] if len(matches) == 1 else ""


def header_rows(wb, kind):
    for ws in wb.worksheets:
        if ws.sheet_state != "visible":
            continue
        rows = defaultdict(list)
        for cell in ws._cells.values():
            if cell.value is not None and cell.row < 10000 and cell.data_type == "s":
                rows[cell.row].append((cell.column_letter, str(cell.value)))
        for row, options in sorted(rows.items()):
            if len(FIELDS[kind]) <= len(options) <= 256:
                yield ws.title, row, options


class MappingForm(forms.Form):
    start = forms.IntegerField(max_value=10000)

    def __init__(self, kind, row, options, data=None):
        super().__init__(data)
        self.fields["start"].label = tr("First data row")
        self.fields["start"].initial = row + 1
        choices = [("", "—")] + [(col, f"{col} · {name}") for col, name in options]
        for key, label in FIELDS[kind].items():
            self.fields[key] = forms.ChoiceField(
                label=tr(label), choices=choices, initial=suggest(key, label, options)
            )


def current(kind):
    return ExcelTemplate.objects.filter(kind=kind).order_by("-pk").first()


@admin_only
@require_GET
def download(r, kind):
    t = current(kind)
    if not t:
        raise Http404
    try:
        _, digest = inspect_file(t.path)
    except (ValueError, OSError, BadZipFile, KeyError):
        raise Http404
    if t.mapping["sha256"] != digest:
        raise Http404
    return FileResponse((folder() / t.path).open("rb"), as_attachment=True,
                        filename=f"SLA_{kind}_{t.version}.xlsx")


def check_upload(path):
    with path.open("rb") as stream:
        if stream.read(4) != b"PK\x03\x04":
            raise ValueError
    with ZipFile(path) as archive:
        if sum(part.file_size for part in archive.infolist()) > 80000000:
            raise ValueError
        for name in archive.namelist():
            if name.endswith("/"):
                continue
            if not name.lower().endswith((".xml", ".rels")):
                raise ValueError
            if name.endswith(".rels"):
                if any(link.get("TargetMode") == "External"
                       for link in fromstring(archive.read(name))):
                    raise ValueError
        if b"macroenabled" in archive.read("[Content_Types].xml").lower():
            raise ValueError


def wizard(r, ctx):
    token = r.POST.get("upload_token")
    if token:
        info = signing.loads(token, salt=SALT, max_age=1800)
        if info["admin"] != r.user.pk:
            raise ValueError
        kind, filename = info["kind"], info["file"]
        wb, digest = inspect_file(filename)
        if info["digest"] != digest:
            raise ValueError
    else:
        kind = r.POST["kind"]
        upload = r.FILES.get("workbook")
        if (kind not in EXPORT_KINDS or not upload or upload.size > 20000000
                or Path(upload.name).suffix.lower() != ".xlsx"):
            raise ValueError
        filename = uuid.uuid4().hex + ".xlsx"
        path = folder() / filename
        with path.open("xb") as stream:
            for chunk in upload.chunks():
                stream.write(chunk)
        try:
            check_upload(path)
            wb, digest = inspect_file(filename)
            if any(c.data_type == "f" for ws in wb.worksheets for c in ws._cells.values()):
                raise ValueError
            if not next(header_rows(wb, kind), None):
                raise ValueError
        except Exception:
            path.unlink(missing_ok=True)
            raise
        info = dict(admin=r.user.pk, kind=kind, file=filename, digest=digest)
        token = signing.dumps(info, salt=SALT)
    candidates = list(header_rows(wb, kind))
    selected = int(r.POST.get("candidate", "0"))
    if not 0 <= selected < len(candidates):
        raise ValueError
    sheet, row, options = candidates[selected]
    form = MappingForm(kind, row, options, r.POST if "activate" in r.POST else None)
    ctx.update(upload_token=token, kind_name=EXPORT_KINDS[kind], selected=selected,
               candidates=[(s, n) for s, n, _ in candidates], mapping=form)
    if not form.is_valid():
        return
    values = form.cleaned_data
    cols = {key: values[key] for key in FIELDS[kind]}
    cfg = dict(sheet=sheet, header=row, start=values["start"], columns=cols)
    if kind in ("PR", "MRO"):
        fmt = wb[sheet][cols["rfq"] + str(cfg["start"])].number_format
        cfg["date_format"] = fmt if is_date_format(fmt) else "yyyy-mm-dd"
    try:
        validate(kind, filename, cfg)
    except ValueError:
        form.add_error(None, tr("Check column assignments and the first empty row."))
        return
    with transaction.atomic():
        if ExcelTemplate.objects.filter(path=filename).exists():
            raise ValueError
        version = timezone.localtime().strftime("%Y%m%d-%H%M%S") + "-" + filename[:6]
        template = ExcelTemplate.objects.create(kind=kind, path=filename, version=version, mapping=cfg)
        audit(r.user, "Register template", template)
    return redirect("/settings/")


def local_host(r):
    return (getattr(settings, "PORTABLE_NETWORK", None)
            and r.META.get("REMOTE_ADDR") in ("127.0.0.1", "::1")
            and r.get_host().split(":")[0].lower() in ("localhost", "127.0.0.1"))


@admin_only
@require_POST
def save_network(r):
    if not local_host(r):
        raise PermissionDenied
    ip = r.POST.get("ip", "").strip()
    port = r.POST.get("port", "")
    if (ip and ip not in network.private_addresses()) or not re.fullmatch(
            r"[0-9]{4,5}", port) or not 1024 <= int(port) <= 65535:
        messages.error(r, "Select a detected IPv4 address and a port from 1024 to 65535.")
    else:
        try:
            network.save(ip, int(port))
        except OSError:
            messages.error(r, "Cannot save LAN settings. Check folder permissions.")
        else:
            messages.success(r, "Saved. Restart SLA_RMS.exe to apply network changes.")
    return redirect("/settings/")


@admin_only
def setup(r):
    ctx = dict(title="System Settings", network=getattr(settings, "PORTABLE_NETWORK", None),
               templates=[(kind, name, current(kind)) for kind, name in EXPORT_KINDS.items()])
    if local_host(r):
        addresses = network.private_addresses()
        ctx.update(host_settings=network.load(), addresses=addresses, wifi=network.wifi_addresses())
    if r.method == "POST":
        try:
            response = wizard(r, ctx)
            if response:
                return response
        except signing.BadSignature:
            ctx["error"] = "Please choose the file again."
        except Exception:
            ctx["error"] = ERROR
    return render(r, "settings.html", ctx)
