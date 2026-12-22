"""Read manager lifecycle and exact shared singleton getter before choosing source branch."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_native_methods_01a1f32a_20261120.py')
s=p.read_text(encoding='utf-8');start=s.index('selected=');end=s.index(';dis=Cs',start)
s=s[:start]+"selected=[m for m in methods if m['type']=='FXQualityManager' or m['va'] in (0x9ea0fb0,0x9ea13a8) or m['type']=='NexgenObject' and 'NexgenObject()' in m['signature']]"+s[end:]
s=s.replace('Night与排序_原ARM64.txt','FXQualityManager_构造补证_原ARM64.txt').replace('Night与排序_原调用链.json','FXQualityManager_构造补证_原调用链.json')
exec(compile(s,str(p),'exec'))
