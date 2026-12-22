"""Add actual source light-data lifecycle/inactive gates and proven palette fix before submission."""
import json,os,shutil
from pathlib import Path
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');out=D/'导出输入/ss_back_encode_own_light3_r12';p=out/'encode.py';s=p.read_text(encoding='utf-8');anchor="  record.update(cover_crop_union_all_window_frames=";assert s.count(anchor)==1
new='''  count=sum(t=='Unity.RenderPipelines.Universal.Runtime::UnityEngine.Rendering.Universal.UniversalAdditionalLightData' for t in cfg['expectedScripts'])
  assert count>0 and probe['originalAdditionalLightCount']==count and probe['lightConstruct']>=count and probe['lightDeserialize']>=count
  assert len(probe['originalAdditionalLightStates'])==count and all('active=False' in v and 'version=3' in v and 'shadowTier=2' in v for v in probe['originalAdditionalLightStates'])
  record['original_inactive_light_runtime_evidence']={k:probe[k] for k in ['lightScope','lightConstruct','lightDeserialize','lightSerialize','originalAdditionalLightCount','originalAdditionalLightStates']}
'''
s=s.replace(anchor,new+anchor);anchor="  (dest/'record.json').write_text";assert s.count(anchor)==1;s=s.replace(anchor,"  record['display_note']+='；原附加灯节点默认禁用预览·原构造和反序列化保留·未展示主动附加灯光'\n"+anchor);compile(s,str(p),'exec');p.write_text(s,encoding='utf-8');shutil.copyfile(E/'导出输入/ss_back_encode_own_zero1363_palettefixed/original_gif_codec.py',out/'original_gif_codec.py');print(out)
