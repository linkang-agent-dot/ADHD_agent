@echo off
rem UTF-8 so for /f can read local_conf.ini: under cp936/cp950 the CJK comment lines swallow the next newline and dkvk reads empty.
chcp 65001 >nul
setlocal enabledelayedexpansion

set "TOOLS_DIR=%~dp0"
pushd "%TOOLS_DIR%" || exit /b 1

set "vcid="
call :readini local_conf.ini server centerid vcid

if "%vcid%"=="" (
    echo [start_local_center] local_conf.ini missing [server] centerid, or key has spaces around '='.
    echo [start_local_center] Expected format: centerid=71
    popd
    pause
    exit /b 1
)

rem dkvk 非空时给 center 带 -dkvk，让 KVK 战斗结算定向到指定地图服务器；留空走原随机池流程。
set "vdkvk="
call :readini local_conf.ini server dkvk vdkvk
set "dkvk_arg="
if not "%vdkvk%"=="" set "dkvk_arg=-dkvk %vdkvk%"

cd ..
if /i not "%~1"=="skip-link" (
    start /wait make-links.bat
)

rem Build CenterServer.Hotfix (also builds CenterServer via project ref).
rem build.py deploys Hotfix dlls to Resource/Hotfix/Debug for runtime Meta loading.
dotnet build CenterServer.Hotfix\CenterServer.Hotfix.csproj %X3_DOTNET_BUILD_ARGS%
if errorlevel 1 (
    echo [start_local_center] dotnet build failed.
    popd
    pause
    exit /b 1
)

if /i not "%X3_KEEP_LOGS%"=="1" (
rem Clear stale server logs before start
for %%c in (Debug Release) do (
    if exist "CenterServer\bin\%%c\net8.0\logs" rd /s /q "CenterServer\bin\%%c\net8.0\logs"
)

)

if /i "%X3_HEADLESS%"=="1" (
    set "headless_dkvk="
    if not "%vdkvk%"=="" set "headless_dkvk=--dkvk %vdkvk%"
    python Tools\launch_local_process.py CenterServer %vcid% %vcid% %vcid% !headless_dkvk!
    if errorlevel 1 exit /b 1
    popd
    exit /b 0
)

start "CenterServer-%vcid%" dotnet run --project CenterServer --no-build -- -sid %vcid% -nid %vcid% -csid %vcid% -e local -ll debug -lf logs/center.log %dkvk_arg%
ping 127.0.0.1 -n 4 >nul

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
