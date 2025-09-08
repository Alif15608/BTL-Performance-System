from django.core.management.base import BaseCommand
from django.db import connection

class Command(BaseCommand):
    help = 'Create indexes on cdr and sum tables for faster query performance'

    def handle(self, *args, **kwargs):
        # Indexes for cdr tables
        cdr_tables = ['cdr_dom', 'cdr_intinc', 'cdr_intout']
        cdr_index_columns = [
            'StartTime',
            'InPartnerId',
            'OutPartnerId',
            'IncomingRoute',
            'OutgoingRoute',
            'OriginatingIP',
            'TerminatingIP',
            'B_CountryCode'
        ]

        # Indexes for sum tables
        sum_tables = ['sum_dom', 'sum_intinc', 'sum_intout']
        sum_index_columns = [
            'StartTime',
            'inPartnerid',
            'outPartnerid',
            'OriginatingIP',
            'TerminatingIP',
            'CountryCode'
        ]

        # Create indexes for cdr tables
        for table_prefix in cdr_tables:
            for day in range(1, 32):  # Assuming 31 days
                table_name = f'{table_prefix}{day:02d}'
                for column in cdr_index_columns:
                    index_name = f'idx_{table_name}_{column}'
                    self.create_index(table_name, column, index_name)

        # Create indexes for sum tables
        for table_prefix in sum_tables:
            for day in range(1, 32):  # Assuming 31 days
                table_name = f'{table_prefix}{day:02d}'
                for column in sum_index_columns:
                    index_name = f'idx_{table_name}_{column}'
                    self.create_index(table_name, column, index_name)

        self.stdout.write(self.style.SUCCESS('Indexes created successfully'))

    def create_index(self, table_name, column, index_name):
        """
        Helper function to create an index on a specific table and column.
        """
        with connection.cursor() as cursor:
            try:
                cursor.execute(f"CREATE INDEX {index_name} ON {table_name} ({column});")
                self.stdout.write(self.style.SUCCESS(f"Created index {index_name} on {table_name}"))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error creating index {index_name} on {table_name}: {e}"))