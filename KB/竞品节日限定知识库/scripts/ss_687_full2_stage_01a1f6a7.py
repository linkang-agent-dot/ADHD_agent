"""Extend data-only zero-geometry contract to all audited original zero-size trail slots; same R2 APK."""
import hashlib,json,shutil
from pathlib import Path
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');S=E/'原生输入/ss_one_29200687_full';D=E/'原生输入/ss_one_29200687_full2';assert not D.exists();read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();proof=E/'来源证据/29200687_全部原空槽核验.json';p=read(proof);assert len(p['source_eligible_slots'])==3
shutil.copytree(S,D,copy_function=shutil.copyfile,ignore=shutil.ignore_patterns('original-bundles'));(D/'original-bundles').mkdir()
for f in (S/'original-bundles').glob('*.unity3d'):__import__('os').link(f,D/'original-bundles'/f.name)
for kind in ['diagnostic','cycle']:
 f=D/'requests'/('29200687-'+kind+'.json');cfg=read(f);cfg['originalZeroSizeBillboardSlots']=p['source_eligible_slots'];f.write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
identity=read(D/'input.json');identity.update(originalZeroSizeBillboardSlots=p['source_eligible_slots'],additional_exact_source_null_slot_audit=str(proof),additional_exact_source_null_slot_audit_sha256=sha(proof),parent_failed_input=str(S),parent_failed_input_sha256=sha(S/'input.json'),APK_unchanged=True,additional_source_contract_only=True,ready=False);assert sha(D/'SsOriginalCapture.apk')==identity['sha256'];(D/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');print('STAGED full22.2s3originalzero-size trail instances; remaining nonzero-size null slots still reject if live; no asset/material/Shader change.')
