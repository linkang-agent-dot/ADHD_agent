"""Combine proven R4 host and frozen restricted original Visibility lifecycle for five audited roots."""
import json,hashlib,shutil
from pathlib import Path
from datetime import datetime
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');P=E/'UnityProjectSortingR4';Q=E/'UnityProjectNightR6';F=Path('E:/CompetitorRender/SS_01a1f6a7_20261120/冻结宿主_VisibilityR1');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert not Q.exists();assert shutil.disk_usage('D:/').free>=5*2**30 and shutil.disk_usage(E).free>=8*2**30
frozen=read(F/'manifest.json');entry=next(r for r in frozen['files'] if r['relative']=='runtime-source/NightElement.cs');assert sha(F/'runtime-source/NightElement.cs')==entry['sha256'];fields=E/'Night保留10/原Night与排序字段审计.json';fr=read(fields);ids={'29200835','29200688','29200026','29200182','29200178'};rows=[r for r in fr['records'] if r['id'] in ids];assert len(rows)==5 and all(r['Night_static_subset_fields_pass'] for r in rows)
for name in ['Assets','Packages','ProjectSettings','Library']:shutil.copytree(P/name,Q/name,ignore=shutil.ignore_patterns('*.lock','*.tmp'))
for name in ['caches','wrapper']:
 if (P/'.gradle'/name).is_dir():shutil.copytree(P/'.gradle'/name,Q/'.gradle'/name,ignore=shutil.ignore_patterns('*.lock','*.tmp'))
for name in ['outputs','Temp']:(Q/name).mkdir(exist_ok=True)
shutil.copyfile(F/'runtime-source/NightElement.cs',Q/'Assets/NightElement.cs')
p=Q/'Assets/Preview/SsNativePlayer.cs';s=p.read_text(encoding='utf-8')
changes={
'dataRoot=NativeDataRoot();':'NightElement.IsRuntimeLoad=true;NightElement.UnsupportedBranch=null;NightElement.EnableCalls=NightElement.DisableCalls=NightElement.RefreshCalls=NightElement.UnloadCalls=NightElement.AssetRequestCalls=0;dataRoot=NativeDataRoot();',
'if(!wrapper&&!sorting)':'bool night=t.Assembly.GetName().Name=="Assembly-CSharp"&&t.FullName=="NightElement";if(night)((NightElement)s).ValidateVisibility();if(!wrapper&&!sorting&&!night)',
'void CheckMaterials(){':'void CheckMaterials(){if(NightElement.UnsupportedBranch!=null||NightElement.AssetRequestCalls!=0)throw new Exception("Unrestored original Night branch / AssetManager request: "+NightElement.UnsupportedBranch);',
'public int loaded,particles,animators,sprites,missingScripts,frames;':'public string nightScope="Original Visibility type0/null fields and original high-detail lifecycle only; original prefab active states retained; no world day/night Show/Hide invocation";public int nightEnable,nightDisable,nightRefresh,nightUnload,nightAssetRequests;public int loaded,particles,animators,sprites,missingScripts,frames;',
'void Save(){':'void Save(){ev.nightEnable=NightElement.EnableCalls;ev.nightDisable=NightElement.DisableCalls;ev.nightRefresh=NightElement.RefreshCalls;ev.nightUnload=NightElement.UnloadCalls;ev.nightAssetRequests=NightElement.AssetRequestCalls;'
}
for old,new in changes.items():assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
p.write_text(s,encoding='utf-8')
p=Q/'Assets/link.xml';s=p.read_text(encoding='utf-8');assert s.count('<linker>')==1;p.write_text(s.replace('<linker>','<linker><assembly fullname="Assembly-CSharp"><type fullname="NightElement" preserve="all"/></assembly>'),encoding='utf-8')
p=Q/'Assets/Editor/SsNativeBuild.cs';s=p.read_text(encoding='utf-8');assert s.count(str(P))==1;p.write_text(s.replace(str(P),str(Q)),encoding='utf-8');s=(E/'build_ss_sorting_r4.ps1').read_text(encoding='utf-8-sig');assert str(P) in s;(E/'build_ss_night_r6.ps1').write_text(s.replace(str(P),str(Q)),encoding='utf-8-sig')
semantic=read(P/'outputs/semantic-source.json');semantic.update(at=datetime.now().astimezone().isoformat(),variant='NightR6_five_type0_retained_roots',ids=sorted(ids),frozen_visibility_manifest=str(F/'manifest.json'),frozen_visibility_manifest_sha256=sha(F/'manifest.json'),original_visibility_source_sha256=entry['sha256'],source_field_audit=str(fields),source_field_audit_sha256=sha(fields),changes_from_R4=['Reuse frozen VisibilityR1 original type0/null branches, Refresh/GetComponent/SpriteName, original high-detail OnEnable and playing OnDisable→Unload. No world Show/Hide calls.','Original Night AssetManager requests or unsupported branch fail capture before delivery; per-frame check and probe counters.','Original source resources, materials, shaders, PS, Animator, active states unchanged; R4 exact sorting layer and Nexgen behavior retained.'],source_files={str(p.relative_to(Q)):sha(p) for p in (Q/'Assets').rglob('*') if p.is_file() and p.suffix in ('.cs','.asmdef','.xml')})
(Q/'outputs/semantic-source.json').write_text(json.dumps(semantic,ensure_ascii=False,indent=2),encoding='utf-8');(Q/'outputs/android-prepared.json').write_text(json.dumps({'runtime_version':'ss_night_r6','project':str(Q),'asset_free':True},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'project':str(Q),'launcher':str(E/'build_ss_night_r6.ps1')},ensure_ascii=False))
