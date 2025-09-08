# Path to the folder
$folder = "C:\ICX_Dialogic\Processed"

# Log File
$logFile = "C:\Performance_System\icx\logs\delete_old_cdr_log.txt"

# Get the current date minus 20 days 
$cutoff = (Get-Date).AddDays(-20)

# Log Start Time
Add-Content $logFile "==== Script Started at $(Get-Date) ===="

# Get all files older than 20 days
$oldFiles = Get-ChildItem -Path $folder -File | Where-Object { $_.LastWriteTime -lt $cutoff }

# Count of deleted files
$fileCount = $oldFiles.Count

# Delete the files
$oldFiles | ForEach-Object {
    Remove-Item $_.FullName -Force
}

# Log Completion Time and File Count
Add-Content $logFile "Deleted $fileCount files older than 20 days."
Add-Content $logFile "==== Completed at $(Get-Date) ===="
Add-Content $logFile ""
