"""Group already-frozen per-case requests while keeping their bundles, original APK and requests immutable."""
import argparse,hashlib,json,os
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/D主城特效_20261120/01a1f788';E=Path('E:/CompetitorRender/DCityFX_01a1f788_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--ids',nargs='+',required=True);ap.add_argument('--from-revision',type=int,required=True);ap.add_argument('--revision',type=int,required=True);args=ap.parse_args()
sources=[E/'native_inputs'/('R'+str(args.from_revision)+'-'+sid) for sid in args.ids];out=E/'native_inputs'/('R'+str(args.revision)+'-'+args.ids[0]);assert not out.exists();out.mkdir()
first=sources[0];basecfg=read(first/'requests'/(args.ids[0]+'-cycle.json'));baseid=read(first/'input.json');runs=[]
for p in first.rglob('*'):
    q=out/p.relative_to(first)
    if p.is_dir():q.mkdir(exist_ok=True)
    elif p.parent.name!='requests' and p.name not in ['batch.json','input.json']:os.link(p,q)
for sid,source in zip(args.ids,sources):
    cfg=read(source/'requests'/(sid+'-cycle.json'));assert cfg['bundles']==basecfg['bundles'] and read(source/'input.json')['sha256']==baseid['sha256']
    for p in (source/'requests').glob('*.json'):os.link(p,out/'requests'/p.name)
    run=read(source/'batch.json')['runs'];assert len(run)==1 and run[0]['id']==sid;runs+=run
runtime=baseid.get('native_runtime_revision','R1')
(out/'batch.json').write_text(json.dumps(dict(runs=runs,mode='source_cycles' if runtime=='R2' else 'timeline',configuration_count=len(runs),appearance_count=len(runs)),ensure_ascii=False,indent=2),encoding='utf-8')
(out/'input.json').write_text(json.dumps(dict(baseid,revision=out.name),indent=2),encoding='utf-8')
proof=dict(input=str(out),ids=args.ids,native_runtime_revision=runtime,APK_sha256=sha(out/'LwCityOriginal.apk'),source_inputs=[str(p) for p in sources],requests_unchanged=True,bundles_unchanged=True,qualified=False,ready_for_gallery=False)
(A/(out.name+'_batch_source.json')).write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(proof,ensure_ascii=False))
