from django.core.management.base import BaseCommand
from django.db import connection
from datetime import datetime

class Command(BaseCommand):
    help = 'Truncate 31st day tables monthly on 20th'

    def handle(self, *args, **kwargs):
        log_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        tables = [
            'cdr_dom31', 'cdr_intinc31', 'cdr_intout31',
            'sum_dom31', 'sum_intinc31', 'sum_intout31'
        ]
        
        with connection.cursor() as cursor:
            for table in tables:
                try:
                    cursor.execute(f"TRUNCATE TABLE {table}")
                    self.stdout.write(self.style.SUCCESS(f"[{log_time}] Truncated table {table}"))
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f"[{log_time}] Failed to truncate {table}: {e}"))
