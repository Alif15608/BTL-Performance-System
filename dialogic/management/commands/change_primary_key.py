from django.core.management.base import BaseCommand
import MySQLdb
from django.conf import settings

class Command(BaseCommand):
    help = "Modify primary keys for cdr and sum tables"

    def handle(self, *args, **kwargs):
        db = MySQLdb.connect(
            host=settings.DATABASES['default']['HOST'],
            user=settings.DATABASES['default']['USER'],
            passwd=settings.DATABASES['default']['PASSWORD'],
            db=settings.DATABASES['default']['NAME']
        )

        cursor = db.cursor()

        for i in range(1, 32):
            for table in [f'cdr_dom{i:02d}', f'cdr_intinc{i:02d}', f'cdr_intout{i:02d}', f'sum_dom{i:02d}', f'sum_intinc{i:02d}', f'sum_intout{i:02d}']:
                alter_query = f"ALTER TABLE {table} DROP PRIMARY KEY, ADD PRIMARY KEY (cid, StartTime);" if "cdr" in table else f"ALTER TABLE {table} DROP PRIMARY KEY, ADD PRIMARY KEY (id, StartTime);"
                try:
                    cursor.execute(alter_query)
                    self.stdout.write(self.style.SUCCESS(f"Primary key modified for {table}"))
                except MySQLdb.Error as e:
                    self.stdout.write(self.style.ERROR(f"Error modifying {table}: {e}"))

        db.commit()
        cursor.close()
        db.close()
        self.stdout.write(self.style.SUCCESS("Primary keys updated successfully!"))
