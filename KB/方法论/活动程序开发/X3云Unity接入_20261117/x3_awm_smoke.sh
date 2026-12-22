#!/bin/sh
# X3 最小冒烟：用手机上已装的包（不装 apk、不推 DLL）冷启动 -> beta 330 登录 -> 截主界面
# 用法（在本脚本所在目录）：awm run --workspace x3-<你的名>-smoke --device serial:<序列号> --output 'out/**' -- sh x3_awm_smoke.sh
# 新角色会卡在检疫 FTE 开场：先对该 playerId 发 GM skipallguide + sirentrackingfinishnpc 1（见手册）再跑
PKG=com.a3.tavernlegend.googleplay
LOGDIR=/sdcard/Android/data/$PKG/files/Logs
mkdir -p out
adb shell dumpsys package $PKG | grep -m2 -E "versionName|versionCode" > out/pkg.txt
adb shell cat /sdcard/Android/data/$PKG/files/trick/trick.json > out/trick.json 2>&1
adb shell input keyevent KEYCODE_WAKEUP; adb shell wm dismiss-keyguard 2>/dev/null
adb shell am force-stop $PKG; sleep 1
T0=$(date +%s)
adb shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
sleep 8
LOG=""
i=0; while [ $i -lt 60 ]; do
  LOG=$(adb shell ls -t $LOGDIR 2>/dev/null | tr -d '\r' | head -1)
  if [ -n "$LOG" ] && adb shell grep -q "CreateLoginReq" "$LOGDIR/$LOG" 2>/dev/null; then echo "login req after $(( $(date +%s)-T0 ))s ($LOG)"; break; fi
  sleep 3; i=$((i+1))
done
sleep 35   # 等主界面加载、弹窗出来
adb exec-out screencap -p > out/screen.png
adb pull "$LOGDIR/$LOG" out/raw.log >/dev/null 2>&1
# 日志里有登录 JWT/refresh_token：脱敏后才放进产物，原文删掉
sed -E 's/eyJ[A-Za-z0-9_.-]{20,}/<JWT>/g' out/raw.log > out/game.log && rm -f out/raw.log
grep -E "manifest/main/|ConnectServer: serverId|CreateLoginReq" out/game.log | head -5
echo "total $(( $(date +%s)-T0 ))s"
grep -q "CreateLoginReq: playerId: .*serverId: 330" out/game.log
