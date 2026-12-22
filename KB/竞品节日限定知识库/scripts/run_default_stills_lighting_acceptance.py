"""One publication, including fresh ABC coverage for the scoped static-admission rule."""
import argparse,json,os,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent;S=R/'scripts';STORE=Path('D:/gamelab_cache/skin_gallery_storage_20261120')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json');assert read(e/'local-steps.json')['result']=='PASS';os.environ['TEMP']=os.environ['TMP']=str(e.resolve()/'browser-temp')
 def run(label,path,*args):
  r=subprocess.run([sys.executable,'-X','utf8',str(path),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace');(e/(label+'-accept.log')).write_text(r.stdout+'\n'+r.stderr,encoding='utf-8');print(json.dumps(dict(stage=label,exit_code=r.returncode,tail=r.stdout[-250:]),ensure_ascii=False),flush=True)
  if r.returncode:raise SystemExit(r.returncode)
 old={v['name'] for v in read(e/'inputs/media-manifest-before.json')['volumes']};state=read(STORE/'active_media_registry/media-volumes.json');added={v['name'] for v in state['volumes']}-old
 if added:run('volume-local',S/'verify_added_gallery_volume_gates.py','--evidence-dir',e)
 run('abc-local',S/'verify_abc_appearance_scope.py','--no-gui-write','--evidence-dir',e,'--output-dir',e/'abc-local')
 run('qualified-local',S/'verify_verified_gallery_filter.py','--evidence-dir',e,'--output-dir',e/'verified-scope-local')
 run('publish',S/'publish_metadata_shards.py','--evidence-dir',e)
 if added:run('volume-online',S/'verify_added_gallery_volume_gates.py','--evidence-dir',e,'--online')
 run('online',S/'run_lw_configured_batch_steps.py','--evidence-dir',e,'--phase','online')
 run('abc-online',S/'verify_abc_appearance_scope.py','--no-gui-write','--evidence-dir',e,'--output-dir',e/'abc-online','--online')
 run('qualified-online',S/'verify_verified_gallery_filter.py','--evidence-dir',e,'--output-dir',e/'verified-scope-online','--online')
 run('E-readonly',STORE/'check_e_freeze.py','--evidence-dir',e,'--phase','after')
 run('close',S/'close_lw_configured_batch.py','--evidence-dir',e)
 receipt=R/'美术资产'/(cfg['title']+'_线上交付_20261120.json');run('summary',S/'write_skin_gallery_shift_summary.py','--receipt',receipt);run('hourly',S/'record_gallery_sprint_status.py','--write-hourly');print('BATCH_ACCEPTED',receipt)
if __name__=='__main__':main()
