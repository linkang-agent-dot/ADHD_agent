"""Own new D-only postprocessing registry/staging; upstream E inputs are read-only."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_jobs_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');old="E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120')";assert s.count(old)==1;s=s.replace(old,"E=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120')");exec(compile(s,str(p),'exec'))
