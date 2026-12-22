"""Reject an R13 candidate without actual native culling/flags evidence; preserve original details."""
import argparse,subprocess,sys
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--input',type=Path,required=True);a=ap.parse_args();D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');assert a.input.resolve().is_relative_to((D/'导出输入').resolve())
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('ss_back_annotate_export_D_01a1f32a_20261120.py')),'--input',str(a.input)],check=True)
p=a.input/'encode.py';s=p.read_text(encoding='utf-8');anchor="  record.update(cover_crop_union_all_window_frames=";assert s.count(anchor)==1
gate="""  assert probe['pipelinePerObjectFlags']==0x51b and probe['pipelineVisibleLights']>=1
  record['neutral_main_light_runtime_evidence']={k:probe[k] for k in ['pipelinePerObjectFlags','pipelineVisibleLights','originalPrerollFrames']}
  record['neutral_main_light_scope']='原SS逐对象灯光标志0x51b+中性白色方向主光预览；原Shader材质纹理不改，非原客户端完整世界环境'
  if cfg.get('fixedCameraFromEvidence'):
   assert abs(probe['orthoSize']-cfg['fixedOrthoSize'])<.002 and all(abs(probe['cameraPosition'][k]-cfg['fixedCameraPosition'][k])<.002 for k in ['x','y','z']) and probe['originalPrerollFrames']==cfg['originalPrerollFrames']
  if cfg.get('evidencePurpose')=='ordinary_regression_only_not_new_qualification':record.update(regression_only=True,counts_as_new_qualification=False)
"""
s=s.replace(anchor,gate+anchor);anchor="  (dest/'record.json').write_text";assert s.count(anchor)==1;s=s.replace(anchor,"  record['display_note']+='；'+record['neutral_main_light_scope']\n"+anchor);compile(s,str(p),'exec');p.write_text(s,encoding='utf-8');print(a.input)
