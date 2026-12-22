"""Admit exact completed1455 failure-recovery frames without altering the original receipt."""
from pathlib import Path
import json
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');P=E/'导出输入/ss_back_encode_own_event4_r11/encode.py'
s=P.read_text(encoding='utf-8')
old="if not rr['captured']:blocked.append(rr);continue"
new="""recovered=False
 if not rr['captured']:
  if sid=='29201455' and read(Path('source_job.json'))['job']=='20261120-084912-888537' and rr.get('cycle_done',{}).get('done') and rr['cycle_done'].get('failed') is False and rr['cycle_done'].get('diagnosticOnly') is False and 'tar' in rr.get('error','') and 'timed out after 300 seconds' in rr['error'] and not rr.get('failure_fetch_error'):
   recovered=True
  else:blocked.append(rr);continue"""
assert s.count(old)==1;s=s.replace(old,new)
old="folder=N/sid/'cycle';probe=";new="folder=N/sid/('failure-outputs' if recovered else 'cycle');probe=";assert s.count(old)==1;s=s.replace(old,new)
old="(dest/'record.json').write_text"
new="""if recovered:
   record['source_completed_capture_recovery']={'native_job':'20261120-084912-888537','id':sid,'original_driver_captured_flag':False,'original_driver_error':rr['error'],'original_cycle_done':rr['cycle_done'],'original_raw_folder':'failure-outputs','source_done_sha256':sha(folder/'done.json'),'source_probe_sha256':sha(folder/'probe.json'),'source_frames_jsonl_sha256':sha(folder/'frames.jsonl'),'source_receipt_sha256':sha(N/'receipt.json'),'original_receipt_modified':False,'source_pixels_or_timing_changed':False,'new_capture':False}
   record['display_note']+='；原录制完成，首次取回超时后从原失败回收目录取全帧；原回执captured=false保留'
  (dest/'record.json').write_text"""
assert s.count(old)==1;s=s.replace(old,new);compile(s,str(P),'exec');P.write_text(s,encoding='utf-8');print(P)
