from django import forms
from django.contrib.auth.forms import UsernameField
from django.contrib.auth.password_validation import validate_password

from .models import Equipment, Item, Material, User
from .templatetags.language import tr
from .purchase import PURCHASE_FIELDS
from .validators import safe_image

BASE = ["name", "model", "specification"]
FIELDS = {"PR": ["category", "brand", *BASE, "unit", "image"], "MR": ["number", *BASE]}
LABELS = {
    "name": "Item Name",
    "number": "Material Number",
    "purpose": "Purpose of Use",
    "rfq": "RFQ Date",
    "stock": "Current Stock",
    "image": "Reference Image",
    "username": "Employee ID",
}


CATEGORIES = {
    "IM01": "Jigs and molds / 治具模具",
    "IM02": "Equipment, instruments and tools / 設備儀器工具",
    "IM03": "Computers and accessories / 電腦及相關配件",
    "IM04": "Spare parts / 零配件",
    "IM05": "Repairs / 維修",
    "IM06": "Production supplies / 生產用品",
    "IM07": "Office supplies / 事務用品",
    "IM08": "Daily necessities / 日用百貨",
    "IM09": "Welfare and safety / 福利安全",
    "IM10": "Engineering and relocation / 工程搬遷",
    "IM11": "Miscellaneous / 雜項",
}


class PhotoForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if "category" in self.fields:
            choices = [("", "—")] + [(k, f"{k} {v}") for k, v in CATEGORIES.items()]
            previous = self.initial.get("category")
            if previous and previous not in CATEGORIES:
                choices.append((previous, previous))
            self.fields["category"] = forms.ChoiceField(choices=choices, label="Category")


    def clean_image(self):
        return safe_image(self.cleaned_data.get("image"))


class Account(forms.ModelForm):
    password_new = forms.CharField(
        label="Temporary password", widget=forms.PasswordInput, required=False
    )

    class Meta:
        model = User
        fields = ["username", "full_name", "department", "team", "role", "is_active"]
        labels = LABELS

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.fields["password_new"].required = not self.instance.pk

    def _post_clean(self):
        super()._post_clean()
        password = self.cleaned_data.get("password_new")
        if password:
            try:
                validate_password(password, self.instance)
            except forms.ValidationError as exc:
                self.add_error("password_new", exc)

    def clean(self):
        data = super().clean()
        if (
            self.instance.pk
            and not (data.get("is_active") and data.get("role") == "ADMIN")
            and not User.objects.filter(role="ADMIN", is_active=True)
            .exclude(pk=self.instance.pk)
            .exists()
        ):
            raise forms.ValidationError(tr("Keep at least one active admin."))
        return data

    def save(self, commit=True):
        u = super().save(False)
        u.is_superuser = u.is_staff = False
        if self.cleaned_data["password_new"]:
            u.set_password(self.cleaned_data["password_new"])
            u.temporary = True
        u.save()
        return u


class EquipmentForm(PhotoForm):
    def clean(self):
        data = super().clean()
        if not self.errors and (not self.instance.pk or
                {"model", "brand", "name"}.intersection(self.changed_data)):
            if Equipment.matching(**data).exclude(pk=self.instance.pk).exists():
                raise forms.ValidationError(tr("Equipment already exists"))
        return data


def master_form(kind, model):
    if model == User:
        return Account
    fields = (["model", "number", "name", "specification", "image", "unit"]
              if kind == "MR" else FIELDS[kind].copy())
    fields.insert(fields.index("unit"), "stock")
    return forms.modelform_factory(
        model,
        form=EquipmentForm if kind == "PR" else PhotoForm,
        fields=fields + ["active"],
        labels=LABELS | {"model": "Product Model", "image": "Image"} if kind == "MR" else LABELS,
        widgets={
            "image": forms.FileInput(attrs={"accept": "image/jpeg,image/png"}),
            "stock": forms.TextInput(attrs={"inputmode": "decimal", "pattern": r"[0-9]+([.,][0-9]{1,3})?"}),
            "specification": forms.Textarea(attrs={"rows": 3}),
        },
    )


class Line(PhotoForm):
    origin = forms.IntegerField(
        required=False, widget=forms.HiddenInput, min_value=1, max_value=2**63 - 1
    )

    def __init__(self, *args, draft=False, kind=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.kind = kind
        self.draft = draft
        self.fields["quantity"].widget = forms.TextInput(attrs={"inputmode": "decimal"})
        localized(self)
        for field in self.fields.values():
            field.required = False
        self.submit_fields = ["name", "specification", "quantity", "purpose"] + (
            ["category", "unit"] if kind == "PR" else ["number", "model"]
        )
        for key in self.submit_fields:
            self.fields[key].widget.attrs["data-required"] = tr("Required")
        if kind == "PR":
            self.fields["image"].widget.attrs["data-required"] = tr("An equipment photo is required to submit.")
        self.fields["quantity"].min_value = 0
        for k in ["model", "brand"]:
            if k in self.fields:
                self.fields[k].widget.attrs["placeholder"] = "N/A"

    def clean(self):
        d = super().clean()
        if not self.draft:
            for key in self.submit_fields:
                if not d.get(key):
                    self.add_error(key, tr("Required"))
        if d.get("quantity") is not None and d["quantity"] <= 0:
            self.add_error("quantity", tr("Quantity must be positive."))
        # Images belong to the selected identity, not to the form row.
        if self.kind == "MR":
            self.identity_changed = self.initial.get("number") != d.get("number")
        else:
            self.identity_changed = (
                self.initial.get("origin") != d.get("origin")
                or any((self.initial.get(k) or "").strip().casefold() !=
                       (d.get(k) or "").strip().casefold() for k in ("model", "brand"))
            )
        if self.identity_changed and not self.files.get(self.add_prefix("image")):
            d["image"] = False
        if self.kind == "PR" and d.get("origin"):
            self.device = Equipment.objects.filter(pk=d["origin"], active=True).first()
            if not self.device:
                self.add_error(None, tr("Equipment unavailable"))
            elif not self.device.same_pair(d.get("model"), d.get("brand")):
                self.device = None
                d["origin"] = None
        if self.kind == "PR" and not self.draft and not self.errors:
            match = getattr(self, "device", None)
            if not match or not match.same_pair(d.get("model"), d.get("brand")):
                match = Equipment.matching(**d).first()
            if match and not match.active:
                self.add_error(None, tr("Equipment unavailable"))
        if self.kind == "PR" and "image" not in self.errors:
            device = getattr(self, "device", None)
            if not self.files.get(self.add_prefix("image")):
                previous = None if self.identity_changed else self.initial.get("image")
                d["image"] = previous or (device.image if device else None) or False
            photo = d.get("image")
            available = photo and (
                not getattr(photo, "_committed", False) or photo.storage.exists(photo.name)
            )
            if not self.draft and not available:
                self.add_error("image", tr("An equipment photo is required to submit."))
        if (
            self.kind == "MR"
            and Material.objects.filter(number=d.get("number"), active=False).exists()
        ):
            self.add_error("number", tr("Inactive"))
        return d


def lines(kind, request, old, draft):
    keys = [key for key in PURCHASE_FIELDS if key not in ("index", "rfq")] if kind == "PR" else FIELDS[kind] + ["quantity"]
    keys.append("purpose")
    if kind == "MR":
        keys.append("image")
    cls = forms.modelform_factory(
        Item,
        form=Line,
        fields=keys,
        labels=LABELS | PURCHASE_FIELDS | {"specification": "Specification"} if kind == "PR" else LABELS | {"model": "Product Model", "name": "Material Name", "image": "Image (optional)"},
        widgets={
            "image": forms.FileInput(attrs={"accept": "image/jpeg,image/png"}),
            "specification": forms.Textarea(attrs={"rows": 5 if kind == "PR" else 2}),
        },
    )
    factory = forms.formset_factory(
        cls,
        extra=0 if old else 1,
        can_delete=True,
        max_num=100,
        validate_max=True,
        absolute_max=120,
    )
    initial = [
        {**forms.model_to_dict(i, fields=keys), "origin": i.equipment_id}
        for i in old
    ]
    return factory(
        request.POST if request.method == "POST" else None,
        request.FILES or None,
        initial=initial,
        form_kwargs=dict(kind=kind, draft=draft),
    )


def localized(form):
    for name, field in form.fields.items():
        field.label = tr(field.label or name.replace("_", " ").capitalize())
        if "placeholder" in field.widget.attrs:
            field.widget.attrs["placeholder"] = tr(field.widget.attrs["placeholder"])
        if isinstance(field, forms.ChoiceField):
            field.choices = [(value, tr(label)) for value, label in field.choices]
    return form


class LocalAccount(forms.ModelForm):
    password = forms.CharField(
        strip=False,
        max_length=128,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )

    class Meta:
        model = User
        fields = ["username", "full_name"]
        field_classes = {"username": UsernameField}
        widgets = {
            "username": forms.TextInput(
                attrs={"autocomplete": "username", "autofocus": True}
            ),
            "full_name": forms.TextInput(attrs={"autocomplete": "name"}),
        }

    def _post_clean(self):
        super()._post_clean()
        password = self.cleaned_data.get("password")
        if password:
            try:
                validate_password(password, self.instance)
            except forms.ValidationError as exc:
                self.add_error("password", exc)
