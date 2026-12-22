"""Read original default event receiver lifecycle; no placeholder runtime implementation."""
from pathlib import Path
import json
p=Path(__file__).with_name('ss_back_native_methods_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');start=s.index('selected=');end=s.index(';dis=Cs',start)
s=s[:start]+"selected=[m for m in methods if m['type'] in ('GameEventReceiver','PlaySoundHelper','SkinEvtAnimBinder')]"+s[end:]
s=s.replace('Night与排序_原ARM64.txt','世界事件_原ARM64.txt').replace('Night与排序_原调用链.json','世界事件_原调用链.json')
exec(compile(s,str(p),'exec'))
proof=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/原脚本证据/世界事件_原调用链.json')
records=json.loads(proof.read_text(encoding='utf-8'))['records']
print(json.dumps([r for r in records if any(v in r['signature'] for v in ('Awake(','LateUpdate(','OnDisable(','OnDestroy(','GameEventReceiver()','CreateGameAnimator('))],ensure_ascii=False))
