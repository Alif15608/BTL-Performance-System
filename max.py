#import os
#print(os.cpu_count())

import mysql.connector
import logging

# Set up logging
logging.basicConfig(filename='duplicate_sum_check.log', level=logging.INFO, format='%(asctime)s - %(message)s')

def check_duplicates():
    conn = None  # Initialize conn to None

    try:
        # Connect to your MySQL database
        conn = mysql.connector.connect(
            host='103.134.89.148',        # e.g., 'localhost'
            user='alif',    # your MySQL username
            password='Alif@2k25##%', # your MySQL password
            database='btl_performance'  # your database name
        )
        cursor = conn.cursor()

        # SQL query to find duplicates based on SeqNum
        query = """
        SELECT SeqNum, COUNT(*) as count
        FROM btl_performance.summary
        GROUP BY SeqNum
        HAVING COUNT(*) > 1;
        """

        cursor.execute(query)
        duplicates = cursor.fetchall()

        if duplicates:
            logging.info("Duplicate SeqNum entries found:")
            for row in duplicates:
                logging.info(f"SeqNum: {row[0]}, Count: {row[1]}")
        else:
            logging.info("No duplicate SeqNum entries found.")

    except mysql.connector.Error as err:
        logging.error(f"Error checking for duplicates: {err}")

    finally:
        if conn is not None and conn.is_connected():  # Ensure conn is valid before closing
            conn.close()

if __name__ == "__main__":
    check_duplicates()
