"""Apply only the user-authorized empty positions in one SymbolDKs cell."""
from pathlib import Path
import subprocess,json,csv,io,hashlib,sys
R=Path(__file__).resolve().parents[1];O=R/'SymbolDKs_三图回落更正_2128';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');BASE='74e274cc5f61acee9473a0a96d2b6db87765d40e'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
assert git('branch','--show-current').decode().strip()=='feature/bf-slot-v1-df-20261105'
assert git('rev-parse','HEAD').decode().strip()==BASE and not git('status','--porcelain').strip()
probe=json.loads((O/'官方转换器空位实测.json').read_text(encoding='utf-8'));path='gdconfig/tsv/ActvSlotMachine__ActvSlotMachine.tsv';p=W/path;raw=p.read_bytes()
rr=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'));assert len(rr)==7 and all(len(x)==16 for x in rr) and rr[5][15]=='SymbolDKs'
old=rr[6][15];before=old.split(',');expected=['DK_img_Activity_slot_symbol_celeste_'+s for s in ['medalbox','skillbook','speedup','medal','herotoken','moonsigil']];assert before==expected
after=before.copy()
for i in [1,2,4]:after[i]=''
value=','.join(after);assert after==probe['converter_result'] and value==probe['raw_tsv_value'] and raw.count(old.encode())==1
result=raw.replace(old.encode(),value.encode(),1);out=list(csv.reader(io.StringIO(result.decode('utf-8-sig')),delimiter='\t'));check=[x.copy() for x in rr];check[6][15]=value;assert out==check
e={'parent':BASE,'branch':git('branch','--show-current').decode().strip(),'path':path,'id':103791,'field':'SymbolDKs','column_zero_based':15,'before_value':old,'after_value':value,'before_array':before,'after_array':after,'length':6,'empty_positions_one_based':[2,3,5],'dedicated_positions_one_based':[1,4,6],'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':hashlib.sha256(result).hexdigest(),'only_one_data_cell_changed':True,'schema_unchanged':True,'all_other_config_code_resource_values_unchanged':True,'fallback_items':probe['fallback_items'],'resource_dependency_count_now':8,'resource_dependency_count_before':11,'UI_contract':'按SymbolItems原序号读6项；位置2/3/5为空串，string.IsNullOrEmpty时回落Item.DKIcon，不过滤/不压缩数组，不用减号或字面双引号。','applied':'--apply' in sys.argv}
if '--apply' in sys.argv:p.write_bytes(result)
(O/('单格更正逐格核对.json' if '--apply' in sys.argv else '修改前计划.json')).write_text(json.dumps(e,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(e,ensure_ascii=False))
