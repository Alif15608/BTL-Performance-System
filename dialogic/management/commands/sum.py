#import time #added later
#import logging #added later
from django.core.management.base import BaseCommand
from dialogic.models import CDR, Summary
from django.db import transaction

#logging.basicConfig(level=logging.INFO) #added later
#logger = logging.getLogger(__name__) #added later

BATCH_SIZE = 10000

class Command(BaseCommand):
    help = 'Load Summary data from CDR table'

    def handle(self, *args, **kwargs):
        #start_time = time.time() #added later
        #logger.info("CDR loading started.") #added later
        self.load_sum()
        #logger.info(f"CDR loading completed in {time.time() - start_time:.2f} seconds.") #added later

    @transaction.atomic
    def load_sum(self):
        #existing_sequences = set(Summary.objects.values_list('SeqNum', flat=True))

        #job_name = 'load_sum_data'
        #last_processed_id_obj, created = LastSumID.objects.get_or_create(job_name=job_name)
        #last_processed_id = last_processed_id_obj.last_processed_id

        #sum_data = CDR.objects.filter(SequenceNumber__gt=last_processed_id).values(
        sum_data = CDR.objects.values(
            'SequenceNumber', 'ServiceGroup', 'OriginatingIP', 'TerminatingIP',
            'OriginatingCallingNumber', 'OriginatingCalledNumber', 'DurationSec',
            'StartTime', 'IngressTimeStampInvite', 'IngressTimeStamp18x',
            'B_CountryCode', 'InPartnerId', 'OutPartnerId', 'EgressQ850CauseCodeValue'
        ).iterator(chunk_size=6000)

        sum_records_to_create = []
        #max_processed_id = last_processed_id

        for data in sum_data:
            #if data['SequenceNumber'] in existing_sequences:
                #continue

            #max_processed_id = max(max_processed_id, data['SequenceNumber'])

            cssr = 1.0 if data['EgressQ850CauseCodeValue'] < 500 else 0.0
            asr = 1.0 if data['DurationSec'] != 0 else 0.0
            acd_min = data['DurationSec'] / 60
            pdd = (
                (data['IngressTimeStamp18x'] - data['IngressTimeStampInvite']).total_seconds()
                if data['IngressTimeStamp18x'] and data['IngressTimeStampInvite']
                else 0
            )

            sum_records_to_create.append(Summary(
                SeqNum=data['SequenceNumber'],
                ServiceGroup=data['ServiceGroup'],
                OriginatingIP=data['OriginatingIP'],
                TerminatingIP=data['TerminatingIP'],
                OriginatingCallingNumber=data['OriginatingCallingNumber'],
                OriginatingCalledNumber=data['OriginatingCalledNumber'],
                DurationSec=data['DurationSec'],
                StartTime=data['StartTime'],
                ITSI=data['IngressTimeStampInvite'],
                ITS18x=data['IngressTimeStamp18x'],
                CountryCode=data['B_CountryCode'],
                inPartnerid=data['InPartnerId'],
                outPartnerid=data['OutPartnerId'],
                CauseCode=data['EgressQ850CauseCodeValue'],
                CSSR=cssr,
                ASR=asr,
                ACDMin=acd_min,
                PDD=pdd,
            ))

            if len(sum_records_to_create) >= BATCH_SIZE:
                Summary.objects.bulk_create(sum_records_to_create)
                sum_records_to_create = []

        if sum_records_to_create:
            Summary.objects.bulk_create(sum_records_to_create)

        #last_processed_id_obj.last_processed_id = max_processed_id
        #last_processed_id_obj.save()