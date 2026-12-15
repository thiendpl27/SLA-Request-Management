import hashlib
import re
import uuid
from copy import copy
from pathlib import Path
from zipfile import ZipFile

from django.conf import settings
from django.utils import timezone
from openpyxl import Workbook, load_workbook
from openpyxl.drawing.image import Image
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import column_index_from_string, get_column_letter

from .models import EXPORT_KINDS, QuotationSource, ExcelTemplate, ExportBatch, ExportRow, ExportRowSource
from .permissions import audit
from .purchase import PURCHASE_FIELDS

KEYS = {
    "PR": list(PURCHASE_FIELDS),
    "MR": ["index", "number", "name", "model", "specification", "quantity"],
}
KEYS["MRO"] = KEYS["PR"]
FILES = {"PR": "Purchasing", "MRO": "MRO", "MR": "TE_SLA_Material_Requisition_List"}


def folder():
    return Path(settings.BASE_DIR) / "excel_templates"


def inspect_file(filename):
    if not re.fullmatch(r"[A-Za-z0-9_-]+\.xlsx", filename):
        raise ValueError("Invalid filename")
    path = folder() / filename
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 20000000:
        raise ValueError("Check template file")
    with ZipFile(path) as z:
        if sum(i.file_size for i in z.infolist()) > 80000000:
            raise ValueError("Workbook too large")
        if any(
            any(
                s in n.lower()
                for s in (
                    "vbaproject",
                    "activex",
                    "externallinks",
                    "embeddings",
                    "drawing",
                    "vml",
                )
            )
            for n in z.namelist()
        ):
            raise ValueError("Unsupported workbook objects")
    return load_workbook(path), hashlib.sha256(path.read_bytes()).hexdigest()


def validate(kind, filename, mapping):
    wb, digest = inspect_file(filename)
    ws = wb[mapping["sheet"]]
    start = mapping["start"]
    head = mapping["header"]
    cols = mapping["columns"]
    if (
        not 1 <= head < start <= 10000
        or not set(KEYS[kind]) == set(cols)
        or len(set(cols.values())) != len(cols)
    ):
        raise ValueError("Check mapping")
    for key, col in cols.items():
        if (
            not re.fullmatch("[A-Z]{1,3}", col)
            or column_index_from_string(col) > 16384
            or ws[f"{col}{head}"].value is None
        ):
            raise ValueError("Check header " + col)
    if any(area.max_row >= start for area in ws.merged_cells.ranges):
        raise ValueError("Merged data or footer not supported")
    if any(c.value is not None for c in ws._cells.values() if c.row >= start):
        raise ValueError("Nonempty data or footer")
    if kind in ("PR", "MRO") and not mapping.get("date_format"):
        raise ValueError("Date format required")
    mapping["labels"] = {
        key: str(ws[f"{col}{head}"].value) for key, col in cols.items()
    }
    mapping["sha256"] = digest
    return ws


def create_demo(kind):
    name = "DEMO_" + kind + ".xlsx"
    path = folder() / name
    wb = Workbook()
    ws = wb.active
    ws.title = "DEMO " + kind
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(KEYS[kind]))
    ws["A1"] = "DEMO TEMPLATE — " + EXPORT_KINDS[kind]
    ws["A1"].font = Font(size=16, bold=True)
    ws.row_dimensions[1].height = 32
    cols = {}
    for n, key in enumerate(KEYS[kind], 1):
        col = get_column_letter(n)
        cols[key] = col
        ws.column_dimensions[col].width = 28 if key in ["name", "specification"] else 17
        cell = ws.cell(
            2,
            n,
            {"index": "Item No.", "number": "Material Number", "rfq": "RFQ Date"}.get(
                key, key.title()
            ),
        )
        cell.fill = PatternFill("solid", fgColor="205DA8")
        cell.font = Font(color="FFFFFF", bold=True)
        ws.cell(3, n).alignment = Alignment(vertical="center", wrap_text=True)
    ws.row_dimensions[3].height = 65
    if not path.exists():
        with path.open("xb") as f:
            wb.save(f)
    mapping = dict(
        sheet=ws.title, header=2, start=3, columns=cols, date_format="yyyy-mm-dd"
    )
    validate(kind, name, mapping)
    return ExcelTemplate.objects.get_or_create(
        kind=kind, version="DEMO", defaults=dict(path=name, mapping=mapping)
    )[0]


def ordered(template):
    return sorted(
        template.mapping["columns"],
        key=lambda k: column_index_from_string(template.mapping["columns"][k]),
    )


def compute(items):
    result = []
    for i in items:
        values = {k: getattr(i, k, None) for k in KEYS[i.request.kind]}
        if any(
            not getattr(i, k)
            for k in (
                ["name", "specification", "unit", "category", "quantity", "purpose"]
                if i.request.kind == "PR"
                else ["name", "number", "model", "specification", "quantity", "purpose"]
            )
        ):
            raise ValueError("Missing required item information")
        values.update(index=len(result) + 1, quantity=i.quantity)
        result.append(([i], values))
    if not result:
        raise ValueError("Select items")
    return result


def merge_rows(rows, groups):
    """Combine selected source lines only, in the order of their first occurrence."""
    by_id = {sources[0].pk: (sources, values) for sources, values in rows}
    used = set()
    for group in groups:
        ids = set(group)
        if len(ids) < 2 or len(ids) != len(group) or used & ids or not ids.issubset(by_id):
            raise ValueError("Invalid selection")
        used.update(ids)
        ordered_ids = sorted(ids, key=lambda pk: by_id[pk][1]["index"])
        sources, values = by_id[ordered_ids[0]]
        for pk in ordered_ids[1:]:
            others, other = by_id.pop(pk)
            # A different unit, RFQ date, image reference or any other
            # exported field must never disappear in a consolidated line.
            if any(values[k] != other[k] for k in values if k not in ("index", "quantity")):
                raise ValueError("Different units or specifications")
            sources.extend(others)
            values["quantity"] += other["quantity"]
    result = list(by_id.values())
    for index, (_, values) in enumerate(result, 1):
        values["index"] = index
    return result


def generate(template, rows):
    cfg = template.mapping
    wb, digest = inspect_file(template.path)
    if cfg["sha256"] != digest:
        raise ValueError("Template changed. Register another version.")
    ws = wb[cfg["sheet"]]
    start = cfg["start"]
    for offset, (_, values) in enumerate(rows):
        row = start + offset
        if offset:
            ws.row_dimensions[row].height = (
                ws.row_dimensions[row].height or ws.row_dimensions[start].height
            )
            for cell in ws[start]:
                dest = ws.cell(row, cell.column)
                if not dest.has_style:
                    dest._style = copy(cell._style)
        for key, col in cfg["columns"].items():
            cell = ws[f"{col}{row}"]
            value = values[key]
            if key == "image":
                if value:
                    image = Image(value.path)
                    ratio = min(
                        1,
                        (ws.column_dimensions[col].width * 7 - 4) / image.width,
                        ((ws.row_dimensions[row].height or 15) * 1.3 - 2)
                        / image.height,
                    )
                    image.width *= ratio
                    image.height *= ratio
                    ws.add_image(image, cell.coordinate)
                continue
            cell.value = value
            if isinstance(value, str):
                cell.data_type = "s"
            if key == "rfq":
                cell.number_format = cfg["date_format"]
    if ws.print_area:
        for area in ws._print_area.ranges:
            if area.max_row >= start:
                area.max_row = max(area.max_row, start + len(rows) - 1)
    relative = Path(uuid.uuid4().hex) / (
        FILES[template.kind] + timezone.localtime().strftime("_%Y%m%d_%H%M%S.xlsx")
    )
    out = settings.BASE_DIR / "exported_files" / relative
    out.parent.mkdir()
    with out.open("xb") as f:
        try:
            wb.save(f)
        except Exception:
            f.close()
            out.unlink(missing_ok=True)
            raise
    return str(relative.as_posix())


def publish(user, template, rows, generated=None):
    path = generate(template, rows)
    if generated is not None:
        generated.append(settings.BASE_DIR / "exported_files" / path)
    batch = ExportBatch.objects.create(
        template=template, admin=user, path=path, count=sum(len(s) for s, v in rows)
    )
    requests = {}
    for sources, values in rows:
        row = ExportRow.objects.create(
            batch=batch, position=values["index"], quantity=values["quantity"]
        )
        for i in sources:
            link = QuotationSource if template.kind == "MRO" else ExportRowSource
            link.objects.create(row=row, item=i)
            requests[i.request_id] = i.request
    for obj in requests.values():
        if obj.status == "PENDING":
            obj.status = "IN_PROGRESS"
            obj.started = timezone.now()
            audit(user, "Start processing", obj, "PENDING", obj.status)
        obj.version += 1
        obj.save()
    audit(user, "Export Excel", batch, after=path)
    return batch
