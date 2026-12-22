#!/bin/bash
# 挖孔连锁链 859：加 8 个免费档（相邻免费 = 前一付费档的 25%，对齐大富翁 463）
set -e
SK="C:/Users/linkang/.claude/skills/x3-config-export"
R="C:/x3/gdconfig-digsel"
DRY="$1"

# PackID RewardID seq 铲数 说明
DATA="208551 850270 41003966 2 起手免费档
208552 850271 41003967 2 跟在0.99档后
208553 850272 41003968 5 跟在2.99档后
208554 850273 41003969 8 跟在4.99档后
208555 850274 41003970 13 跟在9.99档后
208556 850275 41003971 25 跟在19.99档后
208557 850276 41003972 63 跟在49.99档后
208558 850277 41003973 150 跟在99.99档后"

PREV_RW=41003965   # Reward 挖孔段当前末行 seq
PREV_PK=208533     # Pack 挖孔段末行
while read -r PID RWID SEQ NUM NOTE; do
  # Reward 组：能量铲 x NUM
  python "$SK/scripts/tsv_edit.py" --repo "$R" clonerow --file tsv/Reward__Reward.tsv \
    --from 41003882 --new-id "$SEQ" --after "$PREV_RW" \
    --set "1=$RWID" --set "3=8501001" --set "4=能量铲" --set "5=$NUM" \
    --set "11=挖孔连锁链免费档（$NOTE，25%口径）" --set "14=1" $DRY | tail -1
  PREV_RW=$SEQ
  # Pack：免费档 = clone 付费档 208501 但清空 Price/列5，Content 指新组
  python "$SK/scripts/tsv_edit.py" --repo "$R" clonerow --file tsv/Pack__Pack.tsv \
    --from 208501 --new-id "$PID" --after "$PREV_PK" \
    --set "2=挖孔海底探秘-连锁免费档（$NOTE）" --set "6=" --set "7=" --set "13=$RWID" --set "20=1" \
    --set "35=能量铲补给礼包" $DRY | tail -1
  PREV_PK=$PID
  echo "  免费档 $PID → 能量铲x$NUM  ($NOTE)"
done <<< "$DATA"
echo "完成 8 个免费档"
