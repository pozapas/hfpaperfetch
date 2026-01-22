@echo off
REM Batch script to run the paper downloader
REM Can be scheduled with Windows Task Scheduler

cd /d "%~dp0"
python download_papers.py

if %ERRORLEVEL% NEQ 0 (
    echo Error occurred during download
    exit /b %ERRORLEVEL%
)

echo Download completed successfully
