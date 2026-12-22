"""Read exact SS original per-object-light flag method, offline only."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_native_methods_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');a=s.index('selected=[m for m in methods');b=s.index(';dis=Cs',a);s=s[:a]+"selected=[m for m in methods if m['type']=='UniversalRenderPipeline' and 'GetPerObjectLightFlags' in m['signature']]"+s[b:]
s=s.replace("E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/原脚本证据')","E=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/原脚本证据')").replace('Night与排序_原ARM64.txt','逐对象灯光标志_原ARM64.txt').replace('Night与排序_原调用链.json','逐对象灯光标志_原调用链.json');exec(compile(s,str(p),'exec'))
