from django.core.management.base import BaseCommand
from dialogic.models import CDR01, Summary01
from django.db import transaction

BATCH_SIZE = 10000

class Command(BaseCommand):
    help = 'Load Summary data from CDR table'

    def handle(self, *args, **kwargs):
        self.load_sum()

    @transaction.atomic
    def load_sum(self):
        sum_data = CDR01.objects.values(
            'SequenceNumber', 'ServiceGroup', 'OriginatingIP', 'TerminatingIP',
            'OriginatingCallingNumber', 'OriginatingCalledNumber', 'DurationSec',
            'StartTime', 'IngressTimeStampInvite', 'IngressTimeStamp18x',
            'B_CountryCode', 'InPartnerId', 'OutPartnerId', 'EgressQ850CauseCodeValue'
        ).iterator(chunk_size=6000)

        sum_records_to_create = []

        for data in sum_data:
            cssr = 1.0 if data['EgressQ850CauseCodeValue'] < 500 else 0.0
            asr = 1.0 if data['DurationSec'] != 0 else 0.0
            acd_min = data['DurationSec'] / 60
            pdd = (
                (data['IngressTimeStamp18x'] - data['IngressTimeStampInvite']).total_seconds()
                if data['IngressTimeStamp18x'] and data['IngressTimeStampInvite']
                else 0
            )

            sum_records_to_create.append(Summary01(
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
                Summary01.objects.bulk_create(sum_records_to_create)
                sum_records_to_create = []

        if sum_records_to_create:
            Summary01.objects.bulk_create(sum_records_to_create)