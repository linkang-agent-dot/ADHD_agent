"""Read original FXQuality native methods and remaining source audit shape; no source mutations."""
import json,sys
from pathlib import Path
S=Path(__file__).resolve().parent
p=S/'ss_back_native_methods_01a1f32a_20261120.py'
s=p.read_text(encoding='utf-8')
start=s.index('selected=');end=s.index(';dis=Cs',start)
s=s[:start]+"selected=[m for m in methods if m['type'] in ('FXQualityPlayer','GFXLevel')]"+s[end:]
s=s.replace('Night与排序_原ARM64.txt','FXQuality_原ARM64.txt').replace('Night与排序_原调用链.json','FXQuality_原调用链.json')
exec(compile(s,str(p),'exec'))
D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
a=json.loads((D/'后半原prefab动态审计.json').read_text(encoding='utf-8-sig'))
print('AUDIT_SHAPE',type(a).__name__,list(a)[:12] if isinstance(a,dict) else len(a))
rows=a.get('records',[]) if isinstance(a,dict) else a
r=next(r for r in rows if r['id']=='29200920')
print('FX920_AUDIT',json.dumps(r,ensure_ascii=False)[:8500])
