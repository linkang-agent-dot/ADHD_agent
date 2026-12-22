"""Official isolated data export and actual bytes checks, no shared workspace writes."""
from pathlib import Path
import os,sys,subprocess,json,hashlib,shutil,datetime
R=Path(__file__).resolve().parents[1];O=R/'随机养成箱与船只技能_用户调整';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');T=W/'gdconfig/Tools/table_exporter'
e=json.loads((O/'配置落表证据.json').read_text(encoding='utf-8'))
assert subprocess.check_output(['git','-C',str(W),'branch','--show-current']).decode().strip()==e['branch']
for k,v in e['changes'].items():assert hashlib.sha256((W/v['path']).read_bytes()).hexdigest()==v['after_sha256']
if '--worker' in sys.argv:
 os.chdir(T);os.environ['X3_CLIENT_ROOT']=str(W/'client');sys.path.insert(0,str(T));import ExportTable
 ExportTable.export_tables(str(W/'gdconfig/temp_dev'),str(W/'gdconfig/tsv'),[]);print('GROWTHBOX_OFFICIAL_EXPORT_EXIT0',flush=True)
else:
 log=O/('ExportTable_attempt2.log' if '--attempt2' in sys.argv else 'ExportTable.log');assert not log.exists(),'inspect existing attempt before retry'
 with log.open('wb') as stream:p=subprocess.run([sys.executable,'-X','utf8',__file__,'--worker'],stdout=stream,stderr=subprocess.STDOUT)
 (O/'官方导表_实际退出码.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'ExportTable_exit':p.returncode,'log':str(log),'worker_entry':str(Path(__file__).resolve())+' --worker'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 txt=log.read_text(encoding='utf-8-sig');assert p.returncode==0,('export failed',str(log));assert 'Traceback (most recent call last)' not in txt and 'GROWTHBOX_OFFICIAL_EXPORT_EXIT0' in txt
 sys.path.insert(0,str(W/'gdconfig/temp_dev/python_pb'));import ActvSlotMachine_pb2 as sm;import Item_pb2 as it;import Reward_pb2 as rw
 models={}
 for name,typ in [('ActvSlotMachine',sm.CActvSlotMachine),('Item',it.CItem),('Reward',rw.CReward)]:
  m=typ();m.ParseFromString((W/f'gdconfig/temp_dev/ProtoGen/{name}.bytes').read_bytes());models[name]=m
 c=models['ActvSlotMachine'].Configs[103791];assert list(c.SymbolItems)==e['symbol_items'];assert list(c.SymbolDKs)==e['unchanged_scope']['SymbolDKs'].split(',')
 item=models['Item'].Configs[3791005];assert item.UseEffect==2 and list(item.UseParameter)==[379702]
 # Reward protobuf indexes by row ID; keep the actual descriptor and rows as reproducible proof.
 rr=models['Reward'];fields=[f.name for f in rr.DESCRIPTOR.fields]
 found=[str(r) for r in rr.Configs.values() if r.RewardID in [379702,379204,379205,379206,379207]]
 assert len(found)==10,'Reward decode did not expose all ten target rows'
 schemas={}
 for name in ['ActvSlotMachine.proto','ActvSlotMachineReward.proto','Item.proto','Reward.proto','ConstCfg.proto']:
  path=W/'gdconfig/temp_dev/Proto'/name;schemas[name]=hashlib.sha256(path.read_bytes()).hexdigest()
 res=(T/'tableResInfo.txt').read_text(encoding='utf-8-sig');assert 'DK_icon_item_bf_celeste_growthbox' in res
 shutil.copyfile(T/'tableResInfo.txt',O/'生成tableResInfo_九DK配套参考.txt')
 receipt={'at':datetime.datetime.now().astimezone().isoformat(),'ExportTable_exit':p.returncode,'cwd':str(T),'input':str(W/'gdconfig/tsv'),'output':str(W/'gdconfig/temp_dev'),'source_sha256':{v['path']:v['after_sha256'] for v in e['changes'].values()},'log':str(log),'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),'SymbolItems':list(c.SymbolItems),'SymbolDKs':list(c.SymbolDKs),'new_item_actual_proto':str(item),'reward_proto_fields':fields,'target_rewards_actual_proto':found,'schema_sha256':schemas,'new_DK_in_dependencies':True,'game_code_changed':False,'GenCSharp_executed':False,'shared_unity_or_server_touched':False,'runtime_accepted':False}
 (O/'官方导表与bytes核对.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'ExportTable_exit':0,'SymbolItems':list(c.SymbolItems),'new_item':str(item),'target_rewards_decoded':len(found)},ensure_ascii=False))
