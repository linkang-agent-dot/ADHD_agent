#!/bin/bash
# 挖孔专属累充：9 档 ActvTask + 9 个 Reward 组（30% 累计返利）
set -e
SK="C:/Users/linkang/.claude/skills/x3-config-export"
R="C:/x3/gdconfig-digsel"
DRY="$1"

# Order Count(积分) 美元 铲数 TaskID RewardID seq
DATA="9 50 5 10 850231 850260 41003956
8 150 15 15 850232 850261 41003957
7 500 50 50 850233 850262 41003958
6 1000 100 75 850234 850263 41003959
5 2000 200 150 850235 850264 41003960
4 5000 500 450 850236 850265 41003961
3 10000 1000 750 850237 850266 41003962
2 15000 1500 750 850238 850267 41003963
1 20000 2000 750 850239 850268 41003964"

PREV_TASK=850223      # ActvTask 里挖孔段末行
PREV_RW=41003955      # Reward 里挖孔段末行 seq
while read -r ORDER COUNT USD NUM TASKID RWID SEQ; do
  # 1) Reward 组：1 行，能量铲 x NUM
  python "$SK/scripts/tsv_edit.py" --repo "$R" clonerow --file tsv/Reward__Reward.tsv \
    --from 41003882 --new-id "$SEQ" --after "$PREV_RW" \
    --set "1=$RWID" --set "3=8501001" --set "4=能量铲" --set "5=$NUM" \
    --set "11=挖孔累充 \$$USD 档返利（30% 口径）" --set "14=1" $DRY | tail -1
  PREV_RW=$SEQ
  # 2) ActvTask：TaskType=902 活动累充
  python "$SK/scripts/tsv_edit.py" --repo "$R" clonerow --file tsv/ActvTask__ActvTask.tsv \
    --from 850211 --new-id "$TASKID" --after "$PREV_TASK" \
    --set "1=挖孔累充 \$$USD（积分$COUNT）→ 能量铲x$NUM" --set "2=8503" --set "4=$COUNT" \
    --set "5=8503" --set "8=$RWID" --set "10=$ORDER" $DRY | tail -1
  PREV_TASK=$TASKID
  echo "  \$$USD (积分$COUNT) → 能量铲x$NUM  [Task $TASKID / Reward $RWID]"
done <<< "$DATA"
echo "完成 9 档"
