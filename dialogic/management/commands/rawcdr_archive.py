#import time 
#import logging
from django.core.management.base import BaseCommand
from django.db import transaction, connection
#from dialogic.models import RAW_CDR

#logging.basicConfig(level=logging.INFO)
#logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Delete from raw_cdr'

    def handle(self, *args, **kwargs):
        #start_time = time.time()
        #logger.info("Deletion process started ...")

        batch_size = 20000  # Increased batch size for better performance

        while True:
            with transaction.atomic():
                with connection.cursor() as cursor:
                    # Fetch batch of IDs to delete
                    cursor.execute(
                        f"SELECT rawid FROM raw_cdr LIMIT {batch_size}"
                    )
                    record_ids = [row[0] for row in cursor.fetchall()]

                    if not record_ids:
                        break  # Exit loop when no more records to delete

                    # Delete records using fetched IDs
                    format_ids = ','.join(map(str, record_ids))
                    cursor.execute(
                        f"DELETE FROM raw_cdr WHERE rawid IN ({format_ids})"
                    )

        #logger.info(f"Deletion completed in {time.time() - start_time:.2f} seconds.")

#import time  # added later
#import logging  # added later
#from django.core.management.base import BaseCommand
#from django.db import transaction, connection
#from dialogic.models import RAW_CDR, RAW_CDR_Archive

#logging.basicConfig(level=logging.INFO)  # added later
#logger = logging.getLogger(__name__)  # added later

#class Command(BaseCommand):
    #help = 'Archive data from raw_cdr to raw_cdr_archive and delete from raw_cdr'

    #def handle(self, *args, **kwargs):
        #start_time = time.time()  # added later
        #logger.info("Archiving process started ...")  # added later

        #batch_size = 100000  # Large batch size for better performance

        #while True:
            #with transaction.atomic():
                # Fetch only necessary fields to reduce memory usage
                #records = list(
                    #RAW_CDR.objects.all()[:batch_size].values(
                        #'rawid', 'SwitchId', 'FileName', 'SDRSeqId',
                        #'AccountingSessionDuration', 'InRFactor', 'EgRFactor',
                        #'IngressSigRemoteAddress', 'IngressSigLocalAddress',
                        #'EgressQ850CauseCodeValue', 'OutSigLocalAddr',
                        #'OutSigDstAddr', 'IngressPeer', 'IngressInterface',
                        #'IngressTimeStampINVITE', 'IngressTimeStamp18x',
                        #'IngressAnswerSent', 'IngressReleaseTimeStamp',
                        #'IngressReleaseCodeValue', 'EgressPeer',
                        #'EgressInterface', 'EgressTimeStamp18xRcvd',
                        #'EgressTimeStampResp', 'CallingPartyUser',
                        #'CalledPartyUser', 'OrigCallingPartyUser',
                        #'OrigCalledPartyUser'
                    #)
                #)

                #if not records:
                    #break

                # Prepare data for archiving
                #archive_records = [
                    #RAW_CDR_Archive(**record) for record in records
                #]
                #RAW_CDR_Archive.objects.bulk_create(archive_records, batch_size=20000)

                # Fast bulk delete using raw SQL
                #record_ids = [record['rawid'] for record in records]
                #if record_ids:
                    #with connection.cursor() as cursor:
                        #cursor.execute(
                            #f"DELETE FROM raw_cdr WHERE rawid IN ({','.join(map(str, record_ids))})"
                        #)

        #logger.info(f"Archiving process completed in {time.time() - start_time:.2f} seconds.")  # added later

