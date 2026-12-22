"""Official full export and GenCSharp into an empty isolated output client."""
from pathlib import Path
import os,sys,json,hashlib,subprocess,datetime
R=Path(__file__).resolve().parents[1];O=R/'UI配置列_2105';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');T=W/'gdconfig/Tools/table_exporter'
A=Path('D:/X3Export/slot-ui-columns-20261106')/(sys.argv[1] if len(sys.argv)>1 else 'attempt1')
assert not A.exists(),'Fresh attempt directory required';A.mkdir(parents=True)
assert subprocess.check_output(['git','-C',str(W),'branch','--show-current']).decode().strip()=='feature/bf-slot-v1-df-20261105'
os.chdir(T);os.environ['X3_CLIENT_ROOT']=str(W/'client');sys.path.insert(0,str(T))
import ExportTable,GenCSharp
ExportTable.export_tables(str(W/'gdconfig/temp_dev'),str(W/'gdconfig/tsv'),[])
print('SLOT_UI_FULL_EXPORT_EXIT0',flush=True)
C=A/'isolated_client';(C/'Assets/Res/Config/Proto').mkdir(parents=True);(C/'Assets/Res/Config/ProtoGen').mkdir(parents=True);(C/'Assets/Scripts/CSShared/Common/Cfg').mkdir(parents=True)
os.environ['CLIENT_PATH']=str(C)
GenCSharp.gen_csharp()
print('SLOT_UI_OFFICIAL_GENCSharp_EXIT0',flush=True)
changed=[];same=0
for p in (C/'Assets/Scripts/CSShared/Common/Cfg/CfgProtos').glob('*.cs'):
 dst=W/'client'/p.relative_to(C)
 if not dst.exists() or p.read_bytes()!=dst.read_bytes():changed.append({'generated':str(p),'destination':str(dst),'before_sha256':hashlib.sha256(dst.read_bytes()).hexdigest() if dst.exists() else None,'generated_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 else:same+=1
receipt={'created_at':datetime.datetime.now().astimezone().isoformat(),'wt':str(W),'attempt':str(A),'export_exit':0,'GenCSharp_exit':0,'client_destination':str(C),'shared_workspace_written':False,'WT_generated_CSharp_applied':False,'changed_CfgProtos':changed,'unchanged_CfgProtos':same}
(O/'导表与隔离生成回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False,indent=2))
