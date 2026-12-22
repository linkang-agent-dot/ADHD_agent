"""Private fail-closed Visibility Night source-branch host. Original prefab state, no world-state assertion."""
import hashlib,json,shutil
from datetime import datetime
from pathlib import Path
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');P=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/UnityProjectNexgenR3');Q=E/'UnityProjectVisibilityR1'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert P.is_dir() and not Q.exists() and shutil.disk_usage('D:/').free>=5*2**30 and shutil.disk_usage(E).free>=8*2**30
audit=read(E/'来源证据/Night20_原序列化字段.json');assert len(audit['records'])==20
for row in audit['records']:
    for s in row['scripts']:
        t=s['original_tree'];assert t['type']==0 and not t['inAnim']['m_PathID'] and not t['inSprite']['m_PathID'] and not t['inLight']['m_PathID'] and not t['inAmbientIntensity'] and not t['inBloom']
for name in ['Assets','Packages','ProjectSettings']:shutil.copytree(P/name,Q/name)
for name in ['caches','wrapper']:
    if (P/'.gradle'/name).is_dir():shutil.copytree(P/'.gradle'/name,Q/'.gradle'/name,ignore=shutil.ignore_patterns('*.lock','*.tmp'))
for name in ['outputs','Temp']:(Q/name).mkdir(exist_ok=True)
night='''using System;
using UnityEngine;
// Original ARM64: Refresh72c3fcc, OnEnable72c4208, UnLoadSprite72c44cc,
// OnDisable72c4690; Show/Hide type0 direct SetActive after CorrectElementType.
// Restricted to the audited Visibility roots; all other types/asset requests fail closed.
// Does not recreate ModuleRefer/world day-night, patches, or original resource localization.
public class NightElement : MonoBehaviour {
 public static bool IsRuntimeLoad;
 public static string UnsupportedBranch;
 public static int EnableCalls,DisableCalls,RefreshCalls,UnloadCalls,AssetRequestCalls;
 public int type;
 // The original AnimationShaderColorControl reference is serialized NULL on all330.
 // Object transports that null PPtr only; any nonnull value is rejected, never executed.
 public UnityEngine.Object inAnim;
 public SpriteRenderer inSprite;public Light inLight;public bool inAmbientIntensity,inBloom;
 public float hideDuration=4,showDuration=2;public Color light,night;
 public float intensityLight=2,intensityNight=1,ambientIntensityLight=.8f,ambientIntensityNight=.5f,bloomAmountLight=1,bloomAmountNight=1.5f;
 public Vector3 sunAngleLight,sunAngleNight;public SpriteRenderer SpriteRenderer;public string SpriteName;
 MaterialPropertyBlock _mpb;bool _isEnable;
 public bool SourceIsEnabled {get{return _isEnable;}}
 public void ValidateVisibility(){if(type!=0||inAnim!=null||inSprite!=null||inLight!=null||inAmbientIntensity||inBloom)Reject("Unsupported original Night type/reference");}
 static void Reject(string reason){UnsupportedBranch=reason;throw new NotSupportedException(reason);}
 public void CorrectElementType(){ValidateVisibility();}
 public void Show(bool direct=false){CorrectElementType();gameObject.SetActive(true);}
 public void Hide(bool direct=false){CorrectElementType();gameObject.SetActive(false);}
 public void Refresh(){RefreshCalls++;if(SpriteRenderer==null){SpriteRenderer=GetComponent<SpriteRenderer>();if(SpriteRenderer!=null&&SpriteRenderer.sprite!=null)SpriteName=SpriteRenderer.sprite.name;}}
 public void ClearSp(){if(SpriteRenderer!=null)SpriteRenderer.sprite=null;}
 void OnEnable(){
  _isEnable=true;EnableCalls++;ValidateVisibility();if(!IsRuntimeLoad)return;
  Refresh();
  // This explicitly configured neutral high-detail host uses the original non-low-level
  // branch. Low-level world rendering and runtime flag origin are NOT asserted.
  if(SpriteRenderer!=null&&Application.isPlaying&&!String.IsNullOrEmpty(SpriteName)&&(SpriteRenderer.sprite==null||SpriteRenderer.sprite.name!=SpriteName)){
   AssetRequestCalls++;Reject("Original Night AssetManager.LoadAsset required, mapping not restored: "+SpriteName);
  }
 }
 void OnDisable(){_isEnable=false;DisableCalls++;if(IsRuntimeLoad&&Application.isPlaying)UnLoadSprite();}
 void UnLoadSprite(){
  UnloadCalls++;if(SpriteRenderer!=null){SpriteRenderer.sprite=null;if(_mpb==null)_mpb=new MaterialPropertyBlock();SpriteRenderer.GetPropertyBlock(_mpb);_mpb.SetTexture("_MainTex",Texture2D.blackTexture);SpriteRenderer.SetPropertyBlock(_mpb);}
  // AssetHandle is never acquired: every request above is rejected before capture.
 }
}
'''
(Q/'Assets/NightElement.cs').write_text(night,encoding='utf-8')
p=Q/'Assets/Preview/SsNativePlayer.cs';code=p.read_text(encoding='utf-8')
def change(old,new):
    global code
    assert code.count(old)==1,(old,code.count(old));code=code.replace(old,new)
change('public bool capture,pixelFit;','public bool capture,pixelFit,nightRuntimeLoad;public string previewScope;')
change('public int loaded,particles,animators,sprites,missingScripts,frames;','public int loaded,particles,animators,sprites,missingScripts,frames,nightCount,nightActive,nightEnableCalls,nightRefreshCalls,nightUnloadCalls,nightAssetRequestCalls;public bool nightRuntimeLoad;public string nightScope;')
anchor='    Time.captureFramerate=cfg.fps;CreateActor();'
change(anchor,'''    if(cfg.previewScope!="original_prefab_state_no_world_override")throw new Exception("Explicit original-prefab preview scope required");
    if(!new string[]{'''+','.join('"'+r['id']+'"' for r in audit['records'])+'''} .Contains(cfg.skinId))throw new Exception("Unclaimed Night root");
    NightElement.IsRuntimeLoad=cfg.nightRuntimeLoad;ev.nightRuntimeLoad=cfg.nightRuntimeLoad;ev.nightScope="Original prefab activation unchanged; original high-detail Visibility lifecycle branches only. No MapDayAndNightUtils invocation, world day/night equivalence, low-quality world state or hotfix assertion; unresolved AssetManager request fails capture.";
'''+anchor)
old='   foreach(var s in scripts)if(s.GetType().Assembly.GetName().Name!="Kingsgroup.NexgenDragonFramework.Runtime"||(s.GetType().FullName!="NexgenDragon.ParticleVisualEffect"&&s.GetType().FullName!="NexgenDragon.SimpleVisualEffect"))throw new Exception("Unrestored original script: "+s.GetType().FullName);'
change(old,'   foreach(var s in scripts)if(s.GetType()!=typeof(NightElement)||s.GetType().Assembly.GetName().Name!="Assembly-CSharp")throw new Exception("Unrestored original script: "+s.GetType().FullName);foreach(var n in actor.GetComponentsInChildren<NightElement>(true))n.ValidateVisibility();')
change('  void CheckMaterials(){foreach','  void CheckMaterials(){if(!String.IsNullOrEmpty(NightElement.UnsupportedBranch)||NightElement.AssetRequestCalls!=0)throw new Exception("Unrestored Night runtime branch: "+NightElement.UnsupportedBranch);foreach')
change('  void Save(){File.WriteAllText','  void Save(){if(actor!=null){var nights=actor.GetComponentsInChildren<NightElement>(true);ev.nightCount=nights.Length;ev.nightActive=nights.Count(n=>n.gameObject.activeInHierarchy&&n.enabled);ev.nightEnableCalls=NightElement.EnableCalls;ev.nightRefreshCalls=NightElement.RefreshCalls;ev.nightUnloadCalls=NightElement.UnloadCalls;ev.nightAssetRequestCalls=NightElement.AssetRequestCalls;}File.WriteAllText')
p.write_text(code,encoding='utf-8')
p=Q/'Assets/Editor/SsNativeBuild.cs';s=p.read_text(encoding='utf-8');assert s.count(str(P))==1;s=s.replace(str(P),str(Q)).replace('com.tap4fun.ssoriginal','com.tap4fun.ssvisibility01a1f6a7');p.write_text(s,encoding='utf-8')
launcher=(P.parent/'build_ss_nexgen_r3.ps1').read_text(encoding='utf-8-sig');assert str(P) in launcher;launcher=launcher.replace(str(P),str(Q)).replace("E:\\CompetitorRender\\SSBack_01a1f32a_20261120\\","E:\\CompetitorRender\\SS_01a1f6a7_20261120\\")
launcher=launcher.replace('$process = Start-Process -FilePath $unityExe -ArgumentList $arguments -WindowStyle Hidden -PassThru -Wait','$process = Start-Process -FilePath $unityExe -ArgumentList $arguments -WindowStyle Hidden -PassThru\n    $process.WaitForExit()\n    $process.Refresh()')
(E/'build_ss_visibility_r1.ps1').write_text(launcher,encoding='utf-8-sig')
(Q/'outputs/android-prepared.json').write_text(json.dumps({'runtime_version':'visibility_source_branch_R1','project':str(Q),'asset_free':True,'package':'com.tap4fun.ssvisibility01a1f6a7'},ensure_ascii=False,indent=2),encoding='utf-8')
proof={'at':datetime.now().astimezone().isoformat(),'project':str(Q),'parent_read_only':str(P),'source_fields_audit':str(E/'来源证据/Night20_原序列化字段.json'),'source_fields_audit_sha256':sha(E/'来源证据/Night20_原序列化字段.json'),'not_original_full_Night_assembly':True,'supported':'Only audited type0 Visibility, original Refresh and high-detail OnEnable/OnDisable/UnLoadSprite, no acquired AssetHandle; exact-original-prefab activation. Every asset request, unsupported field/type fails capture. Full world day/night/quality/localization/patch state not asserted.','source_files':{str(p.relative_to(Q)):sha(p) for p in (Q/'Assets').rglob('*') if p.is_file() and p.suffix in ('.cs','.asmdef','.xml')},'ready':False}
(Q/'outputs/semantic-source.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'project':str(Q),'launcher':str(E/'build_ss_visibility_r1.ps1'),'ready':False},ensure_ascii=False))
