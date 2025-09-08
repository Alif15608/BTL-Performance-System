from django.core.management.base import BaseCommand
from django.db import transaction, connection

class Command(BaseCommand):
    help = 'Delete from raw_cdr02'

    def handle(self, *args, **kwargs):
        batch_size = 20000 

        while True:
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"SELECT rawid FROM raw_cdr02 LIMIT {batch_size}"
                    )
                    record_ids = [row[0] for row in cursor.fetchall()]

                    if not record_ids:
                        break  

                    format_ids = ','.join(map(str, record_ids))
                    cursor.execute(
                        f"DELETE FROM raw_cdr02 WHERE rawid IN ({format_ids})"
                    )
