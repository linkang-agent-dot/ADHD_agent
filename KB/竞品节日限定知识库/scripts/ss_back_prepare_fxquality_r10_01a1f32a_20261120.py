"""Extend own R9 private host with source-scoped FXQuality; keep R9 build/source immutable."""
import json,shutil,hashlib
from pathlib import Path
from datetime import datetime
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');Q=E/'UnityProjectNightR6';S=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
backup=E/'冻结宿主_R9_before_fxquality_R10';assert not backup.exists()
backup.mkdir();shutil.copytree(Q/'Assets',backup/'Assets');shutil.copytree(Q/'outputs',backup/'outputs')
rows=read(E/'原脚本证据/FXQuality7原字段.json')['records'];assert len({r['id'] for r in rows})==7
for r in rows:
 t=r['tree'];assert not t['deltaTimeDeleteObjects'] and t['deltaTimeDelete']==0 and not t['IsCustomLod']
 for k in ('LODHigh','LODMedium','LODLow'):assert isinstance(t[k]['pss'],list) and isinstance(t[k]['res'],list)
src=S/'ss_back_fxquality_original_01a1f32a.cs';dest=Q/'Assets/FXQualityPlayer.cs';assert not dest.exists();shutil.copyfile(src,dest)
p=Q/'Assets/Preview/SsNativePlayer.cs';code=p.read_text(encoding='utf-8')
old='public int hostScreenSleepTimeout;';assert code.count(old)==1
code=code.replace(old,'public bool fxManagerInitialized;public string[] originalFxQualityStates;public int fxAwake,fxEnable,fxAutoPlay,fxManualPlay;public int hostScreenSleepTimeout;')
old='if(!wrapper&&!sorting&&!night)';assert code.count(old)==1
code=code.replace(old,'bool fx=t.Assembly.GetName().Name=="Assembly-CSharp"&&t.FullName=="NexgenDragon.FXQualityPlayer";if(fx)((NexgenDragon.FXQualityPlayer)s).ValidateAuditedFields();if(!wrapper&&!sorting&&!night&&!fx)')
old='void CheckMaterials(){';assert code.count(old)==1
code=code.replace(old,'void CheckMaterials(){if(NexgenDragon.FXQualityPlayer.UnsupportedBranch!=null||NexgenDragon.FXQualityPlayer.ManagerInitialized||NexgenDragon.FXQualityPlayer.ManualPlayCalls!=0)throw new Exception("Unrestored original FX quality/game setting branch: "+NexgenDragon.FXQualityPlayer.UnsupportedBranch);')
old='void Save(){';assert code.count(old)==1
code=code.replace(old,'void Save(){ev.fxManagerInitialized=NexgenDragon.FXQualityPlayer.ManagerInitialized;ev.fxAwake=NexgenDragon.FXQualityPlayer.AwakeCalls;ev.fxEnable=NexgenDragon.FXQualityPlayer.EnableCalls;ev.fxAutoPlay=NexgenDragon.FXQualityPlayer.AutomaticPlayCalls;ev.fxManualPlay=NexgenDragon.FXQualityPlayer.ManualPlayCalls;if(actor!=null)ev.originalFxQualityStates=actor.GetComponentsInChildren<NexgenDragon.FXQualityPlayer>(true).Select(f=>PathOf(f.transform)+" | "+f.OriginalState()).ToArray();')
p.write_text(code,encoding='utf-8')
out=Q/'outputs';meta=read(out/'semantic-source.json')
at=datetime.now().astimezone().isoformat()
proof=[dict(path=str(p),sha256=sha(p)) for p in [E/'原脚本证据/FXQuality_原ARM64.txt',E/'原脚本证据/FXQuality_原调用链.json',E/'原脚本证据/FXQualityManager_原ARM64.txt',E/'原脚本证据/FXQualityManager_原调用链.json',E/'原脚本证据/FXQuality7原字段.json']]
meta.update(at=at,runtime_revision='R10 original FXQuality neutral uninitialized-manager branch',parent_frozen_R9=str(backup),original_fxquality_evidence=proof,fxquality_source_host=dict(path=str(dest),sha256=sha(dest)),preview_player_source=dict(path=str(p),sha256=sha(p)),fx_scope='Exact original Awake/OnEnable/Play(2)/LOD arrays and GFXLevel play/stop; manager ctor stays uninitialized as original standalone resource host. Not a game SettingModule quality/map equivalent. Any Settings-dependent Play() call or initialized-manager path hard fails; original prefab enabled/active flags preserved; no manually enabled component or new animation.')
meta['source_files']={str(f.relative_to(Q)):sha(f) for f in (Q/'Assets').rglob('*') if f.is_file() and f.suffix in ('.cs','.asmdef','.xml')}
meta['changes']='R10 adds source-scoped original FXQuality lifecycle and authored LOD arrays; preserves R9 default prefab Night/PS/Animator fields. No host-triggered Play, source asset edit or invented setting-module value. Any unsupported source game-setting branch hard fails.'
(out/'semantic-source.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
(E/'R10_FXQuality准备.json').write_text(json.dumps(dict(at=at,backup=str(backup),source=proof,compiled=False,qualified_count=0),ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(project=str(Q),backup=str(backup),source_sha256=sha(dest),compiled=False),ensure_ascii=False))
