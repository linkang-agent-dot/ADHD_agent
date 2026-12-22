"""One metadata-only status publication; preserve pending media batches."""
import argparse,json,os,subprocess,sys
from pathlib import Path
from datetime import datetime
from verified_gallery_filter import S,A,read
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir;assert read(e/'build.json')['result']=='PASS';os.environ['TEMP']=os.environ['TMP']=str(e.resolve()/'browser-temp')
 jobs=[('local','verify_construction_status.py',[]),('performance-local','verify_external_gallery.py',['--output-dir',str(e/'performance-local'),'--first-screen-limit','2']),('shared-local','verify_approved_delta4_gallery.py',['--output-dir',str(e/'shared-local')]),('publish','verified_gallery_filter.py',['--phase','publish']),('online','verify_construction_status.py',['--online']),('performance-online','verify_external_gallery.py',['--online','--output-dir',str(e/'performance-online'),'--first-screen-limit','2']),('shared-online','verify_approved_delta4_gallery.py',['--online','--output-dir',str(e/'shared-online')]),('close','construction_status_batch.py',['--phase','close'])]
 cfg=read(e/'interface-batch.json');full=cfg.get('full_regression',False)
 if cfg.get('source_note_keys'):
  jobs=[(label,cfg['verifier_script'] if label in ['local','online'] else ('publish_metadata_shards.py' if label=='publish' else script),[] if label=='publish' else args) for label,script,args in jobs]
 if full:
  jobs=[('local','verify_construction_status.py',[]),('performance-local','verify_external_gallery.py',['--output-dir',str(e/'performance-local'),'--first-screen-limit','2']),('full-local','run_lw_configured_batch_steps.py',['--phase','full-local-all']),('publish','verified_gallery_filter.py',['--phase','publish']),('full-online','run_lw_partition_final_regression.py',['--expected-A',str(cfg['expected_A']),'--contact-name',cfg['title'],'--subset-verifier','verify_construction_status.py','--reuse-passed-local']),('close','construction_status_batch.py',['--phase','close'])]
 for label,script,args in jobs:
  if label=='publish':
   policy=read(A/'网页接库_批验收节奏_20261119.json')
   if full:assert read(e/'full-local-all-steps.json')['result']=='PASS'
   else:assert policy['published_batches_since_full_regression']+1<3 and datetime.now().astimezone()<datetime.fromisoformat(policy['next_full_web_regression_due_at']),'Full regression is now due; do not publish on the incremental path'
  r=subprocess.run([sys.executable,'-X','utf8',str(S/script),'--evidence-dir',str(e),*args],capture_output=True,encoding='utf-8',errors='replace');(e/(label+'-pipeline.log')).write_text(r.stdout+'\n'+r.stderr,encoding='utf-8');print(json.dumps(dict(stage=label,exit_code=r.returncode,tail=r.stdout[-700:]),ensure_ascii=False),flush=True)
  if r.returncode:raise SystemExit(r.returncode)
 cfg=read(e/'interface-batch.json');receipt=A/(cfg['title']+'_线上交付_20261121.json')
 for script,args in [('write_skin_gallery_shift_summary.py',['--receipt',str(receipt)]),('record_gallery_sprint_status.py',[])]:
  r=subprocess.run([sys.executable,'-X','utf8',str(S/script),*args],capture_output=True,encoding='utf-8',errors='replace');assert r.returncode==0,r.stdout+r.stderr;print(r.stdout[-900:],flush=True)
if __name__=='__main__':main()
