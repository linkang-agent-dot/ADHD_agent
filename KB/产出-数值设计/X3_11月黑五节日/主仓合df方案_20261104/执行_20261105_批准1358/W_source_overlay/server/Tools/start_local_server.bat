@echo off
rem UTF-8 so for /f can read local_conf.ini: under cp936/cp950 the CJK comment lines swallow the next newline and dkvk reads empty.
chcp 65001 >nul
setlocal enabledelayedexpansion

set "TOOLS_DIR=%~dp0"
pushd "%TOOLS_DIR%" || exit /b 1

set "vsid="
call :readini local_conf.ini server sid vsid
set "vcid="
call :readini local_conf.ini server centerid vcid

if "%vsid%"=="" (
    echo [start_local_server] local_conf.ini missing [server] sid, or key has spaces around '='.
    echo [start_local_server] Expected format: sid=3001
    popd
    pause
    exit /b 1
)
if "%vcid%"=="" (
    echo [start_local_server] local_conf.ini missing [server] centerid, or key has spaces around '='.
    echo [start_local_server] Expected format: centerid=71
    popd
    pause
    exit /b 1
)

cd ..
if /i not "%~1"=="skip-link" (
    start /wait make-links.bat
)

rem Build GameServer.Hotfix / MapServer.Hotfix (also builds main projects via project refs).
rem build.py deploys Hotfix dlls to Resource/Hotfix/Debug for runtime Meta loading.
dotnet build GameServer.Hotfix\GameServer.Hotfix.csproj %X3_DOTNET_BUILD_ARGS%
if errorlevel 1 (
    echo [start_local_server] GameServer build failed.
    popd
    pause
    exit /b 1
)

dotnet build MapServer.Hotfix\MapServer.Hotfix.csproj %X3_DOTNET_BUILD_ARGS%
if errorlevel 1 (
    echo [start_local_server] MapServer build failed.
    popd
    pause
    exit /b 1
)

if /i not "%X3_KEEP_LOGS%"=="1" (
rem Clear stale server logs before start -- keep kvk-* (KVK MapServer shares this logs dir;
rem deleting the whole dir kills the log files a running KVK is still writing to).
rem KVK's own logs are cleared by start_local_kvk.bat. Mirrors start_local_server.sh.
for %%p in (GameServer MapServer) do (
    for %%c in (Debug Release) do (
        if exist "%%p\bin\%%c\net8.0\logs" (
            for %%f in ("%%p\bin\%%c\net8.0\logs\*") do (
                echo %%~nxf | findstr /i /b "kvk-" >nul || del /q "%%f"
            )
        )
    )
)

)

if /i "%X3_HEADLESS%"=="1" (
    python Tools\launch_local_process.py GameServer %vsid% %vsid% %vcid%
    if errorlevel 1 exit /b 1
    ping 127.0.0.1 -n 4 >nul
    set /a nid=vsid+1
    python Tools\launch_local_process.py MapServer %vsid% !nid! %vcid%
    if errorlevel 1 exit /b 1
    popd
    exit /b 0
)

start "GameServer-%vsid%" dotnet run --project GameServer --no-build -- -sid %vsid% -nid %vsid% -csid %vcid% -e local -ll debug -lf logs/game-%vsid%.log
ping 127.0.0.1 -n 4 >nul
set /a nid=vsid+1
start "MapServer-%vsid%" dotnet run --project MapServer --no-build -- -sid %vsid% -nid %nid% -csid %vcid% -e local -ll debug -lf logs/map-%vsid%.log

popd
exit /b 0

:readini
@setlocal enableextensions enabledelayedexpansion
@echo off
set file=%~1
set area=[%~2]
set key=%~3
set currarea=
set var=
for /f "usebackq delims=" %%a in ("!file!") do (
    set ln=%%a
    if "x!ln:~0,1!"=="x[" (
        set currarea=!ln!
    ) else (
        for /f "tokens=1,2 delims==" %%b in ("!ln!") do (
            set currkey=%%b
            set currval=%%c
            if "x!area!"=="x!currarea!" (
                if "x!key!"=="x!currkey!" (
                    set var=!currval!
                )
            )
        )
    )
)
(endlocal
    set "%~4=%var%"
)
goto:eof

