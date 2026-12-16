from django.contrib import messages
from django.utils import timezone

from .forms import FIELDS
from .models import Equipment, Material
from .permissions import audit


def snapshot(obj):
    return {
        "status": obj.status,
        "version": obj.version,
        "items": [{k: str(v) for k, v in row.items()} for row in obj.items.values()],
    }


def save_lines(r, obj, forms, old, draft):
    before = snapshot(obj) if obj.pk else None
    if obj.pk:
        obj.version += 1
    if not draft:
        obj.submitted = obj.submitted or timezone.now()
        obj.status = "PENDING"
    obj.save()
    obj.items.all().delete()
    for index, f in enumerate(forms):
        d = f.cleaned_data
        if not d or d.get("DELETE"):
            continue
        i = f.save(commit=False)
        i.request = obj
        if obj.kind == "PR":
            i.rfq = timezone.localdate(obj.created)
            i.equipment = getattr(f, "device", None)
            if not draft and not (i.equipment and i.equipment.same_pair(i.model, i.brand)):
                # Resolve again inside the transaction, including earlier lines in this order.
                matches = Equipment.matching(i.model, i.brand, i.name).filter(active=True)
                i.equipment = matches.first()
            if i.image and not i.image._committed:
                i.image.save(i.image.name, i.image.file, save=False)
        else:
            i.material = Material.objects.filter(number=i.number).first()
        if not draft and not (i.material or i.equipment):
            fields = {k: getattr(i, k) for k in FIELDS[obj.kind]}
            fields.update(creator=r.user, editor=r.user)
            if obj.kind == "PR":
                if Equipment.objects.filter(name__iexact=i.name).exists():
                    messages.warning(r, "Similar equipment found. Check the catalog.")
                i.equipment = Equipment.objects.create(**fields)
                master = i.equipment
            else:
                i.material, new = Material.objects.get_or_create(
                    number=i.number, defaults=fields
                )
                master = i.material if new else None
            if master:
                audit(r.user, "Create", master)
        i.save()
    action = (
        "Save draft"
        if draft
        else (
            "Edit submitted request"
            if before and before["status"] == "PENDING"
            else "Submit request"
        )
    )
    audit(r.user, action, obj, before, snapshot(obj))
