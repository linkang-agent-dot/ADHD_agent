#!/bin/sh
# X3 夜间真机全流程 worker 端执行脚本（在 AWM mac13 worker 上执行）
# 红线：严禁 adb kill-server / adb reconnect；严禁未脱敏 game.log 进入 out/；改分辨率必须 trap 恢复。
set -u

PKG="com.a3.tavernlegend.googleplay"
LOGDIR="/sdcard/Android/data/$PKG/files/Logs"
TRICK_DIR="/sdcard/Android/data/$PKG/files/trick"
MIN_APK_BYTES=104857600  # 100 MiB

mkdir -p out
T0=$(date +%s)

# 加载本轮配置（由本机编排器生成到干净 staging 目录）
if [ -f "./job.env" ]; then
  # shellcheck disable=SC1091
  . ./job.env
fi

TARGET_ENV="${TARGET_ENV:-beta}"
TARGET_SERVER="${TARGET_SERVER:-330}"
APK_URL="${APK_URL:-}"
APK_CACHE_KEY="${APK_CACHE_KEY:-latest}"
SKIP_INSTALL="${SKIP_INSTALL:-0}"
SIM_4X3="${SIM_4X3:-0}"
LANGS="${LANGS:-}"
RUN_ROUND="${RUN_ROUND:-round1}"
LOGIN_TIMEOUT="${LOGIN_TIMEOUT:-180}"
SETTLE_WAIT="${SETTLE_WAIT:-35}"

WM_MODIFIED=0
step() {
  echo "[$(( $(date +%s) - T0 ))s] $1" | tee -a out/steps.txt
}

restore_wm_and_cleanup() {
  rm -f out/raw.log out/trick_local.json 2>/dev/null || true
  if [ "$WM_MODIFIED" -eq 1 ]; then
    adb shell wm size reset >/dev/null 2>&1 || true
    adb shell wm density reset >/dev/null 2>&1 || true
    WM_MODIFIED=0
    step "trap 恢复屏幕分辨率与密度(wm size/density reset)"
  fi
}
trap restore_wm_and_cleanup EXIT INT TERM

# 0. 基础设备信息采集（只读，不触碰其他串口设备）
SERIAL="${ANDROID_SERIAL:-unknown}"
MODEL=$(adb shell getprop ro.product.model 2>/dev/null | tr -d '\r')
RELEASE=$(adb shell getprop ro.build.version.release 2>/dev/null | tr -d '\r')
ORIG_SIZE=$(adb shell wm size 2>/dev/null | tr -d '\r' | tail -1)
ORIG_DENSITY=$(adb shell wm density 2>/dev/null | tr -d '\r' | tail -1)
step "设备就绪: serial=$SERIAL model=$MODEL android=$RELEASE $ORIG_SIZE $ORIG_DENSITY round=$RUN_ROUND"
{
  echo "serial=$SERIAL"
  echo "model=$MODEL"
  echo "release=$RELEASE"
  echo "orig_size=$ORIG_SIZE"
  echo "orig_density=$ORIG_DENSITY"
} > out/device_info.txt

# 1. APK 缓存下载与安装（缓存至 $AWM_CACHE/x3_apks 避免多机重复下载 1.5GB）
INSTALL_OK=1
INSTALL_NOTE="skipped"
if [ "$SKIP_INSTALL" = "0" ] && [ -n "$APK_URL" ]; then
  CACHE_BASE="${AWM_CACHE:-$HOME/.cache/awm}/x3_apks"
  mkdir -p "$CACHE_BASE"
  APK_FILE="$CACHE_BASE/${APK_CACHE_KEY}.apk"
  LOCK_DIR="$CACHE_BASE/.lock_${APK_CACHE_KEY}"

  # 简单原子目录锁，避免同晚并发任务重复拉同一 1.5GB APK
  waited=0
  while ! mkdir "$LOCK_DIR" 2>/dev/null; do
    if [ "$waited" -ge 600 ]; then
      step "WARN: 等待 APK 下载锁超时 600s，清理陈旧锁"
      rmdir "$LOCK_DIR" 2>/dev/null || true
      break
    fi
    sleep 3
    waited=$((waited + 3))
  done

  apk_size=0
  if [ -f "$APK_FILE" ]; then
    apk_size=$(wc -c < "$APK_FILE" | tr -d ' ')
  fi

  if [ "$apk_size" -ge "$MIN_APK_BYTES" ]; then
    step "APK 缓存命中: $APK_FILE (${apk_size} bytes)"
  else
    step "开始下载 APK 到缓存: $APK_FILE"
    TMP_APK="${APK_FILE}.tmp.$$"
    if curl -fsSL --retry 3 --connect-timeout 30 "$APK_URL" -o "$TMP_APK"; then
      dl_size=$(wc -c < "$TMP_APK" | tr -d ' ')
      if [ "$dl_size" -ge "$MIN_APK_BYTES" ]; then
        mv -f "$TMP_APK" "$APK_FILE"
        step "APK 下载完成 (${dl_size} bytes)"
      else
        rm -f "$TMP_APK"
        rmdir "$LOCK_DIR" 2>/dev/null || true
        step "FAIL: 下载的 APK 过小 (${dl_size} bytes < ${MIN_APK_BYTES})，疑似错误页"
        exit 11
      fi
    else
      rm -f "$TMP_APK"
      rmdir "$LOCK_DIR" 2>/dev/null || true
      step "FAIL: curl 下载 APK 失败"
      exit 12
    fi
  fi
  rmdir "$LOCK_DIR" 2>/dev/null || true

  step "开始 adb install -r -d"
  if adb install -r -d "$APK_FILE" > out/install.txt 2>&1; then
    INSTALL_NOTE="installed"
    step "APK 安装成功"
  else
    INSTALL_OK=0
    INSTALL_NOTE="install_failed"
    step "FAIL: adb install 失败，见 out/install.txt"
    cat out/install.txt
    exit 13
  fi
else
  step "跳过装包（SKIP_INSTALL=$SKIP_INSTALL），复用机上已装包"
fi

# 记录包版本
adb shell dumpsys package "$PKG" 2>/dev/null | grep -m2 -E "versionName|versionCode" | tr -d '\r' > out/pkg.txt || true
PKG_VER=$(grep -m1 "versionName=" out/pkg.txt 2>/dev/null | sed 's/.*versionName=//' | tr -d ' \r')

# 2. 写入 trick.json（切换环境并开启 debug）
printf '{"env_name":"%s","enable_debug":true}\n' "$TARGET_ENV" > out/trick_local.json
adb shell mkdir -p "$TRICK_DIR" >/dev/null 2>&1 || true
adb push out/trick_local.json "$TRICK_DIR/trick.json" >/dev/null 2>&1 || true
rm -f out/trick_local.json
adb shell cat "$TRICK_DIR/trick.json" > out/trick.json 2>&1 || true
step "已写入 trick.json: $(tr -d '\r\n' < out/trick.json 2>/dev/null)"

# 3. 亮屏 + 冷启动 + 等待登录
adb shell input keyevent KEYCODE_WAKEUP >/dev/null 2>&1 || true
adb shell wm dismiss-keyguard >/dev/null 2>&1 || true
adb shell am force-stop "$PKG" >/dev/null 2>&1 || true
sleep 1

START_TS=$(date +%s)
step "冷启动 $PKG"
adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1 || true
sleep 8

LOG=""
LOGIN_OK=0
LOGIN_ELAPSED=0
MAX_POLL=$(( LOGIN_TIMEOUT / 3 ))
i=0
while [ "$i" -lt "$MAX_POLL" ]; do
  LOG=$(adb shell ls -t "$LOGDIR" 2>/dev/null | tr -d '\r' | head -1)
  if [ -n "$LOG" ] && adb shell grep -q "CreateLoginReq" "$LOGDIR/$LOG" 2>/dev/null; then
    LOGIN_ELAPSED=$(( $(date +%s) - START_TS ))
    LOGIN_OK=1
    step "检测到 CreateLoginReq (${LOGIN_ELAPSED}s, $LOG)"
    break
  fi
  sleep 3
  i=$((i + 1))
done

if [ "$LOGIN_OK" -eq 0 ]; then
  step "WARN: ${LOGIN_TIMEOUT}s 内未在日志中检测到 CreateLoginReq"
fi

# 4. 等待主界面稳定并截原尺寸图
sleep "$SETTLE_WAIT"
adb exec-out screencap -p > "out/${RUN_ROUND}_01_main.png"
step "截图 out/${RUN_ROUND}_01_main.png"

sleep 5
adb exec-out screencap -p > "out/${RUN_ROUND}_02_after_settle.png"
step "截图 out/${RUN_ROUND}_02_after_settle.png"

# 5. 可选 4:3 分辨率模拟截屏（仅在 SIM_4X3=1 时执行，完后立即恢复并校验）
SIM_4X3_DONE=0
if [ "$SIM_4X3" = "1" ]; then
  step "开始 4:3 分辨率模拟（1200x1600）"
  WM_MODIFIED=1
  adb shell wm size 1200x1600 >/dev/null 2>&1 || true
  sleep 6
  adb exec-out screencap -p > "out/${RUN_ROUND}_03_sim_4x3.png"
  step "截图 out/${RUN_ROUND}_03_sim_4x3.png"
  adb shell wm size reset >/dev/null 2>&1 || true
  adb shell wm density reset >/dev/null 2>&1 || true
  WM_MODIFIED=0
  RESTORED_SIZE=$(adb shell wm size 2>/dev/null | tr -d '\r' | tail -1)
  echo "$RESTORED_SIZE" > out/display_restored.txt
  SIM_4X3_DONE=1
  step "已恢复屏幕分辨率: $RESTORED_SIZE"
fi

# 6. 多语请求记录（非 root 真机无法直接改私有 PlayerPrefs XML，如实记账不伪造）
if [ -n "$LANGS" ]; then
  SYS_LOCALE=$(adb shell getprop persist.sys.locale 2>/dev/null | tr -d '\r')
  {
    echo "requested_langs=$LANGS"
    echo "device_sys_locale=$SYS_LOCALE"
    echo "status=pending_client_hook"
    echo "note=非 root 真机无法直接改 /data/data/$PKG/shared_prefs 私有 PlayerPrefs；需客户端在 trick.json 支持 force_lang 或按机型提供设置页切语坐标。"
  } > out/langs_status.txt
  step "记录多语探测状态: requested=$LANGS locale=$SYS_LOCALE"
fi

# 7. 拉取游戏日志并严格脱敏 JWT / refresh_token / access_token（原文立刻删除）
PLAYER_ID=""
SERVER_ID=""
ERROR_COUNT=0
MANIFEST_LINE=""

if [ -n "$LOG" ]; then
  adb pull "$LOGDIR/$LOG" out/raw.log >/dev/null 2>&1 || true
fi

if [ -f out/raw.log ]; then
  sed -E \
    -e 's/eyJ[A-Za-z0-9_.-]{20,}/<JWT>/g' \
    -e 's/("jwt"[[:space:]]*:[[:space:]]*")[^"]*"/\1<REDACTED>"/g' \
    -e 's/("refresh_?[tT]oken"[[:space:]]*:[[:space:]]*")[^"]*"/\1<REDACTED>"/g' \
    -e 's/("access_?[tT]oken"[[:space:]]*:[[:space:]]*")[^"]*"/\1<REDACTED>"/g' \
    -e 's/("token"[[:space:]]*:[[:space:]]*")[^"]{12,}"/\1<REDACTED>"/g' \
    -e 's/(Authorization:[[:space:]]*Bearer[[:space:]]+)[^[:space:]"'"'"']+/\1<REDACTED>/g' \
    out/raw.log > out/game.log
  rm -f out/raw.log

  # 反向安全门禁：绝不允许任何 JWT 残留在 out/game.log
  if grep -Eq 'eyJ[A-Za-z0-9_.-]{20,}' out/game.log 2>/dev/null; then
    rm -f out/game.log
    step "SECURITY_FAIL: 脱敏复检发现残留 JWT，已销毁日志并中止"
    exit 99
  fi

  LOGIN_LINE=$(grep -m1 "CreateLoginReq" out/game.log 2>/dev/null | tr -d '\r' || true)
  PLAYER_ID=$(echo "$LOGIN_LINE" | sed -nE 's/.*playerId:[[:space:]]*([0-9]+).*/\1/p')
  SERVER_ID=$(echo "$LOGIN_LINE" | sed -nE 's/.*serverId:[[:space:]]*([0-9]+).*/\1/p')
  MANIFEST_LINE=$(grep -m1 -E "Pull remote bundle manifest|manifest from cache succeed" out/game.log 2>/dev/null | tr -d '\r' || true)
  ERROR_COUNT=$(grep -Ec "Exception|NullReferenceException|\[Error\]|\[ERR\]" out/game.log 2>/dev/null || echo 0)

  {
    echo "=== KEY LINES ==="
    grep -E "manifest/main/|ConnectServer: serverId|CreateLoginReq|UIQuarantine|Quarantine|FTE" out/game.log 2>/dev/null | head -20
    echo "=== ERRORS (first 20) ==="
    grep -E "Exception|NullReferenceException|\[Error\]|\[ERR\]" out/game.log 2>/dev/null | head -20
  } > out/summary.txt
else
  step "WARN: 未拉到 game.log（LOG=$LOG）"
fi

TOTAL_ELAPSED=$(( $(date +%s) - T0 ))
# 8. 输出结构化元信息（供本机编排器解析）
cat > out/meta.json <<EOF
{
  "serial": "$SERIAL",
  "model": "$MODEL",
  "release": "$RELEASE",
  "orig_size": "$ORIG_SIZE",
  "pkg_version": "$PKG_VER",
  "target_env": "$TARGET_ENV",
  "target_server": "$TARGET_SERVER",
  "run_round": "$RUN_ROUND",
  "install_ok": $INSTALL_OK,
  "install_note": "$INSTALL_NOTE",
  "login_ok": $LOGIN_OK,
  "player_id": "$PLAYER_ID",
  "server_id": "$SERVER_ID",
  "login_elapsed_sec": $LOGIN_ELAPSED,
  "total_elapsed_sec": $TOTAL_ELAPSED,
  "sim_4x3_done": $SIM_4X3_DONE,
  "error_lines_count": $ERROR_COUNT,
  "jwt_redacted": true
}
EOF

step "完成: playerId=${PLAYER_ID:-none} serverId=${SERVER_ID:-none} login_ok=$LOGIN_OK total=${TOTAL_ELAPSED}s"

if [ "$LOGIN_OK" -eq 1 ] && [ "$SERVER_ID" = "$TARGET_SERVER" ]; then
  exit 0
fi
if [ "$LOGIN_OK" -eq 1 ]; then
  exit 0
fi
exit 21
