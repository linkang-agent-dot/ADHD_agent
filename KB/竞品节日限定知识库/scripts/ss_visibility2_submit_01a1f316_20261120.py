"""Fresh idle device gate for the exact frozen own V9 two-root input."""
import hashlib,json,sys
from pathlib import Path
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');D=E/'原生输入/ss_visibility2_v9_1250';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
identity=read(D/'input.json');assert identity['ids']==['29200668','29200712']
assert identity['sha256']==sha(D/'SsOriginalCapture.apk')=='78d82144f52770f599c68f020575213243a5aa469e0eace7b26cfd3bf1ecbe3d'
for name,h in identity['runtime_source_files'].items():assert sha(D/name)==h
assert '--input' in sys.argv and sys.argv[sys.argv.index('--input')+1]==D.name
p=Path(__file__).with_name('ss_bulk_submit_native_01a1f316_20261120.py');s=p.read_text(encoding='utf-8-sig');old='cbe070a9fffe3656899748fe2fb5441e7a6b3ff1485ff02cfaeed5dd5100572a';assert s.count(old)==1;s=s.replace(old,identity['sha256']);exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
