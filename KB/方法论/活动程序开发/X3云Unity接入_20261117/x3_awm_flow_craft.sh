#!/bin/sh
# X3 真机测试流程范例：冷启动 -> 330 登录 -> 主界面 -> 制作(铃铛) -> 做小麦啤酒 -> 等完成 -> 关面板
# 坐标按 1080x2436（Infinix 1207025456012683）；换机型要重取坐标
PKG=com.a3.tavernlegend.googleplay
LOGDIR=/sdcard/Android/data/$PKG/files/Logs
mkdir -p out
T0=$(date +%s)
step(){ echo "[$(( $(date +%s)-T0 ))s] $1" | tee -a out/steps.txt; }
shot(){ adb exec-out screencap -p > "out/$1.png"; step "截图 $1"; }
adb shell input keyevent KEYCODE_WAKEUP
step "冷启动"
adb shell am force-stop $PKG; sleep 1
adb shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
sleep 8; LOG=""
i=0; while [ $i -lt 60 ]; do
  LOG=$(adb shell ls -t $LOGDIR 2>/dev/null | tr -d '\r' | head -1)
  if [ -n "$LOG" ] && adb shell grep -q "CreateLoginReq" "$LOGDIR/$LOG" 2>/dev/null; then break; fi
  sleep 3; i=$((i+1))
done
step "登录请求已发（$LOG）"
sleep 30; shot 01_主界面
adb shell input tap 959 2025; sleep 3; step "点 制作"; shot 02_制作面板
adb shell input tap 538 1769; sleep 2; step "点 第2张配方卡（卡片顺序会变：上次=小麦啤酒，这次=威士忌）"; shot 03_开始制作
sleep 12; shot 04_制作完成
adb shell input tap 1003 805; sleep 2; step "点 关闭"; shot 05_回主界面
adb pull "$LOGDIR/$LOG" out/raw.log >/dev/null 2>&1
sed -E 's/eyJ[A-Za-z0-9_.-]{20,}/<JWT>/g' out/raw.log > out/game.log && rm -f out/raw.log
grep -E "CreateLoginReq|manifest from cache succeed, source = main|Pull remote bundle manifest.*main" out/game.log | head -3 | tee -a out/steps.txt
step "结束"
grep -q "CreateLoginReq: playerId: .*serverId: 330" out/game.log
