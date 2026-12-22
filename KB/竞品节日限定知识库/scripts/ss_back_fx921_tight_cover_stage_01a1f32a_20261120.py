"""Re-encode only921 with the tightest complete foreground6s window, same original60s frames."""
import json,os,shutil,hashlib
from pathlib import Path
from datetime import datetime
S=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=E/'导出输入/ss_back_encode_own_fxquality7_r10_mac';out=E/'导出输入/ss_back_encode_own_fx921_tight6';proof=E/'封面选窗诊断/29200921/20261120-065024-07db54.json'
cp=read(proof);assert cp['linear_display_gain']>1.4 and cp['best']['start_native_frame']==54 and cp['all_visible_foreground_in_each_window_preserved']
assert not out.exists();shutil.copytree(source,out,copy_function=os.link);shutil.copyfile(proof,out/'original_tight_window_proof.json')
p=out/'encode.py';code=p.read_text(encoding='utf-8')
old="for row_index,run in enumerate(batch['runs']):";assert code.count(old)==1
code=code.replace(old,"for row_index,run in enumerate(r for r in batch['runs'] if r['id']=='29200921'):")
old="start=max(choices,key=lambda s:sum(areas[s:s+count]))";assert code.count(old)==1
code=code.replace(old,"start=min(choices,key=lambda s:max(max(b[2] for b in boxes[s:s+count])-min(b[0] for b in boxes[s:s+count]),max(b[3] for b in boxes[s:s+count])-min(b[1] for b in boxes[s:s+count])))")
old="(dest/'record.json').write_text";assert code.count(old)==1
new="""cp=read(Path('original_tight_window_proof.json'));assert cp['native_job']==read(Path('source_job.json'))['job'] and start==cp['best']['start_native_frame'] and sha(folder/'frames.jsonl')==cp['frames_jsonl_sha256'] and sha(folder/'probe.json')==cp['probe_sha256']
  record.update(original_cover_refit=cp,cover_selection='Tightest full original foreground union among all6s windows, no pixel erased, speed or source frame changed',cover_refit_proof_sha256=sha(Path('original_tight_window_proof.json')))
  record['display_note']+='；封面择取原4.5–10.5秒全前景紧凑窗口，原速6秒'
  (dest/'record.json').write_text"""
code=code.replace(old,new);compile(code,str(p),'exec');temp=out/'encode.py.new';temp.write_text(code,encoding='utf-8');os.replace(temp,p)
native=E/'原生输入/ss_back_fxquality7_r10';t=D/'后处理接管_原批own_fx921_tight6.json';assert not t.exists()
t.write_text(json.dumps(dict(at=datetime.now().astimezone().isoformat(),original_batch='own_fx921_tight6',native_job='20261120-065024-07db54',native_input=str(native),ids=['29200921'],source_native_ids=[r['id'] for r in read(native/'batch.json')['runs']],postprocessing_owner='01a1f32a',policy='Original60s source unchanged. New921-only encoder record with a tight full-foreground6s selection; old7 encoding and other6 records untouched. No qualification until actual GIF review.'),ensure_ascii=False,indent=2),encoding='utf-8')
print(out)
