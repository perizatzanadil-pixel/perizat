from django.core.management.base import BaseCommand

from library.services import expire_reservations


class Command(BaseCommand):
    help = "Алу күні өткен брондауларды жабады (cron арқылы күн сайын 00:05-те іске қосылады)"

    def handle(self, *args, **options):
        self.stdout.write(f"Мерзімі өткен брондаулар жабылды: {expire_reservations()}")
