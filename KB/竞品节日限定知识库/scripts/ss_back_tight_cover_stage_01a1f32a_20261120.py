"""Own single-root full-foreground6s refit; old encoding inputs/media stay immutable."""
import argparse,json,os,shutil,hashlib
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);ap.add_argument('--source-batch',required=True);ap.add_argument('--batch',required=True);a=ap.parse_args()
S=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert a.batch.startswith('own_') and '/' not in a.batch and '\\' not in a.batch
j=read(D/'作业.json')['jobs'][a.source_batch];assert a.id in j['ids'];native=Path(j['native_input']);source=Path(j['encode_input']);proof=E/'封面选窗诊断'/a.id/(j['native_job']+'.json');cp=read(proof)
assert cp['native_job']==j['native_job'] and cp['encode_job']==j['encode_job'] and cp['linear_display_gain']>1 and cp['all_visible_foreground_in_each_window_preserved']
out=E/'导出输入'/('ss_back_encode_'+a.batch);assert not out.exists();shutil.copytree(source,out,copy_function=os.link);shutil.copyfile(proof,out/'original_tight_window_proof.json')
p=out/'encode.py';code=p.read_text(encoding='utf-8');old="for row_index,run in enumerate(batch['runs']):";assert code.count(old)==1;code=code.replace(old,"for row_index,run in enumerate(r for r in batch['runs'] if r['id']=="+repr(a.id)+"):")
old="start=max(choices,key=lambda s:sum(areas[s:s+count]))";assert code.count(old)==1;code=code.replace(old,"start=min(choices,key=lambda s:max(max(b[2] for b in boxes[s:s+count])-min(b[0] for b in boxes[s:s+count]),max(b[3] for b in boxes[s:s+count])-min(b[1] for b in boxes[s:s+count])))")
old="(dest/'record.json').write_text";assert code.count(old)==1
new="""cp=read(Path('original_tight_window_proof.json'));assert cp['native_job']==read(Path('source_job.json'))['job'] and start==cp['best']['start_native_frame'] and sha(folder/'frames.jsonl')==cp['frames_jsonl_sha256'] and sha(folder/'probe.json')==cp['probe_sha256']
  record.update(original_cover_refit=cp,cover_selection='Tightest full original foreground union among all6s windows, no pixel erased, speed or source frame changed',cover_refit_proof_sha256=sha(Path('original_tight_window_proof.json')))
  record['display_note']+='；封面选择原全前景紧凑6秒区间；未删像素或改速'
  (dest/'record.json').write_text"""
code=code.replace(old,new);compile(code,str(p),'exec');temp=out/'encode.py.new';temp.write_text(code,encoding='utf-8');os.replace(temp,p)
t=D/('后处理接管_原批'+a.batch+'.json');assert not t.exists();t.write_text(json.dumps(dict(at=datetime.now().astimezone().isoformat(),original_batch=a.batch,native_job=j['native_job'],native_input=str(native),ids=[a.id],source_native_ids=j['ids'],postprocessing_owner='01a1f32a',policy='Single root tight full-foreground original-speed6s window. Original full native interval untouched. Prior input/media unchanged; no new qualification before actual GIF review.'),ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'input':str(out),'native_job':j['native_job'],'id':a.id,'window':cp['best'],'gain':cp['linear_display_gain']},ensure_ascii=False))
