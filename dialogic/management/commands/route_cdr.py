from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q  # Import Q for complex queries
from dialogic.models import CDR_Archive, Route

class Command(BaseCommand):
    help = "Updates InPartnerId and OutPartnerId in CDR_Archive using Route table"

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.NOTICE("Updating CDR partner IDs in bulk..."))

        with transaction.atomic():  # Ensures atomicity for batch processing
            # Create a lookup dictionary for quick RouteName -> idPartner mapping
            route_map = {route.RouteName: route.idPartner for route in Route.objects.all()}

            # Fetch CDR records where InPartnerId or OutPartnerId is NULL or 0
            cdr_records = CDR_Archive.objects.filter(
                Q(InPartnerId__isnull=True) | Q(InPartnerId=0) |
                Q(OutPartnerId__isnull=True) | Q(OutPartnerId=0)
            )

            # Prepare records for bulk update
            records_to_update = []

            for cdr in cdr_records:
                updated = False

                # Update InPartnerId if it's NULL or 0 and IncomingRoute exists in Route
                if (cdr.InPartnerId is None or cdr.InPartnerId == 0) and cdr.IncomingRoute in route_map:
                    cdr.InPartnerId = route_map[cdr.IncomingRoute]
                    updated = True

                # Update OutPartnerId if it's NULL or 0 and OutgoingRoute exists in Route
                if (cdr.OutPartnerId is None or cdr.OutPartnerId == 0) and cdr.OutgoingRoute in route_map:
                    cdr.OutPartnerId = route_map[cdr.OutgoingRoute]
                    updated = True

                if updated:
                    records_to_update.append(cdr)

            # Perform bulk update if there are records to update
            if records_to_update:
                CDR_Archive.objects.bulk_update(records_to_update, ['InPartnerId', 'OutPartnerId'], batch_size=50000)
                self.stdout.write(self.style.SUCCESS(f"Successfully updated {len(records_to_update)} CDR records in bulk."))

        self.stdout.write(self.style.SUCCESS("Bulk update completed!"))
