@echo off
rem Manual user action only. The assistant must not auto-launch this file.
pwsh.exe -NoLogo -NoProfile -File "%~dp0manual-slot-cleanup.ps1"
set "slotCleanupExit=%ERRORLEVEL%"
echo.
echo Cleanup exit code: %slotCleanupExit%
echo Keep this window open to review the result above.
pause
exit /b %slotCleanupExit%
