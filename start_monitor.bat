@echo off
REM ============================================================
REM WhatsApp Signal Bridge - Start WhatsApp Monitor
REM ============================================================
REM Starts the enabled message monitor.
REM ============================================================

cd /d C:\WhatsAppSignalBot
echo Starting the WhatsApp monitor with config.whatsapp.json...
echo.
python monitor.py config.whatsapp.json
pause
