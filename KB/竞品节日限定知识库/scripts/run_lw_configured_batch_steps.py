"""Sequential steps for a frozen approved batch, using current lazy metadata IO."""
import argparse,json,subprocess,sys,time
from pathlib import Path
S=Path(__file__).resolve().parent
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--phase',choices=['build','local','full-local','full-local-all','online'],required=True);a=ap.parse_args();e=a.evidence_dir;cfg=json.loads((e/'batch.json').read_text(encoding='utf-8'))
 shared=['--evidence-dir',str(e)];subset=['--expected-A',str(cfg['expected_A']),'--contact-name',cfg['contact_name']]
 verifier=cfg.get('verifier_script','verify_lw_half_explicit_subset.py')
 if a.phase=='build':
  jobs=[]
  if not (e/'attachment.json').exists():
   if cfg.get('attach_script'):jobs.append(('attach',cfg['attach_script'],shared+['--apply']))
   elif cfg.get('attach_adapter')=='half_mixed':jobs.append(('attach','attach_lw_half_mixed_approved.py',shared+['--apply']))
   elif cfg.get('attach_adapter')=='ss_native':jobs.append(('attach','attach_ss_city_explicit_batch.py',shared+['--apply']))
   elif cfg.get('attach_adapter')=='timeline_half':jobs.append(('attach','attach_lw_half_explicit_subset.py',shared+['--scope-file',str(e/'approved_scope.json'),'--keys-file',str(e/'keys.json'),'--apply']))
   else:jobs.append(('attach','attach_lw_native_explicit_batch.py',shared+['--apply']))
  if not cfg.get('classification_only'):jobs.append(('numeric-ids','audit_gallery_numeric_ids.py',shared))
  jobs += [('catalog','build_eight_skin_catalog.py',[]),('gallery','build_resource_hub.py',[]),('demo','prepare_skin_demo.py',[])]
 elif a.phase=='local':
  jobs=[('local',verifier,shared+subset),('performance-local','verify_external_gallery.py',shared+['--output-dir',str(e/'performance-local'),'--first-screen-limit','2'])]
 elif a.phase in ['full-local','full-local-all']:
  jobs=[('full-native-local','verify_native_gallery.py',shared+['--no-gui-write','--check-copy','--output-dir',str(e/'full-native-local')])]
  if a.phase=='full-local-all':jobs += [('full-abc-local','verify_abc_appearance_scope.py',shared+['--no-gui-write','--output-dir',str(e/'full-abc-local')]),('full-delta-local','verify_approved_delta4_gallery.py',shared+['--output-dir',str(e/'full-delta-local')])]
 else:
  jobs=[('online',verifier,shared+subset+['--online']),('performance-online','verify_external_gallery.py',shared+['--output-dir',str(e/'performance-online'),'--first-screen-limit','2','--online']),('shared-regression','verify_approved_delta4_gallery.py',shared+['--output-dir',str(e/'shared-regression'),'--online'])]
 rows=[]
 for label,script,args in jobs:
  start=time.perf_counter();r=subprocess.run([sys.executable,'-X','utf8',str(S/script),*args],capture_output=True,encoding='utf-8',errors='replace');log=e/(label+'-step.log');log.write_text(r.stdout+'\n'+r.stderr,encoding='utf-8')
  row={'step':label,'exit_code':r.returncode,'seconds':round(time.perf_counter()-start,2),'log':str(log)};rows.append(row);print(json.dumps(row),flush=True)
  if r.returncode:break
 d={'result':'PASS' if len(rows)==len(jobs) and all(v['exit_code']==0 for v in rows) else 'FAIL','phase':a.phase,'steps':rows};(e/(a.phase+'-steps.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');return 0 if d['result']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
