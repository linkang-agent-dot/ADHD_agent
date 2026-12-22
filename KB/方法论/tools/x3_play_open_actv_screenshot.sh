#!/usr/bin/env bash
# x3_play_open_actv_screenshot.sh <ActvOnline cfgId> [输出png]  —— Unity Play 态：按配置 id 找活动实例 → 开活动界面 → 截图
# 前提：Unity 已进 Play 并登录（eval Logic.G.PlayerID > 0）。只做「读 + 开窗 + 截图」，禁止改组件状态（会挂编辑器，见 memory 情形 F）。
# 同 cfg 多个实例时逐个开，哪个开出目标界面用哪个（老实例可能已结束）。
set -e
CFG=${1:?cfgId}; OUT=${2:-"$PWD/actv_${CFG}_$(date +%H%M%S).png"}
cd /c/x3-project/client
C="../.claude/skills/DebugUtils/scripts/client.py"
ids=$(python -X utf8 $C invoke-chain --type Logic.G --steps "Player:get" "GetMeta:call:activity" "GetActivityIdsByCfgID:call:$CFG" | tr -d ' \n' | grep -o '"result":\[[0-9,]*\]' | grep -o '[0-9]\+')
[ -z "$ids" ] && { echo "cfg $CFG 没有在跑的活动实例"; exit 2; }
for id in $ids; do
  echo "open activityId=$id"
  python -X utf8 $C invoke --type UI.UIHelper --member OpenActivityPanel --kind call --args $id false --arg-types System.Int64 System.Boolean >/dev/null
  for i in $(seq 1 14); do python -X utf8 $C eval --code "1+1" >/dev/null 2>&1; done   # 等 prefab 异步加载（禁 sleep，用空 eval 占帧）
  python -X utf8 $C invoke --type UnityEngine.ScreenCapture --member CaptureScreenshot --kind call --args "$OUT" --arg-types System.String >/dev/null
  n=0; until [ -f "$OUT" ] || [ $n -ge 20 ]; do python -X utf8 $C eval --code "1+1" >/dev/null 2>&1; n=$((n+1)); done
  [ -f "$OUT" ] && { echo "saved $OUT"; break; }
done
