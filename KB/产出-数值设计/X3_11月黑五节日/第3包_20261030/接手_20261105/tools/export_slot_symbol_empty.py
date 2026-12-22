"""Official data export and actual-byte proof of three preserved empty slots."""
from pathlib import Path
import os,sys,subprocess,json,hashlib,datetime,shutil
R=Path(__file__).resolve().parents[1];O=R/'SymbolDKs_三图回落更正_2128';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');T=W/'gdconfig/Tools/table_exporter'
a=json.loads((O/'单格更正逐格核对.json').read_text(encoding='utf-8'))
assert hashlib.sha256((W/a['path']).read_bytes()).hexdigest()==a['after_sha256']
assert subprocess.check_output(['git','-C',str(W),'branch','--show-current']).decode().strip()==a['branch']
if '--worker' in sys.argv:
 os.chdir(T);os.environ['X3_CLIENT_ROOT']=str(W/'client');sys.path.insert(0,str(T));import ExportTable
 print('SLOT_SYMBOL_EMPTY_INPUT',W/'gdconfig/tsv',flush=True)
 ExportTable.export_tables(str(W/'gdconfig/temp_dev'),str(W/'gdconfig/tsv'),[])
 print('SLOT_SYMBOL_EMPTY_OFFICIAL_EXPORT_EXIT0',flush=True)
else:
 log=O/'ExportTable.log';assert not log.exists(),'Inspect existing attempt before rerunning'
 with log.open('wb') as stream:p=subprocess.run([sys.executable,'-X','utf8',__file__,'--worker'],stdout=stream,stderr=subprocess.STDOUT)
 text=log.read_text(encoding='utf-8-sig');assert p.returncode==0,('export failed',log)
 for s in ['protoc 编译成功','generate localization bytes success.','MD5 values generated and written to file.','SLOT_SYMBOL_EMPTY_OFFICIAL_EXPORT_EXIT0']:assert s in text,s
 assert 'Traceback (most recent call last)' not in text
 sys.path.insert(0,str(W/'gdconfig/temp_dev/python_pb'));import ActvSlotMachine_pb2 as sm
 m=sm.CActvSlotMachine();path=W/'gdconfig/temp_dev/ProtoGen/ActvSlotMachine.bytes';m.ParseFromString(path.read_bytes());cfg=m.Configs[103791]
 assert list(cfg.SymbolDKs)==a['after_array'] and len(cfg.SymbolDKs)==6 and [i+1 for i,v in enumerate(cfg.SymbolDKs) if not v]==[2,3,5]
 assert list(cfg.SymbolItems)==[3791003,19003,11004,3791002,52003,3791001] and cfg.DESCRIPTOR.fields_by_name['SymbolDKs'].number==16
 old=R/'转轮图案SymbolDKs_2128/generated_schema';schemas={}
 for name in ['ActvSlotMachine.proto','ActvSlotMachineReward.proto','ConstCfg.proto']:
  b=(W/'gdconfig/temp_dev/Proto'/name).read_bytes();assert b==(old/name).read_bytes();schemas[name]=hashlib.sha256(b).hexdigest()
 res=(T/'tableResInfo.txt').read_text(encoding='utf-8-sig');kept=[v for v in a['after_array'] if v];removed=[a['before_array'][i] for i in [1,2,4]]
 assert all(k in res for k in kept) and all(k not in res for k in removed)
 shutil.copyfile(T/'tableResInfo.txt',O/'生成tableResInfo_八DK配套参考.txt')
 inherited=json.loads((R/'转轮图案SymbolDKs_2128/最终交付核对回执.json').read_text(encoding='utf-8'))
 codepath='client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ActvSlotMachine.cs';assert hashlib.sha256((W/codepath).read_bytes()).hexdigest()==inherited['source_sha256'][codepath]
 r={'checked_at':datetime.datetime.now().astimezone().isoformat(),'ExportTable_exit':0,'input_path':str(W/'gdconfig/tsv'),'output_path':str(W/'gdconfig/temp_dev'),'cwd':str(T),'log':str(log),'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),'source_sha256':a['after_sha256'],'actual_bytes':str(path),'actual_bytes_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'decoded_SymbolDKs':list(cfg.SymbolDKs),'count':6,'empty_positions_one_based':[2,3,5],'SymbolItems':list(cfg.SymbolItems),'SymbolDKs_tag':16,'unchanged_schema_sha256':schemas,'generated_class_unchanged_sha256':hashlib.sha256((W/codepath).read_bytes()).hexdigest(),'kept_three_resource_keys':kept,'removed_three_resource_keys':removed,'removed_three_keys_absent_from_generated_dependencies':True,'new_compile_or_codegen_required':False,'reason':'只改一个数据单元格，TSV表头/schema/C#/协议均未改；沿用父提交本轮双端0错/44单测证据，不冒称本次重新编译。','GenCSharp_executed':False,'shared_workspace_written':False,'resource_runtime_accepted':False,'UI_fallback_accepted':False}
 (O/'官方导表与真实bytes空位反查.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(r,ensure_ascii=False))
