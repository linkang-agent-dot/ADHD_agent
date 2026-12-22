#!/bin/bash
# -- 通用范式：往【已有的】Reward 组批量追加行 -----------------------------
# 为什么这么写：reward_def.py:139 强校验「同一 RewardID 组的 col0(seq) 必须连续」，
# 而已有组的 seq 后继号几乎总被相邻组占死 ⇒ 不能把新行接到表尾，
# 必须把【原行的 seq 一起挪进新的连续段】（col0 是纯内部序号，外部表都引 col1，改它安全）。
# 每组占 (1+新增行数) 个连号；落盘后必按 col1 分组校验 max == min+len-1。
# ☠ ExportTable.py 失败时退出码仍是 0，必须看输出尾部有没有 Exception。
# 详见 memory reference_x3_reward_table_rules.md 规则2。
# 本文件是 2026-09-16 挖孔 A 方案（23 组各补钻石+VIP点）的实例，改 DATA 与 --set 即可复用。
# A 方案 v2：Reward 表要求「同一 RewardID 组的 col0(seq) 必须连续」
# 做法：把每组原行的 seq 挪进新的连续三连号段，再补钻石行、VIP行
set -e
SK="C:/Users/linkang/.claude/skills/x3-config-export"
R="C:/x3/gdconfig-digsel"
TSV="tsv/Reward__Reward.tsv"
BASE=41003887
DRY="$1"

# 组号 原seq 售价
DATA="85306 41003742 4.99
85311 41003743 0.99
85312 41003744 2.99
85313 41003745 4.99
85314 41003746 9.99
85315 41003747 19.99
85316 41003748 49.99
85317 41003749 99.99
85321 41003750 1.99
85322 41003751 4.99
85323 41003752 9.99
85324 41003753 19.99
85325 41003754 49.99
85326 41003755 99.99
85327 41003841 49.99
85328 41003842 99.99
85329 41003843 99.99
85330 41003844 99.99
85331 41003845 99.99
85332 41003846 99.99
85333 41003847 99.99
85334 41003848 99.99
85335 41003849 99.99"

i=0
while read -r RID OLDSEQ USD; do
  NEW=$((BASE + i*3))
  GEM=$(python -c "print(int(round($USD*500/100)*100))")
  VIP=$(python -c "print(int(round($USD*5)))")
  # 1) 原行 seq 挪到新段起点
  python "$SK/scripts/tsv_edit.py" --repo "$R" set --file "$TSV" --id "$OLDSEQ" --col 0 --old "$OLDSEQ" --new "$NEW" $DRY | tail -1
  # 2) 钻石行
  python "$SK/scripts/tsv_edit.py" --repo "$R" clonerow --file "$TSV" \
    --from 41003882 --new-id "$((NEW+1))" --after "$NEW" \
    --set "1=$RID" --set "3=1002" --set "4=钻石" --set "5=$GEM" \
    --set "11=A方案补：对齐福箱/弹弹乐锚点礼包结构（钻石=售价x500）" --set "14=2" $DRY | tail -1
  # 3) VIP 行
  python "$SK/scripts/tsv_edit.py" --repo "$R" clonerow --file "$TSV" \
    --from 41003882 --new-id "$((NEW+2))" --after "$((NEW+1))" \
    --set "1=$RID" --set "3=2022" --set "4=100 VIP点数" --set "5=$VIP" \
    --set "11=A方案补：对齐福箱/弹弹乐锚点礼包结构（VIP点=售价x5）" --set "14=3" $DRY | tail -1
  echo "  组 $RID: seq $OLDSEQ -> $NEW/$((NEW+1))/$((NEW+2))  +钻石$GEM +VIP$VIP"
  i=$((i+1))
done <<< "$DATA"
echo "完成 $i 组，seq 段 $BASE - $((BASE + i*3 - 1))"
