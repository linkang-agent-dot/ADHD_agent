#!/usr/bin/env bash
# 黑五 W2/W3 开活动（leader 6d 11-18 拍板）。服 3080 / Center 65 / 测试号 32693，统一 10080 分钟。
# 已开不动：106031（挖孔跨服榜）、150501（团购）。
T=C:/ADHD_agent/KB/方法论/tools/x3_gm.py
U=32693; M=10080
export PYTHONIOENCODING=utf-8

single() { for a in "$@"; do python $T --sid 3080 --wait 8 "!gm @$U GMAddServerActivityByCfgId $a $M"; done; }

case "$1" in
open)
  # W2 挖孔段
  single 108502 102278 101845 101048
  # 航海 P3（与 P4 同 BaseActvID 102803 互斥，先开 P3）
  single 102817 102277
  single 103016 103740 103741 103745 106150
  # W3 老虎机段（103791 跨服走 Center；子活动 103792~103795）
  python $T --csid 65 --wait 10 "!gm GMDeployAsArkByCfgId 103791 $M 3080"
  single 103792 103793 103794 103795
  single 103017 101412 105609 106151 106152
  # 全程
  single 106911 106113 100657 106153
  ;;
items)  # 常用道具 + 跳引导：钻石1002 / 打捞铲8501001 / 星璃老虎机币3791001 / 初级券1278 / 高级券1279
  python $T --sid 3080 --wait 15 "!gm @$U GMSkipAllGuide" "!gm @$U GMAddItem 1002 1000000" "!gm @$U GMAddItem 8501001 300" "!gm @$U GMAddItem 3791001 300" "!gm @$U GMAddItem 1278 20" "!gm @$U GMAddItem 1279 20" ;;
switch_p4)   # 航海 P3 -> P4
  python $T --sid 3080 --wait 8 "!gm @$U GMRemoveServerActivityByCfgId 102817" "!gm @$U GMRemoveServerActivityByCfgId 102277"
  single 102818 102276 ;;
switch_p3)   # 航海 P4 -> P3
  python $T --sid 3080 --wait 8 "!gm @$U GMRemoveServerActivityByCfgId 102818" "!gm @$U GMRemoveServerActivityByCfgId 102276"
  single 102817 102277 ;;
switch_coupon2)  # 折扣券 第1期 103745 -> 第2期 103746（同券回收冲突，只在用户要看时跑）
  python $T --sid 3080 --wait 8 "!gm @$U GMRemoveServerActivityByCfgId 103745"
  single 103746 ;;
status)
  for a in 108502 102278 106031 101845 101048 102817 102277 102818 102276 103016 103740 103741 103745 103746 150501 106150 103791 103792 103793 103794 103795 103017 101412 105609 106151 106152 106911 106113 100657 106153; do
    python $T --sid 3080 --wait 3 "!gm @$U GMPrintServerActivityByCfgId $a" | grep -E "cfgId|id:"; done ;;
*) echo "usage: $0 open|items|switch_p4|switch_p3|switch_coupon2|status" ;;
esac
