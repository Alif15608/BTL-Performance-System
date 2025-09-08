import os
import gzip
import csv

# Directory containing the files
directory = r'C:\ICX_Dialogic\Duplicate'

# Initialize a total count variable
total_rows = 0

# Iterate through each file in the directory
for filename in os.listdir(directory):
    if filename.endswith('.csv.gz'):
        file_path = os.path.join(directory, filename)
        
        # Open and read the gzip-compressed CSV file
        with gzip.open(file_path, mode='rt') as f:
            reader = csv.reader(f)
            row_count = sum(1 for row in reader) - 1  # Subtract 1 to exclude the header
            
            # Log the row count for this file
            print(f'{filename}: {row_count} rows (excluding header)')
            
            # Add to the total count
            total_rows += row_count

# Print the total number of rows across all files
print(f'Total rows across all files (excluding headers): {total_rows}')
