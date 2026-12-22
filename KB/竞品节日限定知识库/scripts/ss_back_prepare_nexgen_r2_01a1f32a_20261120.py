"""Create isolated R2: bounded180s capture and material validation only when PS main geometry exists."""
import hashlib,json,shutil
from pathlib import Path
from datetime import datetime
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');P=E/'UnityProjectNexgenR1';Q=E/'UnityProjectNexgenR2';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert not Q.exists();assert shutil.disk_usage('D:/').free>=5*2**30 and shutil.disk_usage(E).free>=8*2**30
for name in ['Assets','Packages','ProjectSettings','Library']:shutil.copytree(P/name,Q/name,ignore=shutil.ignore_patterns('*.lock','*.tmp'))
for name in ['caches','wrapper']:
 if (P/'.gradle'/name).is_dir():shutil.copytree(P/'.gradle'/name,Q/'.gradle'/name,ignore=shutil.ignore_patterns('*.lock','*.tmp'))
for name in ['outputs','Temp']:(Q/name).mkdir(exist_ok=True)
player=Q/'Assets/Preview/SsNativePlayer.cs';code=player.read_text(encoding='utf-8');assert code.count('cfg.seconds>60')==1;code=code.replace('cfg.seconds>60','cfg.seconds>180')
anchor='public List<string> loadErrors=new List<string>();';assert code.count(anchor)==1;code=code.replace(anchor,anchor+'public List<string> zeroParticleOriginalMaterialSlots=new List<string>();')
anchor='if(psr!=null&&psr.renderMode==ParticleSystemRenderMode.None)continue;';assert code.count(anchor)==1;replacement='''if(psr!=null&&(psr.renderMode==ParticleSystemRenderMode.None||psr.GetComponent<ParticleSystem>().particleCount==0)){
 if(psr.renderMode!=ParticleSystemRenderMode.None&&psr.GetComponent<ParticleSystem>().particleCount==0&&r.sharedMaterials.Any(m=>m==null||m.shader==null||!m.shader.isSupported||m.shader.name=="Hidden/InternalErrorShader")){
  string note=PathOf(r.transform)+" | original main material retained; zero live particles at each accepted frame check";if(!ev.zeroParticleOriginalMaterialSlots.Contains(note))ev.zeroParticleOriginalMaterialSlots.Add(note);
 }
 continue;
}''';code=code.replace(anchor,replacement)
anchor='try{foreach(var r in actor.GetComponentsInChildren<Renderer>(true))';assert code.count(anchor)==1;code=code.replace(anchor,'try{CheckMaterials();foreach(var r in actor.GetComponentsInChildren<Renderer>(true))')
anchor='"Missing/unsupported original material at "+PathOf(r.transform)';assert code.count(anchor)==1;code=code.replace(anchor,'"Missing/unsupported active-geometry original material at "+PathOf(r.transform)+" | renderer="+r.GetType().Name+" | material="+(m==null?"<original-null>":m.name)+" | shader="+(m==null||m.shader==null?"<null>":m.shader.name)')
player.write_text(code,encoding='utf-8');build=Q/'Assets/Editor/SsNativeBuild.cs';code=build.read_text(encoding='utf-8');assert code.count(str(P))==1;build.write_text(code.replace(str(P),str(Q)),encoding='utf-8')
launcher=(E/'build_ss_nexgen_r1.ps1').read_text(encoding='utf-8-sig');assert str(P) in launcher;(E/'build_ss_nexgen_r2.ps1').write_text(launcher.replace(str(P),str(Q)),encoding='utf-8-sig')
semantic=read(P/'outputs/semantic-source.json');semantic.update(at=datetime.now().astimezone().isoformat(),parent_typed_R1_input=str(E/'原生输入/ss_back_nexgen7_r1/input.json'),parent_typed_R1_input_sha256=sha(E/'原生输入/ss_back_nexgen7_r1/input.json'),changes_from_R1=['Only request upper bound60→180s; preserve original finite121s source, no shortening or speed change.','Retain original empty/unsupported main PS material when particleCount==0 (no main particle geometry); original trail material validation remains unconditional when trails enabled.','Check materials during original-motion bounds preflight and every captured frame; any invalid material on live particles still fails. No renderer/component/resource edits or replacements.'],source_null_slot_evidence=str(E/'原材质诊断/29201063.json'),source_null_slot_evidence_sha256=sha(E/'原材质诊断/29201063.json'),source_files={str(p.relative_to(Q)):sha(p) for p in (Q/'Assets').rglob('*') if p.is_file() and p.suffix in ('.cs','.asmdef','.xml')})
(Q/'outputs/semantic-source.json').write_text(json.dumps(semantic,ensure_ascii=False,indent=2),encoding='utf-8');(Q/'outputs/android-prepared.json').write_text(json.dumps({'runtime_version':'ss_nexgen_r2','project':str(Q),'asset_free':True,'APK_installed':False,'capture_started':False,'source_semantics':str(Q/'outputs/semantic-source.json')},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'project':str(Q),'launcher':str(E/'build_ss_nexgen_r2.ps1'),'original_resources_changed':False,'original_components_removed':False},ensure_ascii=False))
