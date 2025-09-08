import os
import shutil
import gzip
import csv
from concurrent.futures import ThreadPoolExecutor
from django.utils import timezone
from django.core.management.base import BaseCommand
from django.db import transaction
from dialogic.models import RAW_CDR01
from datetime import datetime,timedelta
from django.utils.timezone import is_aware
from django.db import connection

class Command(BaseCommand):
    help = 'Process Raw CDR 01 files and Create jobs'

    def safe_int(self, value):
        return int(value) if value and value.isdigit() else None

    def safe_float(self, value):
        try:
            return float(value.strip()) if value.strip() else None
        except ValueError:
            return None

    def handle(self, *args, **kwargs):
        collection_dir = r'C:\ICX_Dialogic\Collection01'
        processed_dir = r'C:\ICX_Dialogic\Processed'

        files = [f for f in os.listdir(collection_dir) if f.endswith('.csv.gz')]

        with ThreadPoolExecutor(max_workers=16) as executor:
            executor.map(lambda f: self.process_file(f, collection_dir, processed_dir), files)

    def process_file(self, filename, collection_dir, processed_dir):
        collection_file_path = os.path.join(collection_dir, filename)
        processed_file_path = os.path.join(processed_dir, filename)

        creation_time = timezone.now()
        records = []

        ip_fields = [
            'IngressSigRemoteAddress', 'IngressSigLocalAddress',
            'OutSigLocalAddr', 'OutSigDstAddr',
            'InAudioSrcAddr', 'InAudioLocalAddr',
            'OutAudioLocalAddr', 'OutAudioDstAddr'
        ]

        datetime_fields = [
            'IngressTimeStampINVITE', 'IngressTimeStamp18x', 'IngressAnswerSent',
            'IngressReleaseTimeStamp', 'EgressTimeStamp18xRcvd', 'EgressTimeStampResp'
        ]

        with gzip.open(collection_file_path, mode='rt') as file:
            csv_reader = csv.DictReader(file)

            for row in csv_reader:
                egress_timestamp = row.get('EgressTimeStampResp', '').strip()
                null_values = ["", "NULL", "None", "N/A", "null", "none", "n/a"]
                
                if not egress_timestamp or egress_timestamp in null_values or egress_timestamp == "487":
                    continue
                
                for field in ip_fields:
                    if row.get(field):
                        row[field] = row[field].split()[-1]

                parsed_dates = {field: self.parse_datetime(row.get(field)) for field in datetime_fields}

                records.append(RAW_CDR01(
                    SwitchId=10,
                    FileName=filename,
                    SDRSeqId=self.safe_int(row.get('SDRSeqId')),
                    AccountingSessionDuration=self.safe_float(row.get('AccountingSessionDuration')) or 0,
                    InRFactor=self.safe_int(row.get('InRFactor')) or 0,
                    EgRFactor=self.safe_int(row.get('EgRFactor')) or 0,
                    IngressSigRemoteAddress=row.get('IngressSigRemoteAddress'),
                    IngressSigLocalAddress=row.get('IngressSigLocalAddress'),
                    EgressQ850CauseCodeValue=self.safe_int(row.get('EgressQ850CauseCodeValue')) or 0,
                    OutSigLocalAddr=row.get('OutSigLocalAddr'),
                    OutSigDstAddr=row.get('OutSigDstAddr'),
                    IngressPeer=row.get('IngressPeer'),
                    IngressInterface=row.get('IngressInterface'),
                    IngressTimeStampINVITE=parsed_dates['IngressTimeStampINVITE'],
                    IngressTimeStamp18x=parsed_dates['IngressTimeStamp18x'],
                    IngressAnswerSent=parsed_dates['IngressAnswerSent'],
                    IngressReleaseTimeStamp=parsed_dates['IngressReleaseTimeStamp'],
                    IngressReleaseCodeValue=self.safe_int(row.get('IngressReleaseCodeValue')) or 0,
                    EgressPeer=row.get('EgressPeer'),
                    EgressInterface=row.get('EgressInterface'),
                    EgressTimeStamp18xRcvd=parsed_dates['EgressTimeStamp18xRcvd'],
                    EgressTimeStampResp=parsed_dates['EgressTimeStampResp'],
                    CallingPartyUser=row.get('CallingPartyUser'),
                    CalledPartyUser=row.get('CalledPartyUser'),
                    OrigCallingPartyUser=row.get('OrigCallingPartyUser'),
                    OrigCalledPartyUser=row.get('OrigCalledPartyUser')
                ))

        with transaction.atomic():
            RAW_CDR01.objects.bulk_create(records, batch_size=6000)
            with connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO job01 (JobName, SwitchId, CreationTime, CompletionTime)
                    VALUES (%s, %s, %s, %s)
                """, [filename, 10, creation_time, timezone.now()])

        shutil.move(collection_file_path, processed_file_path)

    def parse_datetime(self, dt_str):
        if not dt_str or dt_str in ["", "NULL"]:
            return None

        if isinstance(dt_str, datetime):
            return timezone.make_aware(dt_str) if not is_aware(dt_str) else dt_str

        try:
            dt_obj = datetime.strptime(dt_str, "%Y-%m-%d+%H:%M:%S.%f")
            dt_obj += timedelta(hours=6) 
            return timezone.make_aware(dt_obj)
        except ValueError:
            return None
