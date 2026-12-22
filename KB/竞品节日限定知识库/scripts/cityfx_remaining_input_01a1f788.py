"""One R2 job for the eight LW cases still lacking native frames, avoiding repeated device installs."""
import hashlib,json,os
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/D主城特效_20261120/01a1f788';E=Path('E:/CompetitorRender/DCityFX_01a1f788_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ids=['40001','40002','40003','40005','40010','40011','40012','40013'];sources=[E/'native_inputs'/('R7-'+sid if sid in ids[:4] else 'R5-'+sid) for sid in ids]
out=E/'native_inputs/R9-40001';assert not out.exists();out.mkdir();base=sources[0];basecfg=read(base/'requests/40001-cycle.json');identity=read(base/'input.json');assert identity['native_runtime_revision']=='R2'
for p in base.rglob('*'):
    q=out/p.relative_to(base)
    if p.is_dir():q.mkdir(exist_ok=True)
    elif p.parent.name!='requests' and p.name not in ['batch.json','input.json']:os.link(p,q)
runs=[]
for sid,p in zip(ids,sources):
    cfg=read(p/'requests'/(sid+'-cycle.json'));assert cfg['bundles']==basecfg['bundles']
    for f in (p/'requests').glob('*.json'):os.link(f,out/'requests'/f.name)
    runs+=read(p/'batch.json')['runs']
(out/'batch.json').write_text(json.dumps(dict(runs=runs,mode='original_source_cycles',configuration_count=len(runs),appearance_count=len(runs)),ensure_ascii=False,indent=2),encoding='utf-8')
(out/'input.json').write_text(json.dumps(dict(identity,revision='R9-40001'),indent=2),encoding='utf-8')
proof=dict(input=str(out),ids=ids,native_runtime_revision='R2',APK_sha256=sha(out/'LwCityOriginal.apk'),source_inputs=[str(p) for p in sources],original_requests_unchanged=True,timeline_branch_unchanged_from_R1=True,source_assets_modified=False,qualified=False,ready_for_gallery=False)
(A/'R9-40001_batch_source.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(proof,ensure_ascii=False))
