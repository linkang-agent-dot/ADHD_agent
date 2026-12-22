from pathlib import Path
R=Path(__file__).resolve().parents[1];src=R/'tools/record_slot_final_regression_20261109.py';s=src.read_text(encoding='utf-8')
s=s.replace('X3RecDrafts_20261109_slot_final','X3RecDrafts_20261109_slot_font_final').replace('最终_','字号终验_').replace('最终回归_','字号终验回归_').replace('05_最终源码复核与界面回归','06_卡册字号修复后全页回归')
out=R/'tools/record_slot_font_final_regression_20261109.py';compile(s,str(out),'exec');out.write_text(s,encoding='utf-8');print(out,flush=True)
