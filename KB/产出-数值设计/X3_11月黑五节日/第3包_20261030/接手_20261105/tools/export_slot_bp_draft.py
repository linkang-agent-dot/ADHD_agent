"""Full official export of one isolated BP draft, retaining every older receipt."""
from pathlib import Path
import argparse,subprocess,json,os,time,hashlib,shutil
R=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument('--plan',choices=['A','B'],required=True);ap.add_argument('--attempt',type=int,required=True);a=ap.parse_args()
D=R/f'外部供币_BP与累充_2039/方案{a.plan}';m=json.loads((D/'配置草案.json').read_text(encoding='utf-8'));W=Path(m['wt']);env=os.environ.copy();env['X3_SLOT_REPLAY_WT']=str(W);log=D/f'export_attempt{a.attempt}.log';assert not log.exists()
for p,h in m['paths'].items():assert hashlib.sha256((W/p).read_bytes()).hexdigest()==h,p
tag=f'slot_bp_cum_{a.plan.lower()}_attempt{a.attempt}';cmd=['python','-X','utf8',str(R/'tools/run_official_export.py'),tag];t=time.time()
with log.open('wb') as f:p=subprocess.run(cmd,env=env,stdout=f,stderr=subprocess.STDOUT)
receipt={'exit_code':p.returncode,'seconds':round(time.time()-t,2),'command':cmd,'caller_cwd':os.getcwd(),'effective_cwd':str(W/'gdconfig/Tools/table_exporter'),'input_wt':str(W),'input_hashes':m['paths'],'log':str(log),'output':str(Path('D:/X3Export/slot-df-20261105')/tag/'official_export'),'official_exporter_sha256':hashlib.sha256((W/'gdconfig/Tools/table_exporter/ExportTable.py').read_bytes()).hexdigest(),'client_resources_checked':False,'client_root':str(W/'client'),'client_root_exists':(W/'client').exists()}
old=D/'导表回执.json'
if old.exists():
 previous=json.loads(old.read_text(encoding='utf-8'));archive=D/('导表回执_'+Path(previous['log']).stem+'_历史.json')
 if not archive.exists():archive.write_text(json.dumps(previous,ensure_ascii=False,indent=2),encoding='utf-8')
old.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'plan':a.plan,'exit_code':p.returncode,'seconds':receipt['seconds'],'log':str(log)},ensure_ascii=False));print('\n'.join(log.read_text(encoding='utf-8',errors='replace').splitlines()[-8:]));raise SystemExit(p.returncode)
