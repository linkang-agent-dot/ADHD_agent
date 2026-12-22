"""Two remaining type0 retained roots; the short Christmas root is already captured separately."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_stage_night3_rest_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');changes={'ss_back_night3_rest_r6':'ss_back_night2_long_r6',"ids=['29200835','29200688','29200026']":"ids=['29200835','29200688']",'Remaining three exact roots retain full source intervals42/60/13.6667s':'Remaining two exact roots retain full source intervals42/60s','three retained original Visibility roots, full original source intervals':'two retained original Visibility roots, full original source intervals','Night3_R6_剩余完整区间计划.json':'Night2_R6_长根完整区间计划.json'}
for old,new in changes.items():assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
