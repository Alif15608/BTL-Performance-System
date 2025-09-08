@echo off
set LOGFILE=C:\Performance_System\icx\logs\truncate31tables_log.txt

:: Ensure log directory exists
if not exist "C:\Performance_System\icx\logs" (
    mkdir "C:\Performance_System\icx\logs"
)

echo [%DATE% %TIME%] Running truncate_table_31 command >> "%LOGFILE%"
cd /d C:\Performance_System\icx
python manage.py truncate_table_31 >> "%LOGFILE%" 2>&1
