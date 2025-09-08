#import time #added later
#import logging #added later
from django.core.management.base import BaseCommand
from django.db import transaction, connection
from dialogic.models import Summary
from dialogic.dynamic_tables import dynamic_models

#logging.basicConfig(level=logging.INFO) #added later
#logger = logging.getLogger(__name__) #added later

class Command(BaseCommand):
    help = 'Archive data from summary to dated sum and delete from summary'

    def handle(self, *args, **kwargs):
        #start_time = time.time() #added later
        #logger.info("Archiving process started ...") #added later

        batch_size = 10000

        while True:
            with transaction.atomic():
                records = list(
                    Summary.objects.all()[:batch_size].values(
                        'sumid', 'SeqNum', 'ServiceGroup', 'OriginatingIP',
                        'TerminatingIP', 'OriginatingCallingNumber',
                        'OriginatingCalledNumber', 'DurationSec', 'StartTime',
                        'ITSI', 'ITS18x', 'CountryCode', 'inPartnerid',
                        'outPartnerid', 'CauseCode', 'CSSR', 'ASR',
                        'ACDMin', 'PDD'
                    )
                )

                if not records:
                    break

                records_by_table = {}

                for record in records:
                    start_time = record['StartTime']
                    day = start_time.day
                    service_group = record['ServiceGroup']

                    if service_group == 1:
                        table_name = f'sum_dom{day:02d}'
                    elif service_group == 2:
                        table_name = f'sum_intout{day:02d}'
                    elif service_group == 3:
                        table_name = f'sum_intinc{day:02d}'
                    else:
                        continue

                    table_model = dynamic_models.get(table_name)
                    if table_model:
                        if table_name not in records_by_table:
                            records_by_table[table_name] = []
                        records_by_table[table_name].append(table_model(**record))

                for table_name, objects_to_insert in records_by_table.items():
                    table_model = dynamic_models.get(table_name)
                    if table_model:
                        table_model.objects.bulk_create(objects_to_insert, batch_size=6000)

                record_ids = [record['sumid'] for record in records]
                if record_ids:
                    with connection.cursor() as cursor:
                        for i in range(0, len(record_ids), 6000):  
                            batch_ids = record_ids[i:i + 6000]
                            cursor.execute(
                                f"DELETE FROM summary WHERE sumid IN ({','.join(map(str, batch_ids))})"
                            )


        #logger.info(f"Archiving process completed in {time.time() - start_time:.2f} seconds.") #added later
