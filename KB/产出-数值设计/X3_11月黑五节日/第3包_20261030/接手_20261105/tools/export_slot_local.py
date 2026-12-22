"""Official full export inside the assigned WT, with a per-change receipt directory."""
from pathlib import Path
import sys,os,subprocess,json,datetime,hashlib
R=Path(__file__).resolve().parents[1];W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');T=W/'gdconfig/Tools/table_exporter'
if '--worker' in sys.argv:
 os.chdir(T);os.environ['X3_CLIENT_ROOT']=str(W/'client');sys.path.insert(0,str(T));import ExportTable
 ExportTable.export_tables(str(W/'gdconfig/temp_dev'),str(W/'gdconfig/tsv'),[]);print('SLOT_OFFICIAL_EXPORT_EXIT0',flush=True)
else:
 D=R/sys.argv[1];assert D.is_dir();log=D/'ExportTable.log';assert not log.exists()
 reward=W/'gdconfig/tsv/Reward__Reward.tsv';before=hashlib.sha256(reward.read_bytes()).hexdigest()
 with log.open('wb') as stream:p=subprocess.run([sys.executable,'-X','utf8',__file__,'--worker'],stdout=stream,stderr=subprocess.STDOUT)
 receipt={'at':datetime.datetime.now().astimezone().isoformat(),'exit_code':p.returncode,'WT':str(W),'cwd':str(T),'log':str(log),'reward_sha256':before,'schema_or_code_changed':'--integration' in sys.argv,'runtime_accepted':False}
 (D/'导表回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
 assert before==hashlib.sha256(reward.read_bytes()).hexdigest()
 if p.returncode==0:
  sys.path.insert(0,str(W/'gdconfig/temp_dev/python_pb'));import Reward_pb2
  model=Reward_pb2.CReward();model.ParseFromString((W/'gdconfig/temp_dev/ProtoGen/Reward.bytes').read_bytes())
  actual={str(i):str(model.Configs[i].DropParaVal) for i in range(37970201,37970207)}
  expected={'37970201':'50','37970202':'3450','37970203':'1750','37970204':'1350','37970205':'1400','37970206':'2000'}
  assert actual==expected,(actual,expected);receipt['actual_bytes_weights']=actual
 (D/'导表回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False));sys.exit(p.returncode)
