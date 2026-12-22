#!/bin/bash
# 全链重跑（顺序有依赖：compute.py 会重写 gt.json，其余脚本往里追加）
D="$(cd "$(dirname "$0")" && pwd)"; S="${1:-$D/_tmp}"; mkdir -p "$S"
git -C /c/x3-project show origin/master:gdconfig/tsv/Pack__Pack.tsv > "$S/pack.tsv"
git -C /c/x3-project show origin/master:gdconfig/tsv/Reward__Reward.tsv > "$S/rw.tsv"
cd /c/ADHD_agent/skills/x3-festival-monitor || exit 1
export PYTHONIOENCODING=utf-8
for f in compute compute_base compute_other compute_common compute_packinfo compute_part compute_window compute_scan compute_daily compute_boxoverlap compute_gacha_runs; do
  echo "== $f"; python "$D/$f.py" "$D" > "$S/$f.log" 2>&1 || { echo "FAIL $f"; tail -3 "$S/$f.log"; exit 1; }
done
python "$D/compute_treasure.py" "$D" "$S" > "$S/compute_treasure.log" 2>&1 || { echo "FAIL treasure"; exit 1; }
python "$D/compute_trend.py" "$D" > "$S/compute_trend.log" 2>&1 || { echo "FAIL trend"; exit 1; }
python "$D/compute_uplift.py" "$D" > "$S/compute_uplift.log" 2>&1 || { echo "FAIL uplift"; exit 1; }
(cd /c/ADHD_agent/skills/x3-festival-monitor && python "$D/compute_uplift_cat.py" "$D" > "$S/compute_uplift_cat.log" 2>&1) || { echo "FAIL uplift_cat"; exit 1; }
(cd /c/ADHD_agent/skills/x3-festival-monitor && python "$D/compute_segments.py" "$D" '[["05-01~05-28","2026-05-01","2026-05-28","未核"],["夏日恋语 05-29~06-11","2026-05-29","2026-06-11","节日"],["间隙 06-12~06-25","2026-06-12","2026-06-25","无节日"],["世界杯+深海 06-26~07-19","2026-06-26","2026-07-19","节日"],["间隙 07-20~07-30","2026-07-20","2026-07-30","无节日"],["马戏 07-31~08-13","2026-07-31","2026-08-13","节日"],["间隙 08-14~09-03","2026-08-14","2026-09-03","无节日"],["周年 09-04~10-04","2026-09-04","2026-10-04","节日"]]' > "$S/compute_segments.log" 2>&1 && python "$D/compute_panel.py" "$D" > "$S/compute_panel.log" 2>&1) || { echo "FAIL panel"; exit 1; }
(cd /c/ADHD_agent/skills/x3-festival-monitor && python "$D/compute_arpu.py" "$D" > "$S/compute_arpu.log" 2>&1 && python "$D/compute_payer_arpu.py" "$D" > "$S/compute_payer_arpu.log" 2>&1 && python "$D/compute_arpc_trend.py" "$D" > "$S/compute_arpc_trend.log" 2>&1 && python "$D/compute_arpc_final.py" "$D" > "$S/compute_arpc_final.log" 2>&1 && python "$D/compute_crowd2w.py" "$D" > "$S/compute_crowd2w.log" 2>&1) || { echo "FAIL arpu"; exit 1; }
python "$D/compute_its.py" "$D" > "$S/compute_its.log" 2>&1 || { echo "FAIL its"; exit 1; }
cd "$D" && python gen.py && python audit.py
