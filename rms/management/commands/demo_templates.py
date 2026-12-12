from django.core.management.base import BaseCommand

from rms.excel import create_demo
from rms.models import KINDS


class Command(BaseCommand):
    def handle(self, **options):
        for kind in KINDS:
            create_demo(kind)
