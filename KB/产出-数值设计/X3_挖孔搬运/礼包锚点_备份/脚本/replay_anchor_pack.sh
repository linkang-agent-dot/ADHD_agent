#!/usr/bin/env bash
# 重放：挖孔能量铲直售锚点档（$4.99 x30）四表改动。先在目标仓 dry-run 看命中，再去掉 --dry-run。
REPO="${1:-C:/X3/gdconfig-digpack}"
T="python -X utf8 C:/Users/linkang/.claude/skills/x3-config-export/scripts/tsv_edit.py --repo $REPO"
$T clonerow --file tsv/Reward__Reward.tsv --from 41003598 --new-id 41003742 --set 1=85306 --set 5=30 --set "11=挖孔能量铲直售\$4.99锚点档内容；抄 P2 iap 2011500014（核心破译器x30），相对守恒不估值" --dry-run
$T clonerow --file tsv/Pack__Pack.tsv --from 13017 --new-id 13701 --after 13700 --set "2=挖孔能量铲直售4.99-锚点档" --set 11=8501 --set 13=85306 --set 20=1 --set 27=DK_img_Activity_digkey_icon_shovel --set "35=能量铲补给" --set "38=" --set 39=850 --dry-run
$T clonerow --file tsv/ItemObtain__ItemObtain.tsv --from 776 --new-id 100572 --after 100571 --set "1=礼包-挖孔-能量铲(活动窗内礼包)" --set 3=100572 --set 5=13701 --set "7=能量铲" --dry-run
$T set --file tsv/Item__Item.tsv --id 8501001 --col 10 --old 100522 --new 100572 --dry-run
