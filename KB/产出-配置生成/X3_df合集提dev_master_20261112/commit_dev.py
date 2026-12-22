import json,os,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
WT=Path(r'D:\x3p-wt-bf-df-sync-dev-20261112')
assert subprocess.check_output(['git','-C',str(WT),'branch','--show-current']).decode().strip()=='feature/bf-df-sync-dev-20261112'
assert os.environ.get('SKIP_PROTO_GEN_CHECK')!='1','full proto hook must not be skipped'
log=HERE/'dev_commit.log'
with log.open('wb') as f:p=subprocess.run(['git','-C',str(WT),'commit','-q','-F',str(HERE/'dev_commit.txt')],stdout=f,stderr=subprocess.STDOUT)
report={'exit':p.returncode,'log':str(log),'protocol_project_materialized':(WT/'server/Tools/ProtogenCli/ProtogenCli.csproj').is_file()}
if p.returncode==0:report['tip']=subprocess.check_output(['git','-C',str(WT),'rev-parse','HEAD']).decode().strip()
(HERE/'dev_commit_receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False),flush=True)
text=log.read_text(encoding='utf-8',errors='replace')
if p.returncode or '完整校验未完成' in text:print(text[-5000:],flush=True)
raise SystemExit(p.returncode)
