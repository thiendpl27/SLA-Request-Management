from django.core.management.base import BaseCommand

from rms.excel import create_demo
from rms.models import EXPORT_KINDS, ExcelTemplate


class Command(BaseCommand):
    def handle(self, **options):
        for kind in EXPORT_KINDS:
            if not ExcelTemplate.objects.filter(kind=kind).exists():
                create_demo(kind)
