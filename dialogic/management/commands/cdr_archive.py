#import time #added later
#import logging #added later
from django.core.management.base import BaseCommand
from django.db import transaction, connection
from dialogic.models import CDR
from dialogic.dynamic_tables import dynamic_models

#logging.basicConfig(level=logging.INFO) #added later
#logger = logging.getLogger(__name__) #added later

class Command(BaseCommand):
    help = 'Archive data from cdr to dated cdr and delete from cdr'

    def handle(self, *args, **kwargs):
        #start_time = time.time()
        #logger.info("Archiving process started ...") #added later

        batch_size = 10000

        while True:
            with transaction.atomic():
                records = list(
                    CDR.objects.all()[:batch_size].values(
                        'SwitchId', 'IdCall', 'SequenceNumber', 'FileName',
                        'ServiceGroup', 'IncomingRoute', 'OriginatingIP',
                        'OriginatingCalledNumber', 'TerminatingCalledNumber',
                        'OriginatingCallingNumber', 'TerminatingCallingNumber',
                        'DurationSec', 'EndTime', 'ConnectTime', 'AnswerTime',
                        'B_CountryCode', 'OutgoingRoute', 'TerminatingIP',
                        'StartTime', 'InPartnerId', 'OutPartnerId', 'MediaIP1',
                        'MediaIP2', 'InRFactor', 'EgRFactor',
                        'EgressQ850CauseCodeValue', 'IngressTimeStampInvite',
                        'IngressTimeStamp18x', 'EgressTimeStamp18xRcvd',
                        'IngressReleaseCodeValue'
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
                        table_name = f'cdr_dom{day:02d}'
                    elif service_group == 2:
                        table_name = f'cdr_intout{day:02d}'
                    elif service_group == 3:
                        table_name = f'cdr_intinc{day:02d}'
                    else:
                        continue

                    table_model = dynamic_models.get(table_name)
                    if not table_model:
                        print(f"Table model not found for {table_name}")
                        continue
                    
                    if table_model:
                        if table_name not in records_by_table:
                            records_by_table[table_name] = []
                        records_by_table[table_name].append(table_model(**record))

                for table_name, objects_to_insert in records_by_table.items():
                    table_model = dynamic_models.get(table_name)
                    if table_model:
                        table_model.objects.bulk_create(objects_to_insert, batch_size=6000)

                record_ids = [record['IdCall'] for record in records]
                if record_ids:
                    with connection.cursor() as cursor:
                        for i in range(0, len(record_ids), 6000):  
                            batch_ids = record_ids[i:i + 6000]
                            cursor.execute(
                                f"DELETE FROM cdr WHERE IdCall IN ({','.join(map(str, batch_ids))})"
                            )

        #logger.info(f"Archiving process completed in {time.time() - start_time:.2f} seconds.") #added later
