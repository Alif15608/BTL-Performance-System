from django.db import models

class CDRBase(models.Model):
    cid = models.BigAutoField(primary_key=True)
    SwitchId = models.IntegerField()
    IdCall = models.BigIntegerField()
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
        abstract = True

class SummaryBase(models.Model):
    id = models.BigAutoField(primary_key=True)
    sumid = models.BigIntegerField()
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
        abstract = True

# Create a dictionary to store all dynamically created models
dynamic_models = {}

# Create 31 tables for each category (CDRBase)
for i in range(1, 32):
    table_name = f'cdr_dom{i:02d}'
    dynamic_models[table_name] = type(table_name, (CDRBase,), {
        '__module__': __name__,
        'Meta': type('Meta', (CDRBase.Meta,), {'db_table': table_name})
    })

    table_name = f'cdr_intinc{i:02d}'
    dynamic_models[table_name] = type(table_name, (CDRBase,), {
        '__module__': __name__,
        'Meta': type('Meta', (CDRBase.Meta,), {'db_table': table_name})
    })

    table_name = f'cdr_intout{i:02d}'
    dynamic_models[table_name] = type(table_name, (CDRBase,), {
        '__module__': __name__,
        'Meta': type('Meta', (CDRBase.Meta,), {'db_table': table_name})
    })

# Create 31 tables for each category (SummaryBase)
for i in range(1, 32):
    table_name = f'sum_dom{i:02d}'
    dynamic_models[table_name] = type(table_name, (SummaryBase,), {
        '__module__': __name__,
        'Meta': type('Meta', (SummaryBase.Meta,), {'db_table': table_name})
    })

    table_name = f'sum_intinc{i:02d}'
    dynamic_models[table_name] = type(table_name, (SummaryBase,), {
        '__module__': __name__,
        'Meta': type('Meta', (SummaryBase.Meta,), {'db_table': table_name})
    })

    table_name = f'sum_intout{i:02d}'
    dynamic_models[table_name] = type(table_name, (SummaryBase,), {
        '__module__': __name__,
        'Meta': type('Meta', (SummaryBase.Meta,), {'db_table': table_name})
    })

# Add dynamic models to the global namespace
for model_name, model_class in dynamic_models.items():
    globals()[model_name] = model_class