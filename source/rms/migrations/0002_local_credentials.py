from django.db import migrations
from rms.account_store import install


class Migration(migrations.Migration):
    dependencies = [("rms", "0001_initial")]
    operations = [migrations.RunPython(install)]
