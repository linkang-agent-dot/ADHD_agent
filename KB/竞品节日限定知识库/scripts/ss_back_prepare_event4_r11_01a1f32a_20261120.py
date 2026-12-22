"""Upgrade only the private render host; frozen R10 inputs remain unchanged."""
import json,hashlib,shutil
from datetime import datetime
from pathlib import Path
S=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');P=E/'UnityProjectNightR6';B=E/'冻结宿主_R10_before_event_R11'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not B.exists();B.mkdir();shutil.copytree(P/'Assets',B/'Assets')
shutil.copytree(P/'outputs',B/'outputs')
shutil.copyfile(S/'ss_back_game_event_original_01a1f32a.cs',P/'Assets/GameEventReceiver.cs')
f=P/'Assets/Preview/SsNativePlayer.cs';s=f.read_text(encoding='utf-8')
changes={
 'public bool fxManagerInitialized;':'public string eventScope="Original event-free Mecanim resource default: constructor cache, empty VFX Update, original default LateUpdate; no GameSkill or external trigger; not full game actor equivalence";public int eventAwake,eventUpdate,eventLate,eventMecanimConstruct,eventMecanimLate,eventRejected;public string[] originalEventStates;public bool fxManagerInitialized;',
 'if(!wrapper&&!sorting&&!night&&!fx)':'bool gameEvent=t.Assembly.GetName().Name=="Assembly-CSharp"&&t.FullName=="GameEventReceiver";if(gameEvent)((GameEventReceiver)s).ValidateAuditedDefault();if(!wrapper&&!sorting&&!night&&!fx&&!gameEvent)',
 'void CheckMaterials(){':'void CheckMaterials(){if(GameEventReceiver.UnsupportedBranch!=null||GameEventReceiver.RejectedCalls!=0)throw new Exception("Unrestored original receiver branch: "+GameEventReceiver.UnsupportedBranch);if(actor!=null)foreach(var receiver in actor.GetComponentsInChildren<GameEventReceiver>(true))receiver.ValidateAuditedDefault();',
 'void Save(){':'void Save(){ev.eventAwake=GameEventReceiver.AwakeCalls;ev.eventUpdate=GameEventReceiver.UpdateCalls;ev.eventLate=GameEventReceiver.LateUpdateCalls;ev.eventMecanimConstruct=GameEventReceiver.MecanimConstructCalls;ev.eventMecanimLate=GameEventReceiver.MecanimLateUpdateCalls;ev.eventRejected=GameEventReceiver.RejectedCalls;if(actor!=null)ev.originalEventStates=actor.GetComponentsInChildren<GameEventReceiver>(true).Select(r=>PathOf(r.transform)+" | "+r.OriginalState()).ToArray();'
}
for a,b in changes.items():assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
f.write_text(s,encoding='utf-8')
evidence=[E/'原脚本证据'/n for n in ['世界事件_原调用链.json','世界事件_原ARM64.txt','Mecanim默认构造LateUpdate_原ARM64.txt','GameEventReceiver_原构造常量.json','世界事件原字段.json']]+[E/'GameEvent4/精确引用片段事件与绑定审计.json']
semantic={'at':datetime.now().astimezone().isoformat(),'variant':'R11_original_event_free_Mecanim_default','runtime_revision':'R11','ids':['29201038','29201247','29201455','29201658'],'parent_R10_backup':str(B),'parent_R10_APK_sha256':sha(B/'outputs/SsOriginalCapture.apk'),'scope':'Original default methods only. Original _type0 and same-object Animator; exact reachable clips events0/MonoBindings0. Non-null GameSkill, nonempty original VFX handles, optional helpers or fade/color triggers fail. No manual Play or empty MonoBehaviour; original resource bytes unchanged.','method_evidence':{str(p):sha(p) for p in evidence},'source_files':{str(p.relative_to(P)):sha(p) for p in (P/'Assets').rglob('*') if p.is_file() and p.suffix in ('.cs','.xml','.asmdef')}}
(P/'outputs/semantic-source.json').write_text(json.dumps(semantic,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'backup':str(B),'revision':'R11','source_files':len(semantic['source_files']),'media_qualification':False},ensure_ascii=False))
