"""Official full export for five data cells; no client codegen or shared writes."""
from pathlib import Path
import os,sys,subprocess,json,hashlib,datetime
R=Path(__file__).resolve().parents[1];O=R/'图标背景DK_2120';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');T=W/'gdconfig/Tools/table_exporter'
r=json.loads((O/'五单元格修改与引用证据.json').read_text(encoding='utf-8'))
for p,h in r['files'].items():assert hashlib.sha256((W/p).read_bytes()).hexdigest()==h['after_sha256']
assert subprocess.check_output(['git','-C',str(W),'branch','--show-current']).decode().strip()==r['branch']
if '--worker' in sys.argv:
 os.chdir(T);os.environ['X3_CLIENT_ROOT']=str(W/'client');sys.path.insert(0,str(T))
 import ExportTable
 print('SLOT_ART_DK_EXPORT_INPUT',W/'gdconfig/tsv',flush=True)
 ExportTable.export_tables(str(W/'gdconfig/temp_dev'),str(W/'gdconfig/tsv'),[])
 print('SLOT_ART_DK_OFFICIAL_EXPORT_EXIT0',flush=True)
else:
 log=O/'ExportTable.log';assert not log.exists(),'Read existing attempt before rerunning'
 with log.open('wb') as f:p=subprocess.run([sys.executable,'-X','utf8',__file__,'--worker'],stdout=f,stderr=subprocess.STDOUT)
 text=log.read_text(encoding='utf-8-sig')
 receipt={'checked_at':datetime.datetime.now().astimezone().isoformat(),'export_exit':p.returncode,'input_path':str(W/'gdconfig/tsv'),'output_path':str(W/'gdconfig/temp_dev'),'cwd':str(T),'command':[sys.executable,'-X','utf8',__file__,'--worker'],'source_sha256':{k:v['after_sha256'] for k,v in r['files'].items()},'log':str(log),'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),'GenCSharp_executed':False,'schema_changed':False,'shared_workspace_written':False,'DK_runtime_status':'pending ed registration and integrated resource/runtime validation'}
 (O/'导表回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
 assert p.returncode==0,('Export failed',log)
 for s in ['protoc 编译成功','generate localization bytes success.','MD5 values generated and written to file.']:assert s in text,s
 assert 'Traceback (most recent call last)' not in text
 sys.path.insert(0,str(W/'gdconfig/temp_dev/python_pb'))
 import Item_pb2,ActvOnline_pb2
 item=Item_pb2.CItem();item.ParseFromString((W/'gdconfig/temp_dev/ProtoGen/Item.bytes').read_bytes())
 ao=ActvOnline_pb2.CActvOnline();ao.ParseFromString((W/'gdconfig/temp_dev/ProtoGen/ActvOnline.bytes').read_bytes())
 decoded=[]
 for x in r['changes']:
  obj=item.Configs[int(x['id'])] if 'Item__Item' in x['table'] else ao.Configs[int(x['id'])]
  field='DKIcon' if x['field']=='DK_Icon' else x['field'];v=getattr(obj,field);assert v==x['new']
  decoded.append({'table':x['table'],'id':x['id'],'field':field,'value':v})
 res=T/'tableResInfo.txt';data=res.read_text(encoding='utf-8-sig');assert all(x['new'] in data for x in r['changes'])
 (O/'生成tableResInfo_配套重导参考.txt').write_bytes(res.read_bytes())
 receipt['decoded_bytes']=decoded;receipt['tableResInfo_contains_all_five_new_keys']=True;receipt['tableResInfo_tracked_copy_changed']=False
 receipt['three_success_signatures']=True;receipt['requires_new_compile']=False;receipt['compile_reason']='纯客户端资源字符串数据变更，无schema/C#/协议差量，不重复编译；沿用父SHA代码编译证据，图片实载另验。'
 (O/'导表回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(receipt,ensure_ascii=False))
