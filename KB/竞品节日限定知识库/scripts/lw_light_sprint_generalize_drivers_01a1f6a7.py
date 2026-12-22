"""Make batch roots explicit through inherited environment; does not touch frozen inputs or worker encoder."""
from pathlib import Path
R=Path(__file__).resolve().parent
for name in ['pump','collect_logs','encode','encode_pump']:
 p=R/('lw_light_sprint_'+name+'_01a1f6a7.py');s=p.read_text(encoding='utf-8-sig');old="E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120/冲刺准备_第一10')"
 if old not in s:assert 'LW_LIGHT_BATCH_ROOT' in s;continue
 assert s.count(old)==1;s=s.replace('from pathlib import Path','from pathlib import Path\nimport os').replace(old,"E=Path(os.environ.get('LW_LIGHT_BATCH_ROOT','E:/CompetitorRender/LWLight_01a1f6a7_20261120/冲刺准备_第一10'))");compile(s,str(p),'exec');p.write_text(s,encoding='utf-8');print('BATCH_ROOT_ENABLED',p.name)
