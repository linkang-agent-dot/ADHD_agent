"""Reuse the mechanical fresh-device gate for the explicitly frozen successful V5 host."""
import json,sys,hashlib
from pathlib import Path
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));f=read(E/'宿主源码/v5_冻结宿主.json');assert f['build_succeeded'] and f['v4_snapshot_unchanged'];index=sys.argv.index('--input');source=E/'原生输入'/sys.argv[index+1];i=read(source/'input.json');assert i['sha256']==f['APK_sha256'] and hashlib.sha256((source/'SsOriginalCapture.apk').read_bytes()).hexdigest()==f['APK_sha256']
for s in i['source_snapshot']:assert hashlib.sha256((source/s['copy']).read_bytes()).hexdigest()==s['sha256']
R=Path(__file__).resolve().parent;p=R/'ss_bulk_submit_native_01a1f316_20261120.py';code=p.read_text(encoding='utf-8-sig');old="assert identity['sha256']=='cbe070a9fffe3656899748fe2fb5441e7a6b3ff1485ff02cfaeed5dd5100572a'";assert code.count(old)==1;code=code.replace(old,"assert identity['sha256']=="+repr(f['APK_sha256']));exec(compile(code,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
