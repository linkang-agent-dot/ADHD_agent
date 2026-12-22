"""Full official export + isolated codegen; apply only the generated schema delta."""
from pathlib import Path
import os,sys,json,subprocess,hashlib,shutil,datetime
R=Path(__file__).resolve().parents[1];O=R/'转轮图案SymbolDKs_2128';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');T=W/'gdconfig/Tools/table_exporter'
A=Path('D:/X3Export/slot-symbol-dks-20261106/attempt1');C=A/'isolated_client'
a=json.loads((O/'加列逐格核对.json').read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(W/a['path'])==a['after_sha256']
assert subprocess.check_output(['git','-C',str(W),'branch','--show-current']).decode().strip()==a['branch']
if '--worker' in sys.argv:
 assert not A.exists();A.mkdir(parents=True)
 os.chdir(T);os.environ['X3_CLIENT_ROOT']=str(W/'client');sys.path.insert(0,str(T))
 import ExportTable,GenCSharp
 print('SLOT_SYMBOL_DKS_INPUT',W/'gdconfig/tsv',flush=True)
 ExportTable.export_tables(str(W/'gdconfig/temp_dev'),str(W/'gdconfig/tsv'),[])
 print('SLOT_SYMBOL_DKS_EXPORT_EXIT0',flush=True)
 for d in ['Assets/Res/Config/Proto','Assets/Res/Config/ProtoGen','Assets/Scripts/CSShared/Common/Cfg']:(C/d).mkdir(parents=True)
 os.environ['CLIENT_PATH']=str(C);GenCSharp.gen_csharp()
 print('SLOT_SYMBOL_DKS_GENCSharp_EXIT0',flush=True)
else:
 log=O/'ExportTable_GenCSharp.log';assert not log.exists(),'Inspect existing attempt before rerunning'
 with log.open('wb') as stream:p=subprocess.run([sys.executable,'-X','utf8',__file__,'--worker'],stdout=stream,stderr=subprocess.STDOUT)
 if p.returncode:
  (O/'导表生成失败回执.json').write_text(json.dumps({'exit':p.returncode,'log':str(log)},ensure_ascii=False,indent=2),encoding='utf-8')
  raise SystemExit(p.returncode)
 text=log.read_text(encoding='utf-8-sig')
 for s in ['SLOT_SYMBOL_DKS_EXPORT_EXIT0','SLOT_SYMBOL_DKS_GENCSharp_EXIT0','protoc 编译成功','generate localization bytes success.','MD5 values generated and written to file.']:assert s in text,s
 assert 'Traceback (most recent call last)' not in text
 changed=[];unchanged=[]
 for src in (C/'Assets/Scripts/CSShared/Common/Cfg/CfgProtos').glob('*.cs'):
  dst=W/'client'/src.relative_to(C);assert dst.exists()
  entry={'generated':str(src),'target':str(dst),'before_sha256':sha(dst),'generated_sha256':sha(src)}
  (unchanged if src.read_bytes()==dst.read_bytes() else changed).append(entry)
 assert [Path(x['target']).name for x in changed]==['ActvSlotMachine.cs'],changed
 assert sha(C/'Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ConstCfg.cs')==sha(W/'client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ConstCfg.cs')
 sys.path.insert(0,str(W/'gdconfig/temp_dev/python_pb'))
 import ActvSlotMachine_pb2 as sm,ActvSlotMachineReward_pb2 as sr
 config=sm.CActvSlotMachine();config.ParseFromString((C/'Assets/Res/Config/ProtoGen/ActvSlotMachine.bytes').read_bytes());cfg=config.Configs[103791]
 keys=[x['DK'] for x in a['symbol_mapping']];items=[x['item_id'] for x in a['symbol_mapping']]
 assert list(cfg.SymbolDKs)==keys and list(cfg.SymbolItems)==items and len(cfg.SymbolDKs)==cfg.SymbolCount==6
 fields={x.name:x.number for x in cfg.DESCRIPTOR.fields};assert fields['SymbolDKs']==16 and fields['SupremeSkinID']==13 and fields['DKLegendVideo']==14 and fields['DKSupremeVideo']==15
 assert cfg.SupremeSkinID==104404 and not cfg.DKLegendVideo and cfg.DKSupremeVideo=='DK_video_celeste_skin04_entrance_sbs'
 rewards=sr.CActvSlotMachineReward();rewards.ParseFromString((C/'Assets/Res/Config/ProtoGen/ActvSlotMachineReward.bytes').read_bytes())
 flagged=sorted(i for i,x in rewards.Configs.items() if x.SReward);assert flagged==[21880001,21880044,21880087,21880173] and len(rewards.Configs)==216
 assert all(k in (T/'tableResInfo.txt').read_text(encoding='utf-8-sig') for k in keys)
 # Schema files are ignored build output; retain evidence, commit the actual CfgProtos delta.
 d=O/'generated_schema';d.mkdir(exist_ok=True)
 for name in ['ActvSlotMachine.proto','ActvSlotMachineReward.proto','ConstCfg.proto']:shutil.copyfile(C/'Assets/Res/Config/Proto'/name,d/name)
 shutil.copyfile(T/'tableResInfo.txt',O/'生成tableResInfo_配套重导参考.txt')
 for x in changed:
  assert sha(Path(x['target']))==x['before_sha256'];shutil.copyfile(x['generated'],x['target'])
 receipt={'checked_at':datetime.datetime.now().astimezone().isoformat(),'parent':a['parent'],'ExportTable_exit':0,'GenCSharp_exit':0,'input_path':str(W/'gdconfig/tsv'),'output_path':str(W/'gdconfig/temp_dev'),'cwd':str(T),'isolated_client':str(C),'shared_workspace_written':False,'changed_CfgProtos':changed,'unchanged_CfgProtos_count':len(unchanged),'unchanged_CfgProtos':unchanged,'ConstCfg_sha256':sha(C/'Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ConstCfg.cs'),'decoded_bytes':{'SymbolItems':list(cfg.SymbolItems),'SymbolDKs':list(cfg.SymbolDKs),'field_numbers':fields,'SupremeSkinID':cfg.SupremeSkinID,'DKLegendVideo':cfg.DKLegendVideo,'DKSupremeVideo':cfg.DKSupremeVideo,'SReward_true_rows':flagged,'SReward_false_count':212},'tableResInfo_contains_all_six_new_keys':True,'resource_runtime_accepted':False,'log':str(log),'log_sha256':sha(log)}
 (O/'导表隔离生成与bytes反查.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({k:v for k,v in receipt.items() if k!='unchanged_CfgProtos'},ensure_ascii=False))
