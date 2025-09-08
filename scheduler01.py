import subprocess
import logging
import time

logging.basicConfig(filename='scheduler01.log', level=logging.INFO, format='%(asctime)s - %(message)s')

def run_script(script_name):
    try:
        logging.info(f"Starting {script_name}.py")
        
        with subprocess.Popen(['python', 'manage.py', script_name], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as proc:
            for line in proc.stdout:
                logging.info(f"{script_name}.py: {line.strip()}")
            for line in proc.stderr:
                logging.error(f"{script_name}.py Error: {line.strip()}")

        logging.info(f"Completed {script_name}.py with exit code {proc.returncode}")
        
    except Exception as e:
        logging.error(f"Error running {script_name}: {e}")

def run_all_tasks():
    tasks = ['duplicate01','rawcdr01', 'cdr01', 'sum01', 'rawcdr_archive01', 'cdr_archive01', 'sum_archive01']
    
    for task in tasks:
        run_script(task)
        time.sleep(0.001)  

if __name__ == "__main__":
    while True:
        run_all_tasks()
        time.sleep(0.001)  
