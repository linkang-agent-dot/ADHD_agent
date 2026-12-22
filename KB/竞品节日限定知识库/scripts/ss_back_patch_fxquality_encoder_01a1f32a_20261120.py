"""Require actual R10 FX counters/default-manager scope and describe it on each candidate."""
import json,shutil,hashlib
from pathlib import Path
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');I=E/'导出输入/ss_back_encode_own_fxquality7_r10_mac';p=I/'encode.py'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert read(I/'source_job.json')['job']=='20261120-065024-07db54'
s=p.read_text(encoding='utf-8')
old="assert probe['phase']=='done' and probe['missingScripts']==0 and probe['graphics']=='OpenGLES3' and probe['colorSpace']=='Gamma'"
assert s.count(old)==1
s=s.replace(old,old+"\n  assert probe['hostScreenSleepTimeout']==-1 and probe['fxManagerInitialized'] is False and probe['fxManualPlay']==0 and len(probe['originalFxQualityStates'])==len(cfg['expectedScripts']),('Original FXQuality runtime scope',probe.get('originalFxQualityStates'))")
old="(dest/'record.json').write_text";assert s.count(old)==1
new="""record.update(original_FXQuality_runtime_evidence={k:probe[k] for k in ['fxManagerInitialized','fxAwake','fxEnable','fxAutoPlay','fxManualPlay','originalFxQualityStates','hostScreenSleepTimeout']},original_FXQuality_source_evidence=read(Path('original_fxquality_source_proof.json')),host_environment={'screen_sleep_timeout':-1,'scope':'Own tool active period only; no persistent Android setting'},host_version_note='Frozen input revision R10/APK fcc748b0...; inherited semantic variant label still reads R9, actual runtime_revision and source hashes identify R10. No frozen native input was rewritten.')
  record['display_note']+='；原FXQuality未初始化管理器的原自动分支预览·非游戏地图画质状态'
  (dest/'record.json').write_text"""
s=s.replace(old,new)
compile(s,str(p),'exec');p.write_text(s,encoding='utf-8')
proofs=[E/'原脚本证据/FXQuality7原字段.json',E/'原脚本证据/FXQuality_原调用链.json',E/'原脚本证据/FXQualityManager_原调用链.json',E/'原脚本证据/FXQualityManager_构造补证_原调用链.json',E/'原脚本证据/FXQualityManager_构造补证_原ARM64.txt']
(I/'original_fxquality_source_proof.json').write_text(json.dumps(dict(source_native_job='20261120-065024-07db54',evidence=[dict(path=str(p),sha256=sha(p)) for p in proofs],scope='Exact source default resource-host path: original OnEnable automatically invokes Play(2); original manager getter/constructor does not Initialize. No SettingModule value or manual Play is invented. Prefab/LOD/PS/Animator bytes unchanged; not full game map quality equivalence.'),ensure_ascii=False,indent=2),encoding='utf-8')
print(I)
