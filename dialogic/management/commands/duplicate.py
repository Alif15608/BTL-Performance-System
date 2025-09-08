#import time #added later
import logging
import os
import shutil
from django.core.management.base import BaseCommand

#logging.basicConfig(level=logging.INFO) #added later
#logger = logging.getLogger(__name__) #added later

class Command(BaseCommand):
    help = 'Move files based on the existence in another directory'

    #start_time = time.time()  # added later
    #logger.info(f"Duplicate checking started ....") #added later
    
    def handle(self, *args, **options):
        source_dir = r'C:\ICX_Dialogic\CDR'
        processed_dir = r'C:\ICX_Dialogic\Processed'
        duplicate_dir = r'C:\ICX_Dialogic\Duplicate'
        collection_dir = r'C:\ICX_Dialogic\Collection'

        files = os.listdir(source_dir)
        if not files:
            return

        filename = files[0]
        src_file = os.path.join(source_dir, filename)
        processed_file = os.path.join(processed_dir, filename)

        try:
            if os.path.exists(processed_file):
                shutil.move(src_file, duplicate_dir)
            else:
                shutil.move(src_file, collection_dir)
        except Exception as e:
            logging.error(f"Error processing file {filename}: {e}")

    #logger.info(f"Duplicate checking completed in {time.time()-start_time:.2f} seconds.") #added later