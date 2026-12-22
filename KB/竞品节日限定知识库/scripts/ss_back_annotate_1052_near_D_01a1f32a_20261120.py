"""Explicitly label new6s cover-only R5 camera candidate and retain zero-global/parent scope evidence."""
from pathlib import Path
import json,shutil,hashlib
p=Path(__file__).with_name('ss_back_annotate_mixed_export_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');old="assert a.input.resolve().is_relative_to((E/'导出输入').resolve())";assert s.count(old)==1;s=s.replace(old,"assert a.input.resolve().is_relative_to(Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/导出输入').resolve())");exec(compile(s,str(p),'exec'))
source=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/原生输入/ss_back_1052_near_r5');shutil.copyfile(source/'camera_derivation.json',a.input/'camera_derivation.json');p=a.input/'encode.py';s=p.read_text(encoding='utf-8');anchor="  (dest/'record.json').write_text";assert s.count(anchor)==1
insert='''  assert sid=='29201052' and cfg['seconds']==6 and cfg['width']==cfg['height']==1024 and cfg['expectedScripts']==[]
  assert probe['shaderIsDayTime']==0 and probe['shaderNightBeginTime']==0 and probe['originalPrerollFrames']==103 and probe['fixedCameraSourceJob']=='20261120-032520-1b0026'
  assert abs(probe['orthoSize']-cfg['fixedOrthoSize'])<.002 and all(abs(probe['cameraPosition'][k]-cfg['fixedCameraPosition'][k])<.002 for k in ['x','y','z'])
  record['separate_near_camera_evidence']={'camera_derivation':read(Path('camera_derivation.json')),'camera_derivation_sha256':sha(Path('camera_derivation.json')),'actual_probe_shader_IsDayTime':probe['shaderIsDayTime'],'actual_probe_shader_NightBeginTime':probe['shaderNightBeginTime'],'actual_natural_preroll_frames':probe['originalPrerollFrames'],'actual_first_animators':times[0]['animators'],'actual_last_animators':times[-1]['animators'],'new_camera_derived_from_old_native_window_not_identical_camera':True,'old_full_details_unchanged':True,'parent_R5_calibration_scope_not_inherited_as_approval':True,'original_Animator_Play_or_seek_invoked':False}
  record['display_note']+='；原零全局中性预览·另次6秒1024近景·自然预滚103帧，详情保原18.53秒；原世界环境/宿主批准未继承'
''';s=s.replace(anchor,insert+anchor);compile(s,str(p),'exec');p.write_text(s,encoding='utf-8');print(p)
