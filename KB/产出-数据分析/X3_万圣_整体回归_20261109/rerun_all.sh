#!/bin/bash
# 全链重跑（顺序有依赖：compute.py 重写 gt.json，其余脚本往里追加；arpc/crowd/arpu 读周年整体回归 gt.json 做对照）
D="$(cd "$(dirname "$0")" && pwd)"; S="${1:-$D/_tmp}"; mkdir -p "$S"
cd /c/ADHD_agent/skills/x3-festival-monitor || exit 1
export PYTHONIOENCODING=utf-8
for f in compute compute_scan compute_anniv_mono compute_arpc_final compute_crowd2w compute_arpu compute_part compute_window compute_line_r compute_gradient compute_preorder compute_hero_roi; do
  echo "== $f"; python "$D/$f.py" "$D" > "$S/$f.log" 2>&1 || { echo "FAIL $f"; tail -3 "$S/$f.log"; exit 1; }
done
cd "$D" && python gen.py && python audit.py
