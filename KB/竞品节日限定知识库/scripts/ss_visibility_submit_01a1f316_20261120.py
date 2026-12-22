"""Validate a frozen exact private host input, then apply shared fresh-device, disk and ownership gates."""
import hashlib,json,sys
from pathlib import Path
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();name=sys.argv[sys.argv.index('--input')+1];S=(E/'原生输入'/name).resolve();assert S.is_relative_to((E/'原生输入').resolve());identity=read(S/'input.json');f=Path(identity['frozen_host_manifest']).resolve();assert f.is_relative_to((E/'宿主源码').resolve());frozen=read(f);assert identity['sha256']==sha(S/'SsOriginalCapture.apk')==frozen['APK_SHA256'];assert set(identity['ids'])<=set(frozen['claimed_ids']) and 1<=len(identity['ids'])<=20
for file,h in identity['runtime_source_files'].items():assert sha(S/file)==h
p=Path(__file__).with_name('ss_bulk_submit_native_01a1f316_20261120.py');s=p.read_text(encoding='utf-8-sig');old='cbe070a9fffe3656899748fe2fb5441e7a6b3ff1485ff02cfaeed5dd5100572a';assert s.count(old)==1;s=s.replace(old,identity['sha256']);exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
