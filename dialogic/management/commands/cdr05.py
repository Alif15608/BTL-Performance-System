from django.core.management.base import BaseCommand
from dialogic.models import RAW_CDR05, CDR05, Route, Prefix
from django.db import transaction
from concurrent.futures import ThreadPoolExecutor, as_completed

BATCH_SIZE = 10000

class Command(BaseCommand):
    help = 'Load CDR data from RAW_CDR 01 table to CDR 01 table'

    def handle(self, *args, **kwargs):
        self.load_cdr_data()

    def load_cdr_data(self):
        prefix_dict = {
            str(prefix.Prefix): prefix.CountryCode
            for prefix in Prefix.objects.all()
        }

        route_dict = {
            route.Description: route.idPartner
            for route in Route.objects.all()
        }

        raw_cdr_records = RAW_CDR05.objects.iterator(chunk_size=6000)

        def process_record(raw):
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

            return CDR05(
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
                CDR05.objects.bulk_create([record for record in batch if record])

        with ThreadPoolExecutor(max_workers=10) as executor: 
            futures = []
            batch = []

            for raw in raw_cdr_records:
                futures.append(executor.submit(process_record, raw))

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