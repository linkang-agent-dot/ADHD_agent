"""Freeze the source-confirmed zero-capacity music case and a native Animator regression case."""
import hashlib,json,os,shutil
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/D主城特效_20261120/01a1f788';E=Path('E:/CompetitorRender/DCityFX_01a1f788_20261120');Q=E/'UnityProjectR1'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
host=read(A/'host_preparation_R3.json');O=Path(host['output']);assert read(O/'build-result.json')=={'result':'Succeeded','errors':0} and read(O/'android-process-result.json')['exitCode']==0
assert all(sha(Q/p)==s for p,s in host['source_files'].items())
F=O/'frozen_source';assert not F.exists();F.mkdir()
for p in host['source_files']:
    dst=F/p;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(Q/p,dst)
apk=O/'LwCityOriginal.apk';digest=sha(apk);canonical=E/'native_immutable_objects'/digest
assert not canonical.exists();shutil.copyfile(apk,canonical)
P=E/'native_inputs/R7-40005';T=E/'native_inputs/R10-40005';assert not T.exists();T.mkdir()
for p in P.rglob('*'):
    q=T/p.relative_to(P)
    if p.is_dir():q.mkdir(exist_ok=True)
    elif p.parent.name!='requests' and p.name not in ['input.json','batch.json','LwCityOriginal.apk']:os.link(p,q)
os.link(canonical,T/'LwCityOriginal.apk')
for sid in ['40005','40003']:
    for label in ['diagnostic','cycle']:
        cfg=read(E/'native_inputs'/('R7-'+sid)/'requests'/(sid+'-'+label+'.json'))
        if sid=='40005':cfg['originalZeroCapacityParticles']=[host['source_zero_capacity_particle']]
        (T/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
(T/'input.json').write_text(json.dumps(dict(package='com.tap4fun.dcityfx01a1f788',revision='R10-40005',native_runtime_revision='R3',sha256=digest),indent=2),encoding='utf-8')
(T/'batch.json').write_text(json.dumps(dict(runs=[dict(id='40005',name='炫光舞台'),dict(id='40003',name='奇趣彩蛋R3回归不计新增')],configuration_count=2,appearance_count=1,mode='source_confirmed_zero_capacity_with_animator_regression'),ensure_ascii=False,indent=2),encoding='utf-8')
proof=dict(input=str(T),native_runtime_revision='R3',APK_sha256=digest,source_files=host['source_files'],frozen_source=str(F),source_assets_modified=False,regression_id='40003',production_id='40005',qualified=False,ready_for_gallery=False)
(O/'immutable_build_manifest.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');(A/'stage_R10-40005.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(proof,ensure_ascii=False))
