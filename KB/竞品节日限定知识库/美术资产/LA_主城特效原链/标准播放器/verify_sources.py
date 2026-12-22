"""Minimum static checks only; deliberately no C#/Unity compile or device actions."""
import hashlib
import json
from pathlib import Path
KB=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库');HERE=Path(__file__).resolve().parent
SRC=KB/'scripts/android_original_preview/aura_standard_v1'
runtime=(SRC/'OriginalAuraBundlePlayer.cs').read_text(encoding='utf-8-sig')
baseline=(KB/'scripts/android_original_preview/v5/OriginalBundlePlayer.cs').read_text(encoding='utf-8-sig')
builder=(SRC/'Editor/AuraStandardBuild.cs').read_text(encoding='utf-8-sig')
ready=json.loads((HERE/'原依赖ready状态.json').read_text(encoding='utf-8'))
assert ready['bundle_count']==9 and len(ready['missing_files'])==2 and not ready['ready']
assert [(r['skinId'],r['sourceReady'],r['packageReady']) for r in ready['roots']]==[('2004',False,False),('2005',True,False),('2007',True,False)]
for p in HERE.glob('*完整原FX请求.json'):
    request=json.loads(p.read_text(encoding='utf-8'));assert len(request['bundles'])==9 and isinstance(request['rootPathId'],str) and request['observationSeconds']==8
def block(s,a,b):return s[s.index(a):s.index(b,s.index(a))]
assert block(runtime,'        void ApplyOriginalWorldEnvironment()','        void ValidateOriginalMaterials(')==block(baseline,'        void ApplyOriginalWorldEnvironment()','        void ValidateOriginalMaterials(')
assert block(runtime,'        void ValidateOriginalMaterials(','        bool ValidateCurrentFrameMaterials()')==block(baseline,'        void ValidateOriginalMaterials(','        bool ValidateCurrentFrameMaterials()')
assert 'director != null ? director.duration : config.observationSeconds' in runtime
assert 'native_particle_observation_interval' in runtime and 'complete_game_scope = false' in runtime
assert runtime.index('if (!ValidateCurrentFrameMaterials()) return false;')<runtime.index('view.targetTexture = captureTarget; view.aspect = 1; view.Render();')
assert 'state.requiredFreeBytes' in builder and '3L * 1024 * 1024 * 1024' in builder and 'finally' in builder and 'ndkPreferenceRestored' in builder
for script in HERE.glob('prepare_*.py'):compile(script.read_text(encoding='utf-8'),str(script),'exec')
files=[SRC/'OriginalAuraBundlePlayer.cs',SRC/'AuraVerifiedSources.cs',SRC/'Editor/AuraStandardBuild.cs']
report=dict(static_result='PASS',scope='SOURCE_ONLY_NOT_COMPILED_OR_RUN',ready_to_build=False,root_source_ready={r['skinId']:r['sourceReady'] for r in ready['roots']},all_package_ready=False,missing_files=ready['missing_files'],
            world_globals_camera_identical_to_v5=True,current_material_slot_rules_identical_to_v5=True,director_duration_is_runtime=True,pure_ps_is_observation_interval=True,
            sources=[dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in files],baseline_v5_sha256=hashlib.sha256((KB/'scripts/android_original_preview/v5/OriginalBundlePlayer.cs').read_bytes()).hexdigest())
(HERE/'最小静态核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
