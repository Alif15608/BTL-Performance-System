from django.core.management.base import BaseCommand
from django.db import connection
from datetime import datetime, timedelta
import os

LOG_DIR = 'logs'
LOG_FILE = 'truncate_log.txt'

class Command(BaseCommand):
    help = 'Truncate tables with date suffix 20 days before today'

    def handle(self, *args, **kwargs):
        if not os.path.exists(LOG_DIR):
            os.makedirs(LOG_DIR)

        log_path = os.path.join("logs", "truncate_log.txt")

        today = datetime.today()
        log_lines = []
        log_lines.append(f"\n=== Script Run: {today.strftime('%Y-%m-%d %H:%M:%S')} ===")

        target_date = today - timedelta(days=20)
        day_suffix = target_date.strftime('%d')  # Get day as '01' to '31'

        # All table name prefixes
        prefixes = [
            'cdr_dom', 'cdr_intinc', 'cdr_intout',
            'sum_dom', 'sum_intinc', 'sum_intout'
        ]

        with connection.cursor() as cursor:
            for prefix in prefixes:
                table_name = f"{prefix}{day_suffix}"
                try:
                    cursor.execute(f"TRUNCATE TABLE {table_name}")
                    msg = f"SUCCESS: Truncated table {table_name}"
                    self.stdout.write(self.style.SUCCESS(msg))
                    log_lines.append(msg)
                except Exception as e:
                    msg = f"ERROR: Failed to truncate {table_name} - {e}"
                    self.stdout.write(self.style.ERROR(msg))
                    log_lines.append(msg)

        with open(log_path, 'a') as f:
            for line in log_lines:
                f.write(line + '\n')