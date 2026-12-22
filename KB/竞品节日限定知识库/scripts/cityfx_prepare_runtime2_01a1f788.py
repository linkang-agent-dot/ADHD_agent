"""Freeze R1 before adding source-proven PS/Animator observation to the owned host; output R2 separately."""
import hashlib,json,shutil
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/D主城特效_20261120/01a1f788';E=Path('E:/CompetitorRender/DCityFX_01a1f788_20261120');Q=E/'UnityProjectR1';F=E/'frozen_runtime_R1'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=read(A/'host_preparation_R1.json');assert not F.exists() and all(sha(Q/p)==s for p,s in old['source_files'].items())
F.mkdir();frozen=[]
for name in old['source_files']:
    dest=F/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(Q/name,dest);frozen.append(dict(relative=name,sha256=sha(dest)))
for name in ['LwCityOriginal.apk','build-result.json','android-process-result.json','android-original-build.log','android-launch-guard.json']:
    shutil.copyfile(Q/'outputs'/name,F/name)
(F/'manifest.json').write_text(json.dumps(dict(native_runtime_revision='R1',source_files=frozen,APK_sha256=sha(F/'LwCityOriginal.apk'),source_build_result=read(F/'build-result.json'),source_process_result=read(F/'android-process-result.json'),never_rebuild_this_APK_path=True),ensure_ascii=False,indent=2),encoding='utf-8')
plans=read(A/'LW非Timeline_原周期方案.json')['records'];anim=next(p for p in plans if p['id']=='40003');graph=anim['controller']['m_Controller'];machine=graph['m_StateMachineArray'][0]['data'];states=machine['m_StateConstantArray']
assert len(graph['m_LayerArray'])==len(graph['m_StateMachineArray'])==len(states)==len(anim['clips'])==1
state=states[0]['data'];assert not state['m_TransitionConstantArray'] and not machine['m_AnyStateTransitionConstantArray'] and state['m_Loop'] and state['m_Speed']==1 and not anim['clips'][0]['events']
assert all(not p.get('unsupported') for p in plans if p['kind']=='particles')
path=Q/'Assets/OriginalPreview/LwCityPlayer.cs';code=path.read_text(encoding='utf-8-sig')
def replace(old,new):
    global code
    assert code.count(old)==1,old[:100]
    code=code.replace(old,new)
replace('public int fps=12,', 'public bool captureParticleCycle,captureAnimatorCycle;public float particleCycleSeconds,primaryParticleSourceDuration,originalAnimatorClipDuration;public int originalAnimatorStateHash;public string originalAnimatorClipName; public int fps=12,')
replace('public string skinId, phase, error,', 'public string sourceCycleKind;public string skinId, phase, error,')
replace('public int index;public double time_seconds,duration_seconds;', 'public int index;public float sourceAnimatorNormalizedTime;public int sourceAnimatorFullPathHash;public double time_seconds,duration_seconds;')
replace('   // Native PS renderer AABBs', '   if(cfg.captureAnimatorCycle)yield return null;\n   // Native PS renderer AABBs')
replace('  double ValidateOriginalTimeline(){', '''  AnimatorStateInfo ValidateOriginalAnimator(){
   var animators=actor.GetComponentsInChildren<Animator>(true);if(animators.Length!=1||cfg.expectedAnimators!=1||cfg.expectedDirectors!=0)throw new Exception("Unreviewed source Animator topology");
   var a=animators[0];var state=a.GetCurrentAnimatorStateInfo(0);var clips=a.GetCurrentAnimatorClipInfo(0);
   if(a.layerCount!=1||clips.Length!=1||clips[0].clip==null||clips[0].clip.name!=cfg.originalAnimatorClipName||state.fullPathHash!=cfg.originalAnimatorStateHash||!state.loop||Mathf.Abs(state.speed-1)>.0001f||Mathf.Abs(state.speedMultiplier-1)>.0001f||Mathf.Abs(clips[0].clip.length-cfg.originalAnimatorClipDuration)>.001f)throw new Exception("Original default Animator state/clip/clock differs from source");return state;
  }
  double ValidateOriginalTimeline(){
   if(cfg.captureParticleCycle){
    if(cfg.captureAnimatorCycle||cfg.expectedAnimators!=0||cfg.expectedDirectors!=0||actor.GetComponentsInChildren<PlayableDirector>(true).Length!=0)throw new Exception("Unreviewed pure particle topology");
    var p=At(cfg.primaryParticlePath).GetComponent<ParticleSystem>();if(p==null||!p.gameObject.activeInHierarchy||!p.main.loop||!p.main.playOnAwake||!p.emission.enabled||Mathf.Abs(p.main.duration-cfg.primaryParticleSourceDuration)>.001f||cfg.particleCycleSeconds<cfg.primaryParticleSourceDuration||cfg.particleCycleSeconds>120)throw new Exception("Original particle interval differs from source");
    ev.sourceCycleKind="original finite-emitter intervals and lifetime upper bounds; continuous emitters unchanged; no strict combined phase-return claim";return cfg.particleCycleSeconds;
   }
   if(cfg.captureAnimatorCycle){ValidateOriginalAnimator();ev.sourceCycleKind="one original single-state default Animator loop";return cfg.originalAnimatorClipDuration;}
   ev.sourceCycleKind="one original native Timeline interval";''')
replace('  void CheckSourceMaterials(){','  void CheckSourceMaterials(){if(cfg.captureAnimatorCycle)ValidateOriginalAnimator();')
replace('file=file};','file=file,sourceAnimatorNormalizedTime=cfg.captureAnimatorCycle?ValidateOriginalAnimator().normalizedTime:0,sourceAnimatorFullPathHash=cfg.captureAnimatorCycle?ValidateOriginalAnimator().fullPathHash:0};')
replace('mode="one_original_timeline_interval_with_native_animation_and_particles"','mode=cfg.captureParticleCycle?"original_finite_emitters_and_lifetime_bounds_with_continuous_emitters":(cfg.captureAnimatorCycle?"one_original_default_animator_cycle":"one_original_timeline_interval_with_native_animation_and_particles")')
path.write_text(code,encoding='utf-8',newline='\n')
build=Q/'Assets/Editor/LwCityBuild.cs';s=build.read_text(encoding='utf-8');assert s.count('outputs/LwCityOriginal.apk')==s.count('outputs/build-result.json')==1
s=s.replace('outputs/LwCityOriginal.apk','outputs/R2/LwCityOriginal.apk').replace('outputs/build-result.json','outputs/R2/build-result.json').replace('0.28.2','0.28.3');build.write_text(s,encoding='utf-8',newline='\n')
output=Q/'outputs/R2';output.mkdir();shutil.copyfile(Q/'outputs/android-prepared.json',output/'android-prepared.json')
launcher=(E/'build_R1.ps1').read_text(encoding='utf-8-sig');assert launcher.count("$previewOut = Join-Path $previewProject 'outputs'")==1
launcher=launcher.replace("$previewOut = Join-Path $previewProject 'outputs'","$previewOut = Join-Path $previewProject 'outputs\\R2'")
(E/'build_R2.ps1').write_text(launcher,encoding='utf-8-sig')
proof=dict(native_runtime_revision='R2',project=str(Q),output=str(output),R1_frozen=str(F/'manifest.json'),pipeline_sha256=sha(Q/'Assets/OriginalPreview/LwNativePipelineAsset.cs'),source_files={str(p.relative_to(Q)):sha(p) for p in (Q/'Assets').rglob('*') if p.is_file() and p.suffix in ['.cs','.dll','.asmdef']},changes=['Observe the original three pure-PS roots for source-proven emitter/lifetime bounds without changing native components.','Observe the original Easter single-layer/single-state 5s loop with per-frame native Animator hash/time checks.','Existing original Timeline branch and V28 pipeline unchanged.','Separate R2 APK/log/result paths; old inputs and R1 APK never overwritten.'],source_assets_modified=False)
(A/'host_preparation_R2.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(dict(launcher=str(E/'build_R2.ps1'),frozen_R1=str(F/'manifest.json')),ensure_ascii=False))
