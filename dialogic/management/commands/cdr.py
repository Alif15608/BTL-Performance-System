#import time #added later
#import logging #added later
from django.core.management.base import BaseCommand
from dialogic.models import RAW_CDR, CDR, Route, Prefix
from django.db import transaction
from concurrent.futures import ThreadPoolExecutor, as_completed

#logging.basicConfig(level=logging.INFO) #added later
#logger = logging.getLogger(__name__) #added later

BATCH_SIZE = 10000

class Command(BaseCommand):
    help = 'Load CDR data from RAW_CDR table to CDR table'

    def handle(self, *args, **kwargs):
        #start_time = time.time() #added later
        #logger.info("CDR loading started.") #added later
        self.load_cdr_data()
        #logger.info(f"CDR loading completed in {time.time() - start_time:.2f} seconds.") #added later

    def load_cdr_data(self):
        #existing_sequences = set(CDR.objects.values_list('SequenceNumber', flat=True))

        prefix_dict = {
            str(prefix.Prefix): prefix.CountryCode
            for prefix in Prefix.objects.all()
        }

        route_dict = {
            route.Description: route.idPartner
            for route in Route.objects.all()
        }

        #job_name = 'load_cdr_data'
        #last_processed_id_obj, created = LastProcessedID.objects.get_or_create(job_name=job_name)
        #last_processed_id = last_processed_id_obj.last_processed_id

        #raw_cdr_records = RAW_CDR.objects.filter(SDRSeqId__gt=last_processed_id).iterator(chunk_size=500000)
        raw_cdr_records = RAW_CDR.objects.iterator(chunk_size=6000)

        def process_record(raw):
            #if raw.SDRSeqId in existing_sequences:
                #return None

            # Skip record if StartTime (EgressTimeStampResp) is null
            if raw.EgressTimeStampResp is None:
                return None
            
            called_party_number = raw.CalledPartyUser.lstrip('0+')

            if raw.EgressInterface in ['IPTSP_DOM','IPTSP_NEXT_ONLINE_DOM' ,'INT_GP_9','INT_ROBI_9','INT_BL_9']:
                called_country_code = '880'
            else:
                called_country_code = called_party_number if not called_party_number.isdigit() else self.get_country_code(called_party_number, prefix_dict)

            service_group = self.determine_service_group(raw.IngressInterface, raw.EgressInterface)
            in_partner_id = route_dict.get(raw.IngressPeer, 0)
            out_partner_id = route_dict.get(raw.EgressPeer, 0)

            return CDR(
                SwitchId=raw.SwitchId,
                SequenceNumber=raw.SDRSeqId,
                FileName=raw.FileName,
                ServiceGroup=service_group,
                IncomingRoute=f"{raw.IngressSigRemoteAddress}-{raw.IngressSigLocalAddress}",
                OriginatingIP=raw.IngressSigRemoteAddress,
                OriginatingCalledNumber=raw.OrigCalledPartyUser,
                TerminatingCalledNumber=raw.CalledPartyUser,
                OriginatingCallingNumber=raw.OrigCallingPartyUser,
                TerminatingCallingNumber=raw.CallingPartyUser,
                DurationSec=raw.AccountingSessionDuration,
                EndTime=raw.IngressReleaseTimeStamp,
                ConnectTime=raw.IngressTimeStamp18x,
                AnswerTime=raw.IngressAnswerSent,
                B_CountryCode=called_country_code,
                OutgoingRoute=f"{raw.OutSigDstAddr}-{raw.OutSigLocalAddr}",
                TerminatingIP=raw.OutSigDstAddr,
                StartTime=raw.EgressTimeStampResp,
                InPartnerId=in_partner_id,
                OutPartnerId=out_partner_id,
                MediaIP1=raw.IngressSigLocalAddress,
                MediaIP2=raw.OutSigLocalAddr,
                InRFactor=raw.InRFactor,
                EgRFactor=raw.EgRFactor,
                EgressQ850CauseCodeValue=raw.EgressQ850CauseCodeValue,
                IngressTimeStampInvite=raw.IngressTimeStampINVITE,
                IngressTimeStamp18x=raw.IngressTimeStamp18x,
                EgressTimeStamp18xRcvd=raw.EgressTimeStamp18xRcvd,
                IngressReleaseCodeValue=raw.IngressReleaseCodeValue
            )

        def process_batch(batch):
            with transaction.atomic():
                CDR.objects.bulk_create([record for record in batch if record])

        with ThreadPoolExecutor(max_workers=10) as executor:  # Increased number of workers
            futures = []
            batch = []
            #max_processed_id = last_processed_id

            for raw in raw_cdr_records:
                futures.append(executor.submit(process_record, raw))
                #max_processed_id = max(max_processed_id, raw.SDRSeqId)

                if len(futures) >= BATCH_SIZE:
                    for future in as_completed(futures):
                        record = future.result()
                        if record:
                            batch.append(record)
                    if batch:
                        process_batch(batch)
                        batch = []
                    futures = []

            if futures:
                for future in as_completed(futures):
                    record = future.result()
                    if record:
                        batch.append(record)
                if batch:
                    process_batch(batch)

        #last_processed_id_obj.last_processed_id = max_processed_id
        #last_processed_id_obj.save()

    def determine_service_group(self, ingress, egress):
        if ingress in ['IOS_INC', 'IOS_IPTSP']:
            return 3 
        elif egress in ['IOS_OUT', 'IOS_IPTSP', 'IOS_BL_ROAM', 'IOS_ROBI_ROAM', 'IOS_GP_ROAM', 'IOS_TT_ROAM']:
            return 2  
        else:
            return 1  

    def get_country_code(self, party_number, prefix_dict):
        for i in range(len(party_number), 0, -1):
            if party_number[:i] in prefix_dict:
                return prefix_dict[party_number[:i]]
        return '880'