from getpass import getpass

from django.contrib.auth.password_validation import validate_password
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from rms.excel import create_demo
from rms.models import KINDS, Equipment, Item, Material, Request, User


class Command(BaseCommand):
    @transaction.atomic
    def handle(self, **options):
        if User.objects.exists() or Request.objects.exists():
            raise CommandError("Use an empty DEMO database only")
        for role in ("ADMIN", "USER"):
            user = User(
                username="DEMO-" + role,
                role=role,
                full_name="Demo " + role.title(),
                team="DEMO",
            )
            password = getpass(user.username + " password: ")
            validate_password(password, user)
            if password != getpass("Repeat: "):
                raise CommandError("Mismatch")
            user.set_password(password)
            user.save()
        for kind in (*KINDS, "MRO"):
            create_demo(kind)
        for index, (name, model, brand, spec) in enumerate(
            [
                ("Cooling Fan", "F491", "Koonie", "USB, 5 V"),
                ("Wired Mouse", "MS116", "Dell", "USB optical"),
                ("Storage Cabinet", "N/A", "N/A", "Steel, 4 shelves"),
                ("FPC", "F12", "", "12 pins"),
                ("Test Fixture Cable", "C24", "", "24 V"),
                ("Connector", "X2", "", "2 pins"),
            ]
        ):
            pr = index < 3
            values = dict(name=name, model=model, specification=spec)
            if pr:
                values.update(brand=brand, category="Equipment", unit="pcs")
            else:
                values.update(number=f"000{index}")
            product = (Equipment if pr else Material).objects.create(
                **values, creator=user, editor=user
            )
            for n in range(2):
                status = (
                    ["PENDING", "IN_PROGRESS", "COMPLETED", "DRAFT"][(index + n) % 4]
                    if index != 3
                    else "PENDING"
                )
                now = timezone.now()
                req = Request.objects.create(
                    owner=user,
                    kind="PR" if pr else "MR",
                    status=status,
                    submitted=None if status == "DRAFT" else now,
                    started=now if status in ("IN_PROGRESS", "COMPLETED") else None,
                    completed=now if status == "COMPLETED" else None,
                )
                Item.objects.create(
                    request=req,
                    quantity=10 + n * 5,
                    purpose="DEMO",
                    equipment=product if pr else None,
                    material=None if pr else product,
                    **values,
                )
