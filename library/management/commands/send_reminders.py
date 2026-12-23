from django.core.management.base import BaseCommand

from library.services import send_reminders


class Command(BaseCommand):
    help = "Алу/қайтару мерзімі ертең аяқталатын оқырмандарға хабарлама жасайды (күн сайын 09:00)"

    def handle(self, *args, **options):
        self.stdout.write(f"Жіберілген ескертулер: {send_reminders()}")
