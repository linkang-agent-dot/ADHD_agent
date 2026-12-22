"""Make separate cover-only captures impossible to mistake for full required source intervals."""
import argparse,hashlib,json,shutil
from pathlib import Path
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--dest',type=Path,required=True);a=ap.parse_args();assert a.source.resolve().is_relative_to(E.resolve()) and a.dest.resolve().is_relative_to(E.resolve()) and not a.dest.exists();shutil.copytree(a.source,a.dest);p=a.dest/'encode.py';code=p.read_text(encoding='utf-8');anchor="  record.update(cover_crop_union_all_window_frames=";assert code.count(anchor)==1;insert='''  record['capture_evidence_purpose']=cfg.get('evidencePurpose','full_original_requested_recording_interval')
  if record['capture_evidence_purpose']=='cover_only_6s_original_speed_not_full_cycle':
   assert cfg['seconds']==6 and cfg['full_interval_original_request_seconds']==121
   record.update(full_required_interval_recorded_by_this_capture=False,full_details_required_before_qualification=True,full_interval_details_source=cfg['full_details_source'],cover_label='另次6秒原速近景节选；不是完整121秒周期',detail_label='本文件仅为封面6秒原生区间；完整121秒GIF/MP4/PNG在另列R2详情源，不得以本文件替代')
''';p.write_text(code.replace(anchor,insert+anchor),encoding='utf-8');print(json.dumps({'input':str(a.dest),'cover_only_records_explicitly_not_full_details':True},ensure_ascii=False))
