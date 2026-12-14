from django.db import migrations, models


def number_existing(apps, schema_editor):
    requests = apps.get_model("rms", "Request").objects.using(schema_editor.connection.alias)
    counters = apps.get_model("rms", "RequestCounter").objects.using(schema_editor.connection.alias)
    for kind in ("PR", "MR"):
        last = 0
        cursor = 0
        while True:
            rows = list(requests.filter(kind=kind, pk__gt=cursor).order_by("pk").only("pk")[:300])
            if not rows:
                break
            for row in rows:
                last += 1
                row.serial = last
            requests.bulk_update(rows, ["serial"])
            cursor = rows[-1].pk
        counters.create(kind=kind, last=last)


class Migration(migrations.Migration):
    dependencies = [("rms", "0005_material_image")]
    operations = [
        migrations.CreateModel(
            name="RequestCounter",
            fields=[
                ("kind", models.CharField(max_length=2, primary_key=True, serialize=False,
                    choices=[("PR", "Purchase Request"), ("MR", "Material Request")])),
                ("last", models.PositiveBigIntegerField(default=0)),
            ],
        ),
        migrations.AddField(
            model_name="request", name="serial",
            field=models.PositiveBigIntegerField(editable=False, null=True),
        ),
        migrations.RunPython(number_existing, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="request", name="serial",
            field=models.PositiveBigIntegerField(editable=False),
        ),
        migrations.AddConstraint(
            model_name="request",
            constraint=models.UniqueConstraint(fields=["kind", "serial"], name="unique_request_serial"),
        ),
    ]
