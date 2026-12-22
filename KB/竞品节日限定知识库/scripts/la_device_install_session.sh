#!/bin/sh
set -eu
mkdir -p out
PACKAGE=com.phs.global
adb shell pm list packages "$PACKAGE" > out/existing-package.txt
if grep -q "package:$PACKAGE" out/existing-package.txt; then
  printf 'Existing LA installation detected; not replacing package or touching its account.\n' > out/session-status.txt
  adb shell dumpsys package "$PACKAGE" > out/package.txt
  exit 4
fi
adb install-multiple apks/base.apk apks/split_abPack1.apk apks/split_config.arm64_v8a.apk apks/split_config.en.apk > out/install.txt 2>&1
adb shell dumpsys package "$PACKAGE" > out/package.txt
adb shell am start -n com.phs.global/com.games37.sdk.AtlasPluginDemoActivity > out/launch.txt 2>&1
sleep 8
adb exec-out screencap -p > out/start-08s.png
sleep 12
adb exec-out screencap -p > out/start-20s.png
sleep 20
adb exec-out screencap -p > out/start-40s.png
adb shell uiautomator dump /sdcard/la_session_start.xml > out/ui-dump.txt 2>&1 || true
adb pull /sdcard/la_session_start.xml out/start-ui.xml > out/ui-pull.txt 2>&1 || true
PID=$(adb shell pidof "$PACKAGE" | tr -d '\r' || true)
if [ -n "$PID" ]; then adb logcat -d --pid="$PID" -t 500 > out/last-asylum-logcat.txt 2>&1 || true; fi
printf 'Fresh LA v1.0.108 installed and launched. Holding this one device for preview inspection for 600 seconds.\n' > out/session-status.txt
sleep 600
adb exec-out screencap -p > out/session-final.png
printf 'LA session ended. Existing applications and their account data were not modified.\n' >> out/session-status.txt
