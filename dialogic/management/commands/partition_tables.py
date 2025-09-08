import mysql.connector
from django.core.management.base import BaseCommand
from django.conf import settings

class Command(BaseCommand):
    help = "Automatically partitions all cdr and sum tables by hourly StartTime"

    def handle(self, *args, **kwargs):
        db_config = settings.DATABASES['default']
        
        conn = mysql.connector.connect(
            host=db_config['HOST'],
            user=db_config['USER'],
            password=db_config['PASSWORD'],
            database=db_config['NAME']
        )
        cursor = conn.cursor()

        tables = []
        for i in range(1, 32):
            tables.append(f"cdr_dom{i:02d}")
            tables.append(f"cdr_intinc{i:02d}")
            tables.append(f"cdr_intout{i:02d}")
            tables.append(f"sum_dom{i:02d}")
            tables.append(f"sum_intinc{i:02d}")
            tables.append(f"sum_intout{i:02d}")

        for table in tables:

            partition_sql = f"ALTER TABLE {table} PARTITION BY RANGE (HOUR(StartTime)) (\n"
            for hour in range(24):
                partition_sql += f"    PARTITION p{hour:02d} VALUES LESS THAN ({hour+1}),\n"
            partition_sql = partition_sql.rstrip(",\n") + "\n);"

            try:
                cursor.execute(partition_sql)
                conn.commit()
            except mysql.connector.Error as err:
                self.stdout.write(self.style.ERROR(f"Error partitioning {table}: {err}"))

        cursor.close()
        conn.close()
        self.stdout.write(self.style.SUCCESS("Partitioning completed for all tables."))

