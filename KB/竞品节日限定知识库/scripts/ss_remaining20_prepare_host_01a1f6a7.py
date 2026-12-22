"""Private source-faithful null-reference Visibility/Sorting variant for remaining20; no autoplay."""
import hashlib,json,shutil
from datetime import datetime
from pathlib import Path
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');P=E/'UnityProjectVisibilityR1';Q=E/'UnityProjectRemainingR3';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not Q.exists() and shutil.disk_usage('D:/').free>=5*2**30 and shutil.disk_usage(E).free>3*2**30
audit=read(E/'来源证据/前窗20_原字段复核.json');assert len(audit['records'])==20
for r in audit['records']:
 for c in r['scripts']:
  t=c['source_fields'];assert c['class'] in ['NightElement','RendererSortingLayerModifier']
  if c['class']=='NightElement':assert t['type'] in [0,2147483647] and all(not t[k]['m_PathID'] for k in ['inAnim','inSprite','inLight']) and not t['inAmbientIntensity'] and not t['inBloom']
  else:assert t['m_SortingLayerName']=='BuildingLightCustom'
for name in ['Assets','Packages','ProjectSettings']:shutil.copytree(P/name,Q/name)
for name in ['caches','wrapper']:
 if (P/'.gradle'/name).is_dir():shutil.copytree(P/'.gradle'/name,Q/'.gradle'/name,ignore=shutil.ignore_patterns('*.lock','*.tmp'))
for name in ['outputs','Temp']:(Q/name).mkdir(exist_ok=True)
p=Q/'Assets/NightElement.cs';s=p.read_text(encoding='utf-8');s=s.replace('public static int EnableCalls','public static int CorrectTypeCalls;public static int EnableCalls');old='if(type!=0||inAnim!=null';assert s.count(old)==1;s=s.replace(old,'if((type!=0&&type!=int.MaxValue)||inAnim!=null');old='public void CorrectElementType(){ValidateVisibility();}';new='public static void CorrectElementType(NightElement element){element.ValidateVisibility();CorrectTypeCalls++;if((uint)element.type>=6u)element.type=0;}';assert s.count(old)==1;s=s.replace(old,new).replace('CorrectElementType();gameObject','CorrectElementType(this);gameObject');p.write_text(s,encoding='utf-8')
sorter=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/UnityProjectNightR6/Assets/Plugins/RendererSortingLayerModifier.cs');assert sorter.is_file();(Q/'Assets/Plugins').mkdir(exist_ok=True);shutil.copyfile(sorter,Q/'Assets/Plugins/RendererSortingLayerModifier.cs')
p=Q/'Assets/Preview/SsNativePlayer.cs';s=p.read_text(encoding='utf-8')
def change(old,new):
 global s
 assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
oldids=read(E/'来源证据/Night20_原序列化字段.json')['records'];old=','.join('"'+r['id']+'"' for r in oldids);new=','.join('"'+r['id']+'"' for r in audit['records']);change(old,new)
change('Application.runInBackground=true;','Application.runInBackground=true;Screen.sleepTimeout=SleepTimeout.NeverSleep;')
old='foreach(var s in scripts)if(s.GetType()!=typeof(NightElement)||s.GetType().Assembly.GetName().Name!="Assembly-CSharp")throw new Exception("Unrestored original script: "+s.GetType().FullName);'
new='foreach(var s in scripts)if(!((s.GetType()==typeof(NightElement)&&s.GetType().Assembly.GetName().Name=="Assembly-CSharp")||(s.GetType().FullName=="NexgenDragon.RendererSortingLayerModifier"&&s.GetType().Assembly.GetName().Name=="Assembly-CSharp-firstpass")))throw new Exception("Unrestored original script: "+s.GetType().FullName);'
change(old,new);change('public int loaded,particles','public int nightCorrectTypeCalls,screenSleepTimeout;public int loaded,particles');change('ev.nightCount=nights.Length;','ev.nightCorrectTypeCalls=NightElement.CorrectTypeCalls;ev.screenSleepTimeout=Screen.sleepTimeout;ev.nightCount=nights.Length;');p.write_text(s,encoding='utf-8')
p=Q/'Assets/Editor/SsNativeBuild.cs';s=p.read_text(encoding='utf-8');assert s.count(str(P))==1;s=s.replace(str(P),str(Q)).replace('com.tap4fun.ssvisibility01a1f6a7','com.tap4fun.ssremainingr301a1f6a7');p.write_text(s,encoding='utf-8')
s=(E/'build_ss_visibility_r1.ps1').read_text(encoding='utf-8-sig');assert str(P) in s;(E/'build_ss_remaining_r3.ps1').write_text(s.replace(str(P),str(Q)),encoding='utf-8-sig')
semantic={'at':datetime.now().astimezone().isoformat(),'project':str(Q),'source_parent':str(P),'package':'com.tap4fun.ssremainingr301a1f6a7','ids':[r['id'] for r in audit['records']],'scope':'Original prefab activation/serialized type retained; original null-reference Visibility semantics, CorrectElementType only inside original Show/Hide, never startup. RuntimeLoad=true/high detail explicit preview parameters, unresolved requests fail. Source original sorting Start→InitOnce→sortingLayerName, constructor serialization proven nonempty. No full world/patch equivalence.','original_auto_play_added':False,'original_prefab_activation_unchanged':True,'night_runtime_auto_correct_added':False,'screen_sleep_policy':'Screen.sleepTimeout NeverSleep for private app lifetime, no persistent Android settings changed','peer_sorter_source':str(sorter),'peer_sorter_source_sha256':sha(sorter),'source_files':{str(p.relative_to(Q)):sha(p) for p in (Q/'Assets').rglob('*') if p.is_file() and p.suffix in ['.cs','.asmdef','.xml']},'ready':False}
(Q/'outputs/semantic-source.json').write_text(json.dumps(semantic,ensure_ascii=False,indent=2),encoding='utf-8');(Q/'outputs/android-prepared.json').write_text(json.dumps({'runtime_version':'remaining20_R3','project':str(Q),'package':semantic['package'],'asset_free':True},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'project':str(Q),'package':semantic['package'],'remaining_ids':semantic['ids'],'source_ready_not_built':True},ensure_ascii=False))
