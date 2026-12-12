from django import forms
from django.contrib.auth.password_validation import validate_password

from .models import Equipment, Item, Material, User
from .templatetags.language import tr
from .validators import safe_image

BASE = ["name", "model", "specification"]
FIELDS = {"PR": ["category", "brand", *BASE, "unit", "image"], "MR": ["number", *BASE]}
LABELS = {
    "name": "Item Name",
    "number": "Material Number",
    "purpose": "Purpose of Use",
    "rfq": "RFQ Date",
    "image": "Reference Image",
    "username": "Employee ID",
}


class PhotoForm(forms.ModelForm):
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
            raise forms.ValidationError("Keep at least one active admin.")
        return data

    def save(self, commit=True):
        u = super().save(False)
        u.is_superuser = u.is_staff = False
        if self.cleaned_data["password_new"]:
            u.set_password(self.cleaned_data["password_new"])
            u.temporary = True
        u.save()
        return u


def master_form(kind, model):
    if model == User:
        return Account
    return forms.modelform_factory(
        model,
        form=PhotoForm,
        fields=FIELDS[kind] + ["active"],
        labels=LABELS,
        widgets={
            "image": forms.FileInput(),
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
        localized(self)
        for field in self.fields.values():
            field.required = False
        self.fields["quantity"].min_value = 0
        for k in ["model", "brand"]:
            if k in self.fields:
                self.fields[k].widget.attrs["placeholder"] = "N/A"

    def clean(self):
        d = super().clean()
        if not self.draft:
            required = ["name", "specification", "quantity", "purpose"] + (
                ["category", "unit"] if self.kind == "PR" else ["number", "model"]
            )
            for key in required:
                if not d.get(key):
                    self.add_error(key, "Required")
        if d.get("quantity") is not None and d["quantity"] <= 0:
            self.add_error("quantity", "Quantity must be positive.")
        if self.kind == "PR" and d.get("origin"):
            self.device = Equipment.objects.filter(pk=d["origin"], active=True).first()
            if not self.device:
                self.add_error(None, "Equipment unavailable")
        if (
            self.kind == "MR"
            and Material.objects.filter(number=d.get("number"), active=False).exists()
        ):
            self.add_error("number", "Inactive")
        return d


def lines(kind, request, old, draft):
    keys = (
        FIELDS[kind]
        + ["quantity", "purpose"]
        + (["remarks", "rfq"] if kind == "PR" else [])
    )
    cls = forms.modelform_factory(
        Item,
        form=Line,
        fields=keys,
        labels=LABELS,
        widgets={
            "rfq": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
            "image": forms.FileInput(),
            "specification": forms.Textarea(attrs={"rows": 2}),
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
        {**forms.model_to_dict(i, fields=keys), "origin": i.equipment_id} for i in old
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
