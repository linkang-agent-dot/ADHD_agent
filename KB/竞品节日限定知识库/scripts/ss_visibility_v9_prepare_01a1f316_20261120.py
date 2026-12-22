"""Add bounded original Visibility lifecycle to own asset-free V8 host; frozen inputs untouched."""
import hashlib,json,re,shutil
from datetime import datetime
from pathlib import Path
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');P=E/'UnityProject';R=Path(__file__).resolve().parent
peer=Path('E:/CompetitorRender/SS_01a1f6a7_20261120/UnityProjectVisibilityR1')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert shutil.disk_usage('D:/').free>=5*2**30 and not (P/'Assets/NightElement.cs').exists()
proof=read(peer/'outputs/semantic-source.json')
for name,h in proof['source_files'].items():assert sha(peer/name)==h
original=(peer/'Assets/NightElement.cs').read_bytes();(P/'Assets/NightElement.cs').write_bytes(original)
p=P/'Assets/Preview/SsNativePlayer.cs';s=p.read_text(encoding='utf-8')
changes=[('public bool capture,pixelFit;','public bool capture,pixelFit,nightRuntimeLoad;public string previewScope;public int expectedNight;'),('public int loaded,particles,animators,sprites,missingScripts,frames;','public int loaded,particles,animators,sprites,missingScripts,frames,nightCount,nightActive,nightEnableCalls,nightRefreshCalls,nightUnloadCalls,nightAssetRequestCalls;public bool nightRuntimeLoad;public string nightScope;'),('    Time.captureFramerate=cfg.fps;CreateActor();','''    if(!new string[]{"29200668","29200712"}.Contains(cfg.skinId)||cfg.previewScope!="original_prefab_state_no_world_override"||cfg.expectedNight!=1||!cfg.nightRuntimeLoad)throw new Exception("Unproven Visibility request scope");
    NightElement.IsRuntimeLoad=cfg.nightRuntimeLoad;ev.nightRuntimeLoad=cfg.nightRuntimeLoad;ev.nightScope="Original type0 Visibility high-detail lifecycle, original prefab activation preserved. No world day/night/low-quality/patch equivalence. Every unresolved asset request fails.";
    Time.captureFramerate=cfg.fps;CreateActor();'''),('return all.All(m=>IsOriginalSorter(m)||IsOriginalEffect(m))&&all.Count(IsOriginalSorter)','return all.All(m=>IsOriginalSorter(m)||IsOriginalEffect(m)||m!=null&&m.GetType()==typeof(NightElement))&&all.Count(m=>m!=null&&m.GetType()==typeof(NightElement))==cfg.expectedNight&&all.Count(IsOriginalSorter)'),('  void CheckMaterials(){foreach','  void CheckMaterials(){if(!String.IsNullOrEmpty(NightElement.UnsupportedBranch)||NightElement.AssetRequestCalls!=0)throw new Exception("Unrestored Night branch: "+NightElement.UnsupportedBranch);if(actor!=null)foreach(var n in actor.GetComponentsInChildren<NightElement>(true))n.ValidateVisibility();foreach'),('  void Save(){File.WriteAllText','  void Save(){if(actor!=null){var ns=actor.GetComponentsInChildren<NightElement>(true);ev.nightCount=ns.Length;ev.nightActive=ns.Count(n=>n.gameObject.activeInHierarchy&&n.enabled);ev.nightEnableCalls=NightElement.EnableCalls;ev.nightRefreshCalls=NightElement.RefreshCalls;ev.nightUnloadCalls=NightElement.UnloadCalls;ev.nightAssetRequestCalls=NightElement.AssetRequestCalls;}File.WriteAllText')]
for old,new in changes:assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
p.write_text(s,encoding='utf-8')
p=P/'Assets/Editor/SsNativeBuild.cs';s=p.read_text(encoding='utf-8');assert s.count('outputs/v8/')==2;s=s.replace('outputs/v8/','outputs/v9/').replace('SsOriginalCapture_v8.apk','SsOriginalCapture_v9.apk').replace('"0.8"','"0.9"').replace('bundleVersionCode=9','bundleVersionCode=10');p.write_text(s,encoding='utf-8')
D=P/'outputs/v9';assert not D.exists();D.mkdir()
(D/'android-prepared.json').write_text(json.dumps({'runtime_version':'v9','scope_ids':['29200668','29200712'],'asset_free':True,'ready':False}),encoding='utf-8')
s=(E/'build_ss_host_v8.ps1').read_text(encoding='utf-8-sig');assert "outputs/v8" in s;s=s.replace('outputs/v8','outputs/v9');(E/'build_ss_host_v9.ps1').write_text(s,encoding='utf-8-sig')
files={str(p.relative_to(P)):sha(p) for p in (P/'Assets').rglob('*') if p.is_file() and p.suffix in ('.cs','.asmdef','.xml')}
report={'at':datetime.now().astimezone().isoformat(),'scope_ids':['29200668','29200712'],'parent':'own frozen V8; existing approved APK/media unchanged','peer_semantic_source':str(peer/'outputs/semantic-source.json'),'peer_semantic_SHA256':sha(peer/'outputs/semantic-source.json'),'NightElement_source_SHA256':hashlib.sha256(original).hexdigest(),'peer_NightElement_bytes_unchanged':True,'source_files':files,'original_assets_modified':False,'full_world_equivalence':False,'ready':False}
(D/'semantic-source.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'project':str(P),'launcher':str(E/'build_ss_host_v9.ps1'),'ids':report['scope_ids'],'ready':False},ensure_ascii=False))
