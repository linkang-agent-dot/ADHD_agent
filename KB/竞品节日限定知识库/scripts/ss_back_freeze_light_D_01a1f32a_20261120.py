"""Strict partial freezer for new D inactive-light roots; all normal gates remain."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_freeze_partial_01a1f32a_20261120.py');outer=p.read_text(encoding='utf-8');anchor="exec(compile(s,str(p),'exec'))";assert outer.count(anchor)==1
inject='''old="E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120')";assert s.count(old)==1;s=s.replace(old,"E=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120')")
anchor=" if identity.get('hostScreenSleepTimeout'):"
assert s.count(anchor)==1
gate=""" semantic=read(source/'semantic-source.json');assert semantic['variant']=='R12_original_inactive_additional_light_data' and sid in semantic['ids'] and sha(source/'semantic-source.json')==identity['semantic_source_sha256']
 for method in semantic['method_evidence']:assert sha(Path(method['path']))==method['sha256']
 light_count=sum(v=='Unity.RenderPipelines.Universal.Runtime::UnityEngine.Rendering.Universal.UniversalAdditionalLightData' for v in cfg['expectedScripts']);assert light_count>0 and runtime_probe['originalAdditionalLightCount']==light_count and runtime_probe['lightConstruct']>=light_count and runtime_probe['lightDeserialize']>=light_count
 assert len(runtime_probe['originalAdditionalLightStates'])==light_count and all('active=False' in v and 'version=3' in v and 'shadowTier=2' in v for v in runtime_probe['originalAdditionalLightStates'])
 record['original_inactive_light_runtime_evidence']={k:runtime_probe[k] for k in ['lightScope','lightConstruct','lightDeserialize','lightSerialize','originalAdditionalLightCount','originalAdditionalLightStates']};record['original_inactive_light_runtime_evidence'].update(probe=str(runtime_probe_path),probe_sha256=sha(runtime_probe_path),source_active_states_changed=False,active_additional_light_pipeline_asserted=False)
"""
s=s.replace(anchor,gate+anchor)
exec(compile(s,str(p),'exec'))'''
outer=outer.replace(anchor,inject);exec(compile(outer,str(p),'exec'))
