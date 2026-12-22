"""Original event-wrapper constructor and per-frame method evidence, no runtime writes."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_native_methods_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');start=s.index('selected=');end=s.index(';dis=Cs',start)
s=s[:start]+"selected=[m for m in methods if m['type']=='GameAnimatorMecanim' and any(k in m['signature'] for k in ('GameAnimatorMecanim(','LateUpdate('))]"+s[end:]
s=s.replace('Night与排序_原ARM64.txt','Mecanim默认构造LateUpdate_原ARM64.txt').replace('Night与排序_原调用链.json','Mecanim默认构造LateUpdate_原调用链.json')
exec(compile(s,str(p),'exec'))
print(Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/原脚本证据/Mecanim默认构造LateUpdate_原ARM64.txt').read_text(encoding='utf-8'))
