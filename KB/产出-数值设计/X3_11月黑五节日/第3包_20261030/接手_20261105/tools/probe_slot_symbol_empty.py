"""Exercise the official converter and protobuf while preserving six empty slots."""
from pathlib import Path
import os,sys,json,hashlib,subprocess,csv,io
R=Path(__file__).resolve().parents[1];O=R/'SymbolDKs_三图回落更正_2128';O.mkdir(exist_ok=True)
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');T=W/'gdconfig/Tools/table_exporter'
os.chdir(T);os.environ['X3_CLIENT_ROOT']=str(W/'client');sys.path.insert(0,str(T))
# Preserve the initialization order of the already validated official entry point.
import ExportTable
from FieldTypes import List,Str
from RowObjTransform import register_depend_res,getDependResConfigs
sys.path.insert(0,str(W/'gdconfig/temp_dev/python_pb'))
import ActvSlotMachine_pb2 as pb
k1='DK_img_Activity_slot_symbol_celeste_medalbox';k4='DK_img_Activity_slot_symbol_celeste_medal';k6='DK_img_Activity_slot_symbol_celeste_moonsigil'
raw=k1+',,,'+k4+',,'+k6;v=List(Str()).inputConvert(raw);assert v==[k1,'','',k4,'',k6]
register_depend_res(v);assert getDependResConfigs()=={k1,k4,k6}
a=pb.CActvSlotMachine();a.Configs[103791].SymbolDKs.extend(v);b=a.SerializeToString();c=pb.CActvSlotMachine();c.ParseFromString(b);assert list(c.Configs[103791].SymbolDKs)==v
source=subprocess.check_output(['git','-C',str(W),'show','HEAD:gdconfig/tsv/Item__Item.tsv']).decode('utf-8-sig');rows=list(csv.reader(io.StringIO(source),delimiter='\t'));items={r[0]:dict(zip(rows[5],r)) for r in rows[6:] if r and r[0]}
generated=W/'client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ActvSlotMachine.cs';code=generated.read_text(encoding='utf-8-sig')
assert 'var o = string.Intern(reader.ReadString());' in code and 'tmpSymbolDKs.Add(o);' in code and 'SymbolDKs = tmpSymbolDKs.ToArray();' in code
receipt={'raw_tsv_value':raw,'converter':'FieldTypes.List(FieldTypes.Str())，通过官方ExportTable入口初始化','converter_result':v,'length':6,'empty_positions_one_based':[2,3,5],'registered_dependency_keys':sorted(getDependResConfigs()),'protobuf_roundtrip_same':True,'fallback_items':[{k:items[str(n)][k] for k in ['ID','Name','DK_Icon']} for n in [19003,11004,52003]],'FieldTypes_sha256':hashlib.sha256((T/'export_types/FieldTypes.py').read_bytes()).hexdigest(),'RowObjTransform_sha256':hashlib.sha256((T/'export_types/RowObjTransform.py').read_bytes()).hexdigest(),'CSharp_reader_sha256':hashlib.sha256(generated.read_bytes()).hexdigest(),'CSharp_reader_rule':'case130逐个ReadString后无条件Add，最后ToArray，不过滤空串；源码静态核对，非Unity实机结果','format_contract':'TSV连续逗号表达空元素，不写减号或字面双引号；客户端按原下标读取，null/empty回落对应Item.DKIcon，禁止过滤空元素造成错位。'}
(O/'官方转换器空位实测.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False))
