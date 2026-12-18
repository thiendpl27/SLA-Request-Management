import uuid

from asgiref.sync import sync_to_async
from django.contrib.auth.hashers import check_password
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
from django.db import models as m
from django.db import transaction
from django.db.models import Q

from . import account_store

P = "Purchase Request"
M = "Material Request"
KINDS = {"PR": P, "MR": M}
STATES = {
    "DRAFT": "Draft",
    "PENDING": "Pending",
    "IN_PROGRESS": "In Progress",
    "COMPLETED": "Completed",
    "REJECTED": "Rejected",
}


class User(AbstractUser):
    full_name = m.CharField(max_length=150)
    department = m.CharField(max_length=80, default="SLA")
    team = m.CharField(max_length=80, blank=True)
    role = m.CharField(
        max_length=5, choices={"USER": "User", "ADMIN": "Admin"}, default="USER"
    )
    temporary = m.BooleanField(default=False)
    REQUIRED_FIELDS = ["full_name"]

    @property
    def admin(self):
        return self.role == "ADMIN" or self.is_superuser

    def check_password(self, raw_password):
        encoded = account_store.credential(self) if self.pk else self.password
        return check_password(raw_password, encoded or "!")

    async def acheck_password(self, raw_password):
        return await sync_to_async(self.check_password)(raw_password)

    def has_usable_password(self):
        if self.password.startswith(account_store.MARK):
            from django.contrib.auth.hashers import is_password_usable

            return is_password_usable(account_store.credential(self) or "!")
        return super().has_usable_password()

    @transaction.atomic
    def save(self, *a, **kw):
        if self.is_superuser:
            self.role = "ADMIN"
        fields = kw.get("update_fields")
        if fields is not None and not set(fields).intersection(
            {"username", "full_name", "role", "is_active", "password", "is_superuser"}
        ):
            return super().save(*a, **kw)
        encoded = self.password
        if encoded.startswith(account_store.MARK):
            encoded = account_store.previous(self.pk, encoded)
        self.password = account_store.marker(encoded)
        super().save(*a, **kw)
        account_store.write(self, encoded)


def ref(cls, **kw):
    return m.ForeignKey(cls, m.PROTECT, **kw)


class Stamp(m.Model):
    created = m.DateTimeField(auto_now_add=True, db_index=True)
    updated = m.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Product(m.Model):
    name = m.CharField(max_length=160, db_index=True)
    model = m.CharField(max_length=120, blank=True)
    specification = m.TextField(max_length=2000)

    class Meta:
        abstract = True


class Device(m.Model):
    category = m.CharField(max_length=120, blank=True)
    brand = m.CharField(max_length=120, blank=True)
    unit = m.CharField(max_length=30, blank=True)
    image = m.ImageField(blank=True)

    class Meta:
        abstract = True


class Master(Product, Stamp):
    stock = m.DecimalField(max_digits=12, decimal_places=3, blank=True, null=True,
                           validators=[MinValueValidator(0)])
    creator = ref(User, related_name="+")
    editor = ref(User, related_name="+")
    active = m.BooleanField(default=True)

    class Meta:
        abstract = True


class EquipmentManager(m.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(deleted=False)


class Equipment(Master, Device):
    deleted = m.BooleanField(default=False, editable=False)
    objects = EquipmentManager()


    def same_pair(self, model, brand):
        def normalize(value):
            return (value or "N/A").strip().casefold()
        return normalize(self.model) == normalize(model) and normalize(self.brand) == normalize(brand)

    @classmethod
    def matching(cls, model="", brand="", name="", **kwargs):
        rows = cls.objects.all()
        incomplete = False
        for field, value in (("model", model), ("brand", brand)):
            value = (value or "").strip()
            if value.casefold() in ("", "n/a"):
                incomplete = True
                rows = rows.filter(Q(**{field: ""}) | Q(**{field + "__iexact": "N/A"}))
            else:
                rows = rows.filter(**{field + "__iexact": value})
        if incomplete:
            rows = rows.filter(name__iexact=name.strip())
        return rows.order_by("-active", "pk")


class Material(Master):
    unit = m.CharField(max_length=30, blank=True)
    image = m.ImageField(blank=True)
    number = m.CharField(max_length=80, unique=True)


class RequestCounter(m.Model):
    kind = m.CharField(max_length=2, choices=KINDS, primary_key=True)
    last = m.PositiveBigIntegerField(default=0)


class Request(Stamp):
    serial = m.PositiveBigIntegerField(editable=False, null=True)
    token = m.UUIDField(default=uuid.uuid4, unique=True)
    owner = ref(User)
    kind = m.CharField(max_length=2, choices=KINDS)
    rejection_unread = m.BooleanField(default=False)
    status = m.CharField(max_length=12, choices=STATES, default="DRAFT", db_index=True)
    submitted = m.DateTimeField(null=True, db_index=True)
    started = m.DateTimeField(null=True)
    completed = m.DateTimeField(null=True)
    version = m.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            m.UniqueConstraint(fields=["kind", "serial"], name="unique_request_serial"),
            m.CheckConstraint(
                condition=(Q(status="DRAFT", serial__isnull=True)
                           | (~Q(status="DRAFT") & Q(serial__isnull=False, serial__gt=0))),
                name="serial_only_after_submission",
            ),
        ]

    def save(self, *args, **kwargs):
        if self.status == "DRAFT":
            self.serial = None
        if self.status == "DRAFT" or self.serial is not None:
            return super().save(*args, **kwargs)
        # BEGIN IMMEDIATE orders first submissions across employees, including draft edits.
        with transaction.atomic():
            counter, _ = RequestCounter.objects.select_for_update().get_or_create(kind=self.kind)
            counter.last += 1
            counter.save(update_fields=["last"])
            self.serial = counter.last
            if kwargs.get("update_fields") is not None:
                kwargs["update_fields"] = set(kwargs["update_fields"]) | {"serial"}
            return super().save(*args, **kwargs)

    @property
    def code(self):
        return f"{self.kind}-{self.serial:05}" if self.serial is not None else ""

    @property
    def export_status(self):
        lines = list(self.items.all())
        count = sum(hasattr(i, "source") or hasattr(i, "quotation") for i in lines)
        if not count:
            return "Not Exported"
        return "Exported" if count == len(lines) else "Partially Exported"

    @property
    def exported(self):
        return self.export_status == "Exported"

    @property
    def rejectable(self):
        return self.kind in KINDS and self.status in ("PENDING", "IN_PROGRESS")

    @property
    def commentable(self):
        return self.status in ("PENDING", "REJECTED")

    @property
    def editable(self):
        return (
            self.status in ("DRAFT", "PENDING")
            and not self.items.filter(Q(source__isnull=False) | Q(quotation__isnull=False)).exists()
        )


class RequestComment(m.Model):
    unread = m.BooleanField(default=False)
    request = m.ForeignKey(Request, m.CASCADE, related_name="comments")
    author = ref(User)
    body = m.TextField(max_length=2000)
    created = m.DateTimeField(auto_now_add=True)
    version = m.PositiveIntegerField()

    class Meta:
        ordering = ["-pk"]


class Item(Product, Device):
    request = m.ForeignKey(Request, m.CASCADE, related_name="items")
    equipment = ref(Equipment, null=True, blank=True)
    material = ref(Material, null=True, blank=True)
    number = m.CharField(max_length=80, blank=True)
    quantity = m.DecimalField(max_digits=12, decimal_places=3, null=True)
    purpose = m.CharField(max_length=500)
    remarks = m.CharField(max_length=500, blank=True)
    rfq = m.DateField(null=True, blank=True)

    class Meta:
        ordering = ["id"]
        constraints = [
            m.CheckConstraint(condition=Q(quantity__gt=0), name="positive_quantity"),
            m.CheckConstraint(
                condition=Q(material=None) | Q(equipment=None), name="one_origin"
            ),
        ]


EXPORT_KINDS = {"PR": "Purchasing", "MRO": "MRO", "MR": M}


class ExcelTemplate(m.Model):
    kind = m.CharField(max_length=3, choices=EXPORT_KINDS)
    version = m.CharField(max_length=50)
    path = m.CharField(max_length=200)
    mapping = m.JSONField()

    class Meta:
        unique_together = [("kind", "version")]


class ExportBatch(m.Model):
    template = ref(ExcelTemplate)
    admin = ref(User)
    created = m.DateTimeField(auto_now_add=True)
    path = m.CharField(max_length=250, unique=True)
    count = m.PositiveIntegerField()
    status = m.CharField(max_length=20, default="EXPORTED")


class ExportRow(m.Model):
    batch = ref(ExportBatch, related_name="rows")
    position = m.PositiveIntegerField()
    quantity = m.DecimalField(max_digits=18, decimal_places=3)


class ExportRowSource(m.Model):
    row = ref(ExportRow, related_name="sources")
    item = m.OneToOneField(Item, m.PROTECT, related_name="source")


class QuotationSource(m.Model):
    row = ref(ExportRow, related_name="quotation_sources")
    item = m.OneToOneField(Item, m.PROTECT, related_name="quotation")


class AuditLog(m.Model):
    actor = ref(User)
    created = m.DateTimeField(auto_now_add=True)
    action = m.CharField(max_length=80)
    target = m.CharField(max_length=100, db_index=True)
    before = m.JSONField(null=True)
    after = m.JSONField(null=True)
