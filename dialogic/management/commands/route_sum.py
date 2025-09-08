

from django.core.management.base import BaseCommand
from django.db import transaction
from dialogic.models import CDR_Archive, Summary_Archive

class Command(BaseCommand):
    help = "Efficiently updates inPartnerid and outPartnerid in Summary_Archive using CDR_Archive SequenceNumber mapping"

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.NOTICE("Updating Summary_Archive partner IDs in bulk..."))

        batch_size = 5000  # Adjust batch size to fit memory constraints

        with transaction.atomic():
            # Fetch CDR records in chunks to avoid memory overload
            cdr_iterator = CDR_Archive.objects.exclude(
                InPartnerId__isnull=True, OutPartnerId__isnull=True
            ).iterator(chunk_size=batch_size)

            cdr_map = {}  # Temporary dictionary for mapping

            for cdr in cdr_iterator:
                cdr_map[cdr.SequenceNumber] = (cdr.InPartnerId, cdr.OutPartnerId)

                # Process and clear mapping if it gets too large
                if len(cdr_map) >= batch_size:
                    self.update_summary_archive(cdr_map)
                    cdr_map.clear()

            # Process any remaining records
            if cdr_map:
                self.update_summary_archive(cdr_map)

        self.stdout.write(self.style.SUCCESS("Bulk update completed!"))

    def update_summary_archive(self, cdr_map):
        """Efficiently updates Summary_Archive records in chunks."""
        batch_size = 5000
        records_to_update = []

        # Fetch Summary_Archive in chunks
        summary_iterator = Summary_Archive.objects.filter(
            inPartnerid__isnull=True, outPartnerid__isnull=True
        ).iterator(chunk_size=batch_size)

        for summary in summary_iterator:
            if summary.SeqNum in cdr_map:
                in_partner, out_partner = cdr_map[summary.SeqNum]
                updated = False

                if summary.inPartnerid is None and in_partner is not None:
                    summary.inPartnerid = in_partner
                    updated = True

                if summary.outPartnerid is None and out_partner is not None:
                    summary.outPartnerid = out_partner
                    updated = True

                if updated:
                    records_to_update.append(summary)

                # Perform bulk update in batches
                if len(records_to_update) >= batch_size:
                    Summary_Archive.objects.bulk_update(
                        records_to_update, ['inPartnerid', 'outPartnerid']
                    )
                    records_to_update.clear()

        # Final bulk update
        if records_to_update:
            Summary_Archive.objects.bulk_update(
                records_to_update, ['inPartnerid', 'outPartnerid']
            )


