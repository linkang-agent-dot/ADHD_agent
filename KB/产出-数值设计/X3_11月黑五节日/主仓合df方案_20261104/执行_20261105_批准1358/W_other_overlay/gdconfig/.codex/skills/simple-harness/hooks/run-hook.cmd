: << 'CMDBLOCK'
@echo off
REM Cross-platform polyglot wrapper for hook scripts.
REM On Windows: cmd.exe runs the batch portion, which finds and calls bash.
REM On Unix: the shell interprets this as a script (: is a no-op in bash).
REM
REM Usage: run-hook.cmd <script-name> [args...]

chcp 65001 >nul 2>nul

if "%~1"=="" (
    echo run-hook.cmd: missing script name >&2
    exit /b 1
)

set "HOOK_DIR=%~dp0"

REM Try Git for Windows bash in standard locations
if exist "C:\Program Files\Git\bin\bash.exe" (
    "C:\Program Files\Git\bin\bash.exe" "%HOOK_DIR%%~1" "%~2" "%~3" "%~4" "%~5" "%~6" "%~7" "%~8" "%~9"
    exit /b %ERRORLEVEL%
)
if exist "C:\Program Files (x86)\Git\bin\bash.exe" (
    "C:\Program Files (x86)\Git\bin\bash.exe" "%HOOK_DIR%%~1" "%~2" "%~3" "%~4" "%~5" "%~6" "%~7" "%~8" "%~9"
    exit /b %ERRORLEVEL%
)

REM Try to locate bash via git installation path
if not defined GIT_EXE_DIR (
    for /f "delims=" %%G in ('where git 2^>nul') do (
        if not defined GIT_EXE_DIR set "GIT_EXE_DIR=%%~dpG"
    )
)
if defined GIT_EXE_DIR (
    if exist "%GIT_EXE_DIR%bash.exe" (
        "%GIT_EXE_DIR%bash.exe" "%HOOK_DIR%%~1" "%~2" "%~3" "%~4" "%~5" "%~6" "%~7" "%~8" "%~9"
        exit /b %ERRORLEVEL%
    )
    for %%P in ("%GIT_EXE_DIR%..") do (
        if exist "%%~fP\bin\bash.exe" (
            "%%~fP\bin\bash.exe" "%HOOK_DIR%%~1" "%~2" "%~3" "%~4" "%~5" "%~6" "%~7" "%~8" "%~9"
            exit /b %ERRORLEVEL%
        )
    )
)

REM Try bash on PATH
where bash >nul 2>nul
if %ERRORLEVEL% equ 0 (
    bash "%HOOK_DIR%%~1" "%~2" "%~3" "%~4" "%~5" "%~6" "%~7" "%~8" "%~9"
    exit /b %ERRORLEVEL%
)

echo [simple-harness] WARNING: bash not found, hook skipped. Install Git for Windows to enable hooks. >&2
exit /b 0
CMDBLOCK

# Unix: run the named script directly
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SCRIPT_NAME="$1"
shift
exec bash "${SCRIPT_DIR}/${SCRIPT_NAME}" "$@"
