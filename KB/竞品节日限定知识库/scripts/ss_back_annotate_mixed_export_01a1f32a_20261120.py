"""Annotate mixed full/cover-only records and preserve the strict palette/timeline fix."""
import argparse,json,os,shutil
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--input',type=Path,required=True);a=ap.parse_args();E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');assert a.input.resolve().is_relative_to((E/'导出输入').resolve())
p=a.input/'encode.py';s=p.read_text(encoding='utf-8');anchor="  record.update(cover_crop_union_all_window_frames=";assert s.count(anchor)==1
insert='''  record['capture_evidence_purpose']=cfg.get('evidencePurpose','full_original_requested_recording_interval')
  if record['capture_evidence_purpose']=='cover_only_6s_original_speed_not_full_cycle':
   assert cfg['seconds']==6 and cfg['full_interval_original_request_seconds']>6 and cfg['full_interval_original_request_seconds']==cfg['full_details_source']['full_interval_seconds']
   record.update(full_required_interval_recorded_by_this_capture=False,full_details_required_before_qualification=True,full_interval_details_source=cfg['full_details_source'],cover_label='另次6秒原速近景展示；完整区间见另列原详情',detail_label='此文件仅封面6秒原生记录，不得替代另列完整GIF/MP4/PNG')
  if any(v.endswith('::NexgenDragon.FXQualityPlayer') for v in cfg.get('expectedScripts',[])):
   keys=['fxManagerInitialized','originalFxQualityStates','fxAwake','fxEnable','fxAutoPlay','fxManualPlay'];assert all(k in probe for k in keys) and probe['fxManagerInitialized'] is False and probe['fxManualPlay']==0
   assert len(probe['originalFxQualityStates'])==sum(v.endswith('::NexgenDragon.FXQualityPlayer') for v in cfg['expectedScripts'])
   record['original_FX_runtime_evidence']={k:probe[k] for k in keys}
'''
s=s.replace(anchor,insert+anchor)
anchor="  (dest/'record.json').write_text";assert s.count(anchor)==1;s=s.replace(anchor,"  if record.get('original_FX_runtime_evidence'):record['display_note']+='；原未初始化管理器自动LOD分支·非地图画质等价'\n"+anchor)
compile(s,str(p),'exec');temp=p.with_suffix('.py.new');temp.write_text(s,encoding='utf-8');os.replace(temp,p)
p=a.input/'original_gif_codec.py';temp=p.with_suffix('.py.new');shutil.copyfile(E/'导出输入/ss_back_encode_own_zero1363_palettefixed/original_gif_codec.py',temp);os.replace(temp,p);print(a.input)
