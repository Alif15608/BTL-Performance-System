from django.db import models
from django.utils import timezone
from dialogic.dynamic_tables import dynamic_models

class RAW_CDR(models.Model):
    rawid = models.BigAutoField(primary_key=True)
    SwitchId = models.IntegerField()
    FileName = models.CharField(max_length=255)
    SDRSeqId = models.BigIntegerField()
    AccountingSessionDuration = models.FloatField(blank=True, null=True)
    InRFactor = models.IntegerField(null=True, blank=True)
    EgRFactor = models.IntegerField(null=True, blank=True)
    IngressSigRemoteAddress = models.CharField(max_length=255, blank=True, null=True)
    IngressSigLocalAddress = models.CharField(max_length=255, blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    OutSigLocalAddr = models.CharField(max_length=255, blank=True, null=True)
    OutSigDstAddr = models.CharField(max_length=255, blank=True, null=True)
    IngressPeer = models.CharField(max_length=255, blank=True, null=True)
    IngressInterface = models.CharField(max_length=255, blank=True, null=True)
    IngressTimeStampINVITE = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    IngressAnswerSent = models.DateTimeField(blank=True, null=True)
    IngressReleaseTimeStamp = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField(blank=True, null=True)
    EgressPeer = models.CharField(max_length=255, blank=True, null=True)
    EgressInterface = models.CharField(max_length=255, blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    EgressTimeStampResp = models.DateTimeField(blank=True, null=True)
    CallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    CalledPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCalledPartyUser = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'raw_cdr'

class Service_Type(models.Model):
    id = models.IntegerField(primary_key=True)
    Type = models.CharField(max_length=255)

    class Meta:
        db_table = 'service_type'

class Switch(models.Model):
    idSwitch = models.IntegerField(primary_key=True)
    SwitchName = models.CharField(max_length=255)

    class Meta:
        db_table = 'switch'

class Country(models.Model):
    Code = models.IntegerField(primary_key=True)
    Name = models.CharField(max_length=255)

    class Meta:
        db_table = 'country'

class Route(models.Model):
    idroute = models.IntegerField(primary_key=True)
    RouteName = models.CharField(max_length=255)
    SwitchId = models.IntegerField()
    idPartner = models.IntegerField()
    NationalOrInternational = models.IntegerField()
    Description = models.CharField(max_length=255)

    class Meta:
        db_table = 'route'

class Cause_Code(models.Model):
    CodeId = models.IntegerField(primary_key=True)
    Description = models.CharField(max_length=255)

    class Meta:
        db_table = 'cause_code'

class Partner(models.Model):
    idPartner = models.IntegerField(primary_key=True)
    PartnerName = models.CharField(max_length=255)
    AlternativeName = models.CharField(max_length=255)
    OtherName = models.CharField(max_length=255)
    PartnerType = models.IntegerField()
    
    class Meta:
        db_table = 'partner'

class Partner_Type(models.Model):
    id = models.IntegerField(primary_key=True)
    Type = models.CharField(max_length=255)

    class Meta:
        db_table = 'partner_type'

class Job(models.Model):
    Jobid = models.AutoField(primary_key=True)
    JobName = models.CharField(max_length=255)
    SwitchId = models.IntegerField()
    CreationTime = models.DateTimeField(default=timezone.now)
    CompletionTime = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'job'

class CDR(models.Model):
    SwitchId = models.IntegerField()
    IdCall = models.BigAutoField(primary_key=True)
    SequenceNumber = models.BigIntegerField()
    FileName = models.CharField(max_length=255)
    ServiceGroup = models.IntegerField()
    IncomingRoute = models.CharField(max_length=255)
    OriginatingIP = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    TerminatingCalledNumber = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    TerminatingCallingNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    EndTime = models.DateTimeField(blank=True, null=True)
    ConnectTime = models.DateTimeField(blank=True, null=True)
    AnswerTime = models.DateTimeField(blank=True, null=True)
    B_CountryCode = models.CharField(max_length=55)
    OutgoingRoute = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    StartTime = models.DateTimeField(blank=True, null=True)
    InPartnerId = models.IntegerField(blank=True, null=True)
    OutPartnerId = models.IntegerField(blank=True, null=True)
    MediaIP1 = models.CharField(max_length=255)
    MediaIP2 = models.CharField(max_length=255)
    InRFactor = models.IntegerField(blank=True, null=True)
    EgRFactor = models.IntegerField(blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    IngressTimeStampInvite = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField()

    class Meta:
        db_table = 'cdr'

class Prefix(models.Model):
    Prefix = models.IntegerField(primary_key=True)
    Description = models.CharField(max_length=255)
    CountryCode = models.IntegerField()
    
    class Meta:
        db_table = 'prefix'

class Summary(models.Model):
    sumid = models.BigAutoField(primary_key=True)
    SeqNum = models.BigIntegerField()
    ServiceGroup = models.IntegerField()
    OriginatingIP = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    StartTime = models.DateTimeField(blank=True, null=True)
    ITSI = models.DateTimeField(blank=True, null=True) 
    ITS18x = models.DateTimeField(blank=True, null=True) 
    CountryCode = models.CharField(max_length=55) 
    inPartnerid = models.IntegerField(blank=True, null=True)
    outPartnerid = models.IntegerField(blank=True, null=True)
    CauseCode = models.IntegerField() 
    CSSR = models.FloatField() 
    ASR = models.FloatField() 
    ACDMin = models.FloatField() 
    PDD = models.FloatField(blank=True, null=True) 

    class Meta:
        db_table = 'summary' 

class RAW_CDR_Archive(models.Model):
    id = models.BigAutoField(primary_key=True)
    rawid=models.BigIntegerField()
    SwitchId = models.IntegerField()
    FileName = models.CharField(max_length=255)
    SDRSeqId = models.BigIntegerField()
    AccountingSessionDuration = models.FloatField(blank=True, null=True)
    InRFactor = models.IntegerField(null=True, blank=True)
    EgRFactor = models.IntegerField(null=True, blank=True)
    IngressSigRemoteAddress = models.CharField(max_length=255, blank=True, null=True)
    IngressSigLocalAddress = models.CharField(max_length=255, blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    OutSigLocalAddr = models.CharField(max_length=255, blank=True, null=True)
    OutSigDstAddr = models.CharField(max_length=255, blank=True, null=True)
    IngressPeer = models.CharField(max_length=255, blank=True, null=True)
    IngressInterface = models.CharField(max_length=255, blank=True, null=True)
    IngressTimeStampINVITE = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    IngressAnswerSent = models.DateTimeField(blank=True, null=True)
    IngressReleaseTimeStamp = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField(blank=True, null=True)
    EgressPeer = models.CharField(max_length=255, blank=True, null=True)
    EgressInterface = models.CharField(max_length=255, blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    EgressTimeStampResp = models.DateTimeField(blank=True, null=True)
    CallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    CalledPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCalledPartyUser = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'raw_cdr_archive'

for model_name, model_class in dynamic_models.items():
    globals()[model_name] = model_class

class RAW_CDR01(models.Model):
    rawid = models.BigAutoField(primary_key=True)
    SwitchId = models.IntegerField()
    FileName = models.CharField(max_length=255)
    SDRSeqId = models.BigIntegerField()
    AccountingSessionDuration = models.FloatField(blank=True, null=True)
    InRFactor = models.IntegerField(null=True, blank=True)
    EgRFactor = models.IntegerField(null=True, blank=True)
    IngressSigRemoteAddress = models.CharField(max_length=255, blank=True, null=True)
    IngressSigLocalAddress = models.CharField(max_length=255, blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    OutSigLocalAddr = models.CharField(max_length=255, blank=True, null=True)
    OutSigDstAddr = models.CharField(max_length=255, blank=True, null=True)
    IngressPeer = models.CharField(max_length=255, blank=True, null=True)
    IngressInterface = models.CharField(max_length=255, blank=True, null=True)
    IngressTimeStampINVITE = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    IngressAnswerSent = models.DateTimeField(blank=True, null=True)
    IngressReleaseTimeStamp = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField(blank=True, null=True)
    EgressPeer = models.CharField(max_length=255, blank=True, null=True)
    EgressInterface = models.CharField(max_length=255, blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    EgressTimeStampResp = models.DateTimeField(blank=True, null=True)
    CallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    CalledPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCalledPartyUser = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'raw_cdr01'

class RAW_CDR02(models.Model):
    rawid = models.BigAutoField(primary_key=True)
    SwitchId = models.IntegerField()
    FileName = models.CharField(max_length=255)
    SDRSeqId = models.BigIntegerField()
    AccountingSessionDuration = models.FloatField(blank=True, null=True)
    InRFactor = models.IntegerField(null=True, blank=True)
    EgRFactor = models.IntegerField(null=True, blank=True)
    IngressSigRemoteAddress = models.CharField(max_length=255, blank=True, null=True)
    IngressSigLocalAddress = models.CharField(max_length=255, blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    OutSigLocalAddr = models.CharField(max_length=255, blank=True, null=True)
    OutSigDstAddr = models.CharField(max_length=255, blank=True, null=True)
    IngressPeer = models.CharField(max_length=255, blank=True, null=True)
    IngressInterface = models.CharField(max_length=255, blank=True, null=True)
    IngressTimeStampINVITE = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    IngressAnswerSent = models.DateTimeField(blank=True, null=True)
    IngressReleaseTimeStamp = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField(blank=True, null=True)
    EgressPeer = models.CharField(max_length=255, blank=True, null=True)
    EgressInterface = models.CharField(max_length=255, blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    EgressTimeStampResp = models.DateTimeField(blank=True, null=True)
    CallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    CalledPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCalledPartyUser = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'raw_cdr02'

class RAW_CDR03(models.Model):
    rawid = models.BigAutoField(primary_key=True)
    SwitchId = models.IntegerField()
    FileName = models.CharField(max_length=255)
    SDRSeqId = models.BigIntegerField()
    AccountingSessionDuration = models.FloatField(blank=True, null=True)
    InRFactor = models.IntegerField(null=True, blank=True)
    EgRFactor = models.IntegerField(null=True, blank=True)
    IngressSigRemoteAddress = models.CharField(max_length=255, blank=True, null=True)
    IngressSigLocalAddress = models.CharField(max_length=255, blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    OutSigLocalAddr = models.CharField(max_length=255, blank=True, null=True)
    OutSigDstAddr = models.CharField(max_length=255, blank=True, null=True)
    IngressPeer = models.CharField(max_length=255, blank=True, null=True)
    IngressInterface = models.CharField(max_length=255, blank=True, null=True)
    IngressTimeStampINVITE = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    IngressAnswerSent = models.DateTimeField(blank=True, null=True)
    IngressReleaseTimeStamp = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField(blank=True, null=True)
    EgressPeer = models.CharField(max_length=255, blank=True, null=True)
    EgressInterface = models.CharField(max_length=255, blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    EgressTimeStampResp = models.DateTimeField(blank=True, null=True)
    CallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    CalledPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCalledPartyUser = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'raw_cdr03'

class RAW_CDR04(models.Model):
    rawid = models.BigAutoField(primary_key=True)
    SwitchId = models.IntegerField()
    FileName = models.CharField(max_length=255)
    SDRSeqId = models.BigIntegerField()
    AccountingSessionDuration = models.FloatField(blank=True, null=True)
    InRFactor = models.IntegerField(null=True, blank=True)
    EgRFactor = models.IntegerField(null=True, blank=True)
    IngressSigRemoteAddress = models.CharField(max_length=255, blank=True, null=True)
    IngressSigLocalAddress = models.CharField(max_length=255, blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    OutSigLocalAddr = models.CharField(max_length=255, blank=True, null=True)
    OutSigDstAddr = models.CharField(max_length=255, blank=True, null=True)
    IngressPeer = models.CharField(max_length=255, blank=True, null=True)
    IngressInterface = models.CharField(max_length=255, blank=True, null=True)
    IngressTimeStampINVITE = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    IngressAnswerSent = models.DateTimeField(blank=True, null=True)
    IngressReleaseTimeStamp = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField(blank=True, null=True)
    EgressPeer = models.CharField(max_length=255, blank=True, null=True)
    EgressInterface = models.CharField(max_length=255, blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    EgressTimeStampResp = models.DateTimeField(blank=True, null=True)
    CallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    CalledPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCalledPartyUser = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'raw_cdr04'

class RAW_CDR05(models.Model):
    rawid = models.BigAutoField(primary_key=True)
    SwitchId = models.IntegerField()
    FileName = models.CharField(max_length=255)
    SDRSeqId = models.BigIntegerField()
    AccountingSessionDuration = models.FloatField(blank=True, null=True)
    InRFactor = models.IntegerField(null=True, blank=True)
    EgRFactor = models.IntegerField(null=True, blank=True)
    IngressSigRemoteAddress = models.CharField(max_length=255, blank=True, null=True)
    IngressSigLocalAddress = models.CharField(max_length=255, blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    OutSigLocalAddr = models.CharField(max_length=255, blank=True, null=True)
    OutSigDstAddr = models.CharField(max_length=255, blank=True, null=True)
    IngressPeer = models.CharField(max_length=255, blank=True, null=True)
    IngressInterface = models.CharField(max_length=255, blank=True, null=True)
    IngressTimeStampINVITE = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    IngressAnswerSent = models.DateTimeField(blank=True, null=True)
    IngressReleaseTimeStamp = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField(blank=True, null=True)
    EgressPeer = models.CharField(max_length=255, blank=True, null=True)
    EgressInterface = models.CharField(max_length=255, blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    EgressTimeStampResp = models.DateTimeField(blank=True, null=True)
    CallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    CalledPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCalledPartyUser = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'raw_cdr05'

class RAW_CDR06(models.Model):
    rawid = models.BigAutoField(primary_key=True)
    SwitchId = models.IntegerField()
    FileName = models.CharField(max_length=255)
    SDRSeqId = models.BigIntegerField()
    AccountingSessionDuration = models.FloatField(blank=True, null=True)
    InRFactor = models.IntegerField(null=True, blank=True)
    EgRFactor = models.IntegerField(null=True, blank=True)
    IngressSigRemoteAddress = models.CharField(max_length=255, blank=True, null=True)
    IngressSigLocalAddress = models.CharField(max_length=255, blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    OutSigLocalAddr = models.CharField(max_length=255, blank=True, null=True)
    OutSigDstAddr = models.CharField(max_length=255, blank=True, null=True)
    IngressPeer = models.CharField(max_length=255, blank=True, null=True)
    IngressInterface = models.CharField(max_length=255, blank=True, null=True)
    IngressTimeStampINVITE = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    IngressAnswerSent = models.DateTimeField(blank=True, null=True)
    IngressReleaseTimeStamp = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField(blank=True, null=True)
    EgressPeer = models.CharField(max_length=255, blank=True, null=True)
    EgressInterface = models.CharField(max_length=255, blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    EgressTimeStampResp = models.DateTimeField(blank=True, null=True)
    CallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    CalledPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCalledPartyUser = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'raw_cdr06'

class RAW_CDR07(models.Model):
    rawid = models.BigAutoField(primary_key=True)
    SwitchId = models.IntegerField()
    FileName = models.CharField(max_length=255)
    SDRSeqId = models.BigIntegerField()
    AccountingSessionDuration = models.FloatField(blank=True, null=True)
    InRFactor = models.IntegerField(null=True, blank=True)
    EgRFactor = models.IntegerField(null=True, blank=True)
    IngressSigRemoteAddress = models.CharField(max_length=255, blank=True, null=True)
    IngressSigLocalAddress = models.CharField(max_length=255, blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    OutSigLocalAddr = models.CharField(max_length=255, blank=True, null=True)
    OutSigDstAddr = models.CharField(max_length=255, blank=True, null=True)
    IngressPeer = models.CharField(max_length=255, blank=True, null=True)
    IngressInterface = models.CharField(max_length=255, blank=True, null=True)
    IngressTimeStampINVITE = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    IngressAnswerSent = models.DateTimeField(blank=True, null=True)
    IngressReleaseTimeStamp = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField(blank=True, null=True)
    EgressPeer = models.CharField(max_length=255, blank=True, null=True)
    EgressInterface = models.CharField(max_length=255, blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    EgressTimeStampResp = models.DateTimeField(blank=True, null=True)
    CallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    CalledPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCalledPartyUser = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'raw_cdr07'

class RAW_CDR08(models.Model):
    rawid = models.BigAutoField(primary_key=True)
    SwitchId = models.IntegerField()
    FileName = models.CharField(max_length=255)
    SDRSeqId = models.BigIntegerField()
    AccountingSessionDuration = models.FloatField(blank=True, null=True)
    InRFactor = models.IntegerField(null=True, blank=True)
    EgRFactor = models.IntegerField(null=True, blank=True)
    IngressSigRemoteAddress = models.CharField(max_length=255, blank=True, null=True)
    IngressSigLocalAddress = models.CharField(max_length=255, blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    OutSigLocalAddr = models.CharField(max_length=255, blank=True, null=True)
    OutSigDstAddr = models.CharField(max_length=255, blank=True, null=True)
    IngressPeer = models.CharField(max_length=255, blank=True, null=True)
    IngressInterface = models.CharField(max_length=255, blank=True, null=True)
    IngressTimeStampINVITE = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    IngressAnswerSent = models.DateTimeField(blank=True, null=True)
    IngressReleaseTimeStamp = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField(blank=True, null=True)
    EgressPeer = models.CharField(max_length=255, blank=True, null=True)
    EgressInterface = models.CharField(max_length=255, blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    EgressTimeStampResp = models.DateTimeField(blank=True, null=True)
    CallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    CalledPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCalledPartyUser = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'raw_cdr08'

class RAW_CDR09(models.Model):
    rawid = models.BigAutoField(primary_key=True)
    SwitchId = models.IntegerField()
    FileName = models.CharField(max_length=255)
    SDRSeqId = models.BigIntegerField()
    AccountingSessionDuration = models.FloatField(blank=True, null=True)
    InRFactor = models.IntegerField(null=True, blank=True)
    EgRFactor = models.IntegerField(null=True, blank=True)
    IngressSigRemoteAddress = models.CharField(max_length=255, blank=True, null=True)
    IngressSigLocalAddress = models.CharField(max_length=255, blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    OutSigLocalAddr = models.CharField(max_length=255, blank=True, null=True)
    OutSigDstAddr = models.CharField(max_length=255, blank=True, null=True)
    IngressPeer = models.CharField(max_length=255, blank=True, null=True)
    IngressInterface = models.CharField(max_length=255, blank=True, null=True)
    IngressTimeStampINVITE = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    IngressAnswerSent = models.DateTimeField(blank=True, null=True)
    IngressReleaseTimeStamp = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField(blank=True, null=True)
    EgressPeer = models.CharField(max_length=255, blank=True, null=True)
    EgressInterface = models.CharField(max_length=255, blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    EgressTimeStampResp = models.DateTimeField(blank=True, null=True)
    CallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    CalledPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCallingPartyUser = models.CharField(max_length=255, blank=True, null=True)
    OrigCalledPartyUser = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'raw_cdr09'

class CDR01(models.Model):
    SwitchId = models.IntegerField()
    IdCall = models.BigAutoField(primary_key=True)
    SequenceNumber = models.BigIntegerField()
    FileName = models.CharField(max_length=255)
    ServiceGroup = models.IntegerField()
    IncomingRoute = models.CharField(max_length=255)
    OriginatingIP = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    TerminatingCalledNumber = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    TerminatingCallingNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    EndTime = models.DateTimeField(blank=True, null=True)
    ConnectTime = models.DateTimeField(blank=True, null=True)
    AnswerTime = models.DateTimeField(blank=True, null=True)
    B_CountryCode = models.CharField(max_length=55)
    OutgoingRoute = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    StartTime = models.DateTimeField(blank=True, null=True)
    InPartnerId = models.IntegerField(blank=True, null=True)
    OutPartnerId = models.IntegerField(blank=True, null=True)
    MediaIP1 = models.CharField(max_length=255)
    MediaIP2 = models.CharField(max_length=255)
    InRFactor = models.IntegerField(blank=True, null=True)
    EgRFactor = models.IntegerField(blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    IngressTimeStampInvite = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField()

    class Meta:
        db_table = 'cdr01'

class CDR02(models.Model):
    SwitchId = models.IntegerField()
    IdCall = models.BigAutoField(primary_key=True)
    SequenceNumber = models.BigIntegerField()
    FileName = models.CharField(max_length=255)
    ServiceGroup = models.IntegerField()
    IncomingRoute = models.CharField(max_length=255)
    OriginatingIP = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    TerminatingCalledNumber = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    TerminatingCallingNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    EndTime = models.DateTimeField(blank=True, null=True)
    ConnectTime = models.DateTimeField(blank=True, null=True)
    AnswerTime = models.DateTimeField(blank=True, null=True)
    B_CountryCode = models.CharField(max_length=55)
    OutgoingRoute = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    StartTime = models.DateTimeField(blank=True, null=True)
    InPartnerId = models.IntegerField(blank=True, null=True)
    OutPartnerId = models.IntegerField(blank=True, null=True)
    MediaIP1 = models.CharField(max_length=255)
    MediaIP2 = models.CharField(max_length=255)
    InRFactor = models.IntegerField(blank=True, null=True)
    EgRFactor = models.IntegerField(blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    IngressTimeStampInvite = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField()

    class Meta:
        db_table = 'cdr02'

class CDR03(models.Model):
    SwitchId = models.IntegerField()
    IdCall = models.BigAutoField(primary_key=True)
    SequenceNumber = models.BigIntegerField()
    FileName = models.CharField(max_length=255)
    ServiceGroup = models.IntegerField()
    IncomingRoute = models.CharField(max_length=255)
    OriginatingIP = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    TerminatingCalledNumber = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    TerminatingCallingNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    EndTime = models.DateTimeField(blank=True, null=True)
    ConnectTime = models.DateTimeField(blank=True, null=True)
    AnswerTime = models.DateTimeField(blank=True, null=True)
    B_CountryCode = models.CharField(max_length=55)
    OutgoingRoute = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    StartTime = models.DateTimeField(blank=True, null=True)
    InPartnerId = models.IntegerField(blank=True, null=True)
    OutPartnerId = models.IntegerField(blank=True, null=True)
    MediaIP1 = models.CharField(max_length=255)
    MediaIP2 = models.CharField(max_length=255)
    InRFactor = models.IntegerField(blank=True, null=True)
    EgRFactor = models.IntegerField(blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    IngressTimeStampInvite = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField()

    class Meta:
        db_table = 'cdr03'

class CDR04(models.Model):
    SwitchId = models.IntegerField()
    IdCall = models.BigAutoField(primary_key=True)
    SequenceNumber = models.BigIntegerField()
    FileName = models.CharField(max_length=255)
    ServiceGroup = models.IntegerField()
    IncomingRoute = models.CharField(max_length=255)
    OriginatingIP = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    TerminatingCalledNumber = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    TerminatingCallingNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    EndTime = models.DateTimeField(blank=True, null=True)
    ConnectTime = models.DateTimeField(blank=True, null=True)
    AnswerTime = models.DateTimeField(blank=True, null=True)
    B_CountryCode = models.CharField(max_length=55)
    OutgoingRoute = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    StartTime = models.DateTimeField(blank=True, null=True)
    InPartnerId = models.IntegerField(blank=True, null=True)
    OutPartnerId = models.IntegerField(blank=True, null=True)
    MediaIP1 = models.CharField(max_length=255)
    MediaIP2 = models.CharField(max_length=255)
    InRFactor = models.IntegerField(blank=True, null=True)
    EgRFactor = models.IntegerField(blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    IngressTimeStampInvite = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField()

    class Meta:
        db_table = 'cdr04'

class CDR05(models.Model):
    SwitchId = models.IntegerField()
    IdCall = models.BigAutoField(primary_key=True)
    SequenceNumber = models.BigIntegerField()
    FileName = models.CharField(max_length=255)
    ServiceGroup = models.IntegerField()
    IncomingRoute = models.CharField(max_length=255)
    OriginatingIP = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    TerminatingCalledNumber = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    TerminatingCallingNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    EndTime = models.DateTimeField(blank=True, null=True)
    ConnectTime = models.DateTimeField(blank=True, null=True)
    AnswerTime = models.DateTimeField(blank=True, null=True)
    B_CountryCode = models.CharField(max_length=55)
    OutgoingRoute = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    StartTime = models.DateTimeField(blank=True, null=True)
    InPartnerId = models.IntegerField(blank=True, null=True)
    OutPartnerId = models.IntegerField(blank=True, null=True)
    MediaIP1 = models.CharField(max_length=255)
    MediaIP2 = models.CharField(max_length=255)
    InRFactor = models.IntegerField(blank=True, null=True)
    EgRFactor = models.IntegerField(blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    IngressTimeStampInvite = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField()

    class Meta:
        db_table = 'cdr05'

class CDR06(models.Model):
    SwitchId = models.IntegerField()
    IdCall = models.BigAutoField(primary_key=True)
    SequenceNumber = models.BigIntegerField()
    FileName = models.CharField(max_length=255)
    ServiceGroup = models.IntegerField()
    IncomingRoute = models.CharField(max_length=255)
    OriginatingIP = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    TerminatingCalledNumber = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    TerminatingCallingNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    EndTime = models.DateTimeField(blank=True, null=True)
    ConnectTime = models.DateTimeField(blank=True, null=True)
    AnswerTime = models.DateTimeField(blank=True, null=True)
    B_CountryCode = models.CharField(max_length=55)
    OutgoingRoute = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    StartTime = models.DateTimeField(blank=True, null=True)
    InPartnerId = models.IntegerField(blank=True, null=True)
    OutPartnerId = models.IntegerField(blank=True, null=True)
    MediaIP1 = models.CharField(max_length=255)
    MediaIP2 = models.CharField(max_length=255)
    InRFactor = models.IntegerField(blank=True, null=True)
    EgRFactor = models.IntegerField(blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    IngressTimeStampInvite = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField()

    class Meta:
        db_table = 'cdr06'

class CDR07(models.Model):
    SwitchId = models.IntegerField()
    IdCall = models.BigAutoField(primary_key=True)
    SequenceNumber = models.BigIntegerField()
    FileName = models.CharField(max_length=255)
    ServiceGroup = models.IntegerField()
    IncomingRoute = models.CharField(max_length=255)
    OriginatingIP = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    TerminatingCalledNumber = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    TerminatingCallingNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    EndTime = models.DateTimeField(blank=True, null=True)
    ConnectTime = models.DateTimeField(blank=True, null=True)
    AnswerTime = models.DateTimeField(blank=True, null=True)
    B_CountryCode = models.CharField(max_length=55)
    OutgoingRoute = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    StartTime = models.DateTimeField(blank=True, null=True)
    InPartnerId = models.IntegerField(blank=True, null=True)
    OutPartnerId = models.IntegerField(blank=True, null=True)
    MediaIP1 = models.CharField(max_length=255)
    MediaIP2 = models.CharField(max_length=255)
    InRFactor = models.IntegerField(blank=True, null=True)
    EgRFactor = models.IntegerField(blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    IngressTimeStampInvite = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField()

    class Meta:
        db_table = 'cdr07'

class CDR08(models.Model):
    SwitchId = models.IntegerField()
    IdCall = models.BigAutoField(primary_key=True)
    SequenceNumber = models.BigIntegerField()
    FileName = models.CharField(max_length=255)
    ServiceGroup = models.IntegerField()
    IncomingRoute = models.CharField(max_length=255)
    OriginatingIP = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    TerminatingCalledNumber = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    TerminatingCallingNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    EndTime = models.DateTimeField(blank=True, null=True)
    ConnectTime = models.DateTimeField(blank=True, null=True)
    AnswerTime = models.DateTimeField(blank=True, null=True)
    B_CountryCode = models.CharField(max_length=55)
    OutgoingRoute = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    StartTime = models.DateTimeField(blank=True, null=True)
    InPartnerId = models.IntegerField(blank=True, null=True)
    OutPartnerId = models.IntegerField(blank=True, null=True)
    MediaIP1 = models.CharField(max_length=255)
    MediaIP2 = models.CharField(max_length=255)
    InRFactor = models.IntegerField(blank=True, null=True)
    EgRFactor = models.IntegerField(blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    IngressTimeStampInvite = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField()

    class Meta:
        db_table = 'cdr08'

class CDR09(models.Model):
    SwitchId = models.IntegerField()
    IdCall = models.BigAutoField(primary_key=True)
    SequenceNumber = models.BigIntegerField()
    FileName = models.CharField(max_length=255)
    ServiceGroup = models.IntegerField()
    IncomingRoute = models.CharField(max_length=255)
    OriginatingIP = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    TerminatingCalledNumber = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    TerminatingCallingNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    EndTime = models.DateTimeField(blank=True, null=True)
    ConnectTime = models.DateTimeField(blank=True, null=True)
    AnswerTime = models.DateTimeField(blank=True, null=True)
    B_CountryCode = models.CharField(max_length=55)
    OutgoingRoute = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    StartTime = models.DateTimeField(blank=True, null=True)
    InPartnerId = models.IntegerField(blank=True, null=True)
    OutPartnerId = models.IntegerField(blank=True, null=True)
    MediaIP1 = models.CharField(max_length=255)
    MediaIP2 = models.CharField(max_length=255)
    InRFactor = models.IntegerField(blank=True, null=True)
    EgRFactor = models.IntegerField(blank=True, null=True)
    EgressQ850CauseCodeValue = models.IntegerField(blank=True, null=True)
    IngressTimeStampInvite = models.DateTimeField(blank=True, null=True)
    IngressTimeStamp18x = models.DateTimeField(blank=True, null=True)
    EgressTimeStamp18xRcvd = models.DateTimeField(blank=True, null=True)
    IngressReleaseCodeValue = models.IntegerField()

    class Meta:
        db_table = 'cdr09'

class Summary01(models.Model):
    sumid = models.BigAutoField(primary_key=True)
    SeqNum = models.BigIntegerField()
    ServiceGroup = models.IntegerField()
    OriginatingIP = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    StartTime = models.DateTimeField(blank=True, null=True)
    ITSI = models.DateTimeField(blank=True, null=True) 
    ITS18x = models.DateTimeField(blank=True, null=True) 
    CountryCode = models.CharField(max_length=55) 
    inPartnerid = models.IntegerField(blank=True, null=True)
    outPartnerid = models.IntegerField(blank=True, null=True)
    CauseCode = models.IntegerField() 
    CSSR = models.FloatField() 
    ASR = models.FloatField() 
    ACDMin = models.FloatField() 
    PDD = models.FloatField(blank=True, null=True) 

    class Meta:
        db_table = 'summary01' 

class Summary02(models.Model):
    sumid = models.BigAutoField(primary_key=True)
    SeqNum = models.BigIntegerField()
    ServiceGroup = models.IntegerField()
    OriginatingIP = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    StartTime = models.DateTimeField(blank=True, null=True)
    ITSI = models.DateTimeField(blank=True, null=True) 
    ITS18x = models.DateTimeField(blank=True, null=True) 
    CountryCode = models.CharField(max_length=55) 
    inPartnerid = models.IntegerField(blank=True, null=True)
    outPartnerid = models.IntegerField(blank=True, null=True)
    CauseCode = models.IntegerField() 
    CSSR = models.FloatField() 
    ASR = models.FloatField() 
    ACDMin = models.FloatField() 
    PDD = models.FloatField(blank=True, null=True) 

    class Meta:
        db_table = 'summary02' 

class Summary03(models.Model):
    sumid = models.BigAutoField(primary_key=True)
    SeqNum = models.BigIntegerField()
    ServiceGroup = models.IntegerField()
    OriginatingIP = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    StartTime = models.DateTimeField(blank=True, null=True)
    ITSI = models.DateTimeField(blank=True, null=True) 
    ITS18x = models.DateTimeField(blank=True, null=True) 
    CountryCode = models.CharField(max_length=55) 
    inPartnerid = models.IntegerField(blank=True, null=True)
    outPartnerid = models.IntegerField(blank=True, null=True)
    CauseCode = models.IntegerField() 
    CSSR = models.FloatField() 
    ASR = models.FloatField() 
    ACDMin = models.FloatField() 
    PDD = models.FloatField(blank=True, null=True) 

    class Meta:
        db_table = 'summary03' 

class Summary04(models.Model):
    sumid = models.BigAutoField(primary_key=True)
    SeqNum = models.BigIntegerField()
    ServiceGroup = models.IntegerField()
    OriginatingIP = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    StartTime = models.DateTimeField(blank=True, null=True)
    ITSI = models.DateTimeField(blank=True, null=True) 
    ITS18x = models.DateTimeField(blank=True, null=True) 
    CountryCode = models.CharField(max_length=55) 
    inPartnerid = models.IntegerField(blank=True, null=True)
    outPartnerid = models.IntegerField(blank=True, null=True)
    CauseCode = models.IntegerField() 
    CSSR = models.FloatField() 
    ASR = models.FloatField() 
    ACDMin = models.FloatField() 
    PDD = models.FloatField(blank=True, null=True) 

    class Meta:
        db_table = 'summary04' 

class Summary05(models.Model):
    sumid = models.BigAutoField(primary_key=True)
    SeqNum = models.BigIntegerField()
    ServiceGroup = models.IntegerField()
    OriginatingIP = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    StartTime = models.DateTimeField(blank=True, null=True)
    ITSI = models.DateTimeField(blank=True, null=True) 
    ITS18x = models.DateTimeField(blank=True, null=True) 
    CountryCode = models.CharField(max_length=55) 
    inPartnerid = models.IntegerField(blank=True, null=True)
    outPartnerid = models.IntegerField(blank=True, null=True)
    CauseCode = models.IntegerField() 
    CSSR = models.FloatField() 
    ASR = models.FloatField() 
    ACDMin = models.FloatField() 
    PDD = models.FloatField(blank=True, null=True) 

    class Meta:
        db_table = 'summary05' 

class Summary06(models.Model):
    sumid = models.BigAutoField(primary_key=True)
    SeqNum = models.BigIntegerField()
    ServiceGroup = models.IntegerField()
    OriginatingIP = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    StartTime = models.DateTimeField(blank=True, null=True)
    ITSI = models.DateTimeField(blank=True, null=True) 
    ITS18x = models.DateTimeField(blank=True, null=True) 
    CountryCode = models.CharField(max_length=55) 
    inPartnerid = models.IntegerField(blank=True, null=True)
    outPartnerid = models.IntegerField(blank=True, null=True)
    CauseCode = models.IntegerField() 
    CSSR = models.FloatField() 
    ASR = models.FloatField() 
    ACDMin = models.FloatField() 
    PDD = models.FloatField(blank=True, null=True) 

    class Meta:
        db_table = 'summary06'

class Summary07(models.Model):
    sumid = models.BigAutoField(primary_key=True)
    SeqNum = models.BigIntegerField()
    ServiceGroup = models.IntegerField()
    OriginatingIP = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    StartTime = models.DateTimeField(blank=True, null=True)
    ITSI = models.DateTimeField(blank=True, null=True) 
    ITS18x = models.DateTimeField(blank=True, null=True) 
    CountryCode = models.CharField(max_length=55) 
    inPartnerid = models.IntegerField(blank=True, null=True)
    outPartnerid = models.IntegerField(blank=True, null=True)
    CauseCode = models.IntegerField() 
    CSSR = models.FloatField() 
    ASR = models.FloatField() 
    ACDMin = models.FloatField() 
    PDD = models.FloatField(blank=True, null=True) 

    class Meta:
        db_table = 'summary07' 

class Summary08(models.Model):
    sumid = models.BigAutoField(primary_key=True)
    SeqNum = models.BigIntegerField()
    ServiceGroup = models.IntegerField()
    OriginatingIP = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    StartTime = models.DateTimeField(blank=True, null=True)
    ITSI = models.DateTimeField(blank=True, null=True) 
    ITS18x = models.DateTimeField(blank=True, null=True) 
    CountryCode = models.CharField(max_length=55) 
    inPartnerid = models.IntegerField(blank=True, null=True)
    outPartnerid = models.IntegerField(blank=True, null=True)
    CauseCode = models.IntegerField() 
    CSSR = models.FloatField() 
    ASR = models.FloatField() 
    ACDMin = models.FloatField() 
    PDD = models.FloatField(blank=True, null=True) 

    class Meta:
        db_table = 'summary08' 

class Summary09(models.Model):
    sumid = models.BigAutoField(primary_key=True)
    SeqNum = models.BigIntegerField()
    ServiceGroup = models.IntegerField()
    OriginatingIP = models.CharField(max_length=255)
    TerminatingIP = models.CharField(max_length=255)
    OriginatingCallingNumber = models.CharField(max_length=255)
    OriginatingCalledNumber = models.CharField(max_length=255)
    DurationSec = models.FloatField()
    StartTime = models.DateTimeField(blank=True, null=True)
    ITSI = models.DateTimeField(blank=True, null=True) 
    ITS18x = models.DateTimeField(blank=True, null=True) 
    CountryCode = models.CharField(max_length=55) 
    inPartnerid = models.IntegerField(blank=True, null=True)
    outPartnerid = models.IntegerField(blank=True, null=True)
    CauseCode = models.IntegerField() 
    CSSR = models.FloatField() 
    ASR = models.FloatField() 
    ACDMin = models.FloatField() 
    PDD = models.FloatField(blank=True, null=True) 

    class Meta:
        db_table = 'summary09'