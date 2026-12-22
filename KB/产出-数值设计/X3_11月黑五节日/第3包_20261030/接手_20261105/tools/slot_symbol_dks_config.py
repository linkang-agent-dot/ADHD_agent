"""Append exactly one client resource-array field without changing existing cells."""
from pathlib import Path
import csv,hashlib,io,json,subprocess,sys
R=Path(__file__).resolve().parents[1];O=R/'转轮图案SymbolDKs_2128';O.mkdir(exist_ok=True)
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');BASE='b774acaed823c813b74f1c8769de4ba2e05b662e'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
assert git('branch','--show-current').decode().strip()=='feature/bf-slot-v1-df-20261105'
assert git('rev-parse','HEAD').decode().strip()==BASE and not git('status','--porcelain').strip()
p=W/'gdconfig/tsv/ActvSlotMachine__ActvSlotMachine.tsv';raw=p.read_bytes();rr=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
assert len(rr)==7 and all(len(r)==15 for r in rr) and rr[5][-1]=='DK_SupremeVideo'
d=dict(zip(rr[5],rr[6]));items=[3791003,19003,11004,3791002,52003,3791001]
assert d['ID']=='103791' and list(map(int,d['SymbolItems'].split(',')))==items and d['SymbolCount']=='6'
assert d['SupremeSkinID']=='104404' and d['DK_LegendVideo']=='' and d['DK_SupremeVideo']=='DK_video_celeste_skin04_entrance_sbs'
keys=['DK_img_Activity_slot_symbol_celeste_'+s for s in ['medalbox','skillbook','speedup','medal','herotoken','moonsigil']]
col=['c','string[]','','按SymbolItems从1到6逐项显示；不按RuleSymbolOrder重排','DK_转轮图案六项','SymbolDKs',','.join(keys)]
assert 'SymbolDKs' not in rr[5] and b'\r\n' not in raw and len(raw.splitlines())==len(rr)
result=b'\n'.join(line+b'\t'+col[i].encode('utf-8') for i,line in enumerate(raw.rstrip(b'\n').split(b'\n')))+b'\n'
out=list(csv.reader(io.StringIO(result.decode('utf-8-sig')),delimiter='\t'))
assert len(out)==len(rr) and all(n[:-1]==o for n,o in zip(out,rr)) and all(len(r)==16 for r in out)
# A zero-match exit1 is an explicit paired-resource dependency, not a tool error.
g=subprocess.run(['git','-C',str(W),'grep','-n','-F',*[v for k in keys for v in ['-e',k.removeprefix('DK_')]],BASE,'--','client/Assets/Editor/Config/DisplayKey','client/Assets/Res/Config/DisplayKey'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
assert g.returncode in [0,1]
itemrows=list(csv.reader(io.StringIO(git('show',BASE+':gdconfig/tsv/Item__Item.tsv').decode('utf-8-sig')),delimiter='\t'));im={r[0]:dict(zip(itemrows[5],r)) for r in itemrows[6:] if r and r[0]}
mapping=[{'symbol_index_one_based':i+1,'item_id':item,'item_name':im[str(item)]['Name'],'DK':key} for i,(item,key) in enumerate(zip(items,keys))]
evidence={'parent':BASE,'branch':git('branch','--show-current').decode().strip(),'path':str(p.relative_to(W)).replace('\\','/'),'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':hashlib.sha256(result).hexdigest(),'field':'SymbolDKs','type':'string[]','domain':'c','new_column_index_zero_based':15,'new_proto_tag_expected':16,'schema_column':col[:6],'symbol_mapping':mapping,'RuleSymbolOrder_unchanged':d['RuleSymbolOrder'],'previous_fifteen_columns_unchanged':True,'new_DK_registrations_grep_exit':g.returncode,'new_DK_registration_matches':g.stdout.decode('utf-8',errors='replace'),'resource_owner':'Claude linkang-ed：界面MR注册，须与基座MR配套合入和同批集成导表/打包/实载','applied':'--apply' in sys.argv}
if '--apply' in sys.argv:p.write_bytes(result)
(O/('加列逐格核对.json' if '--apply' in sys.argv else '修改前计划.json')).write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(evidence,ensure_ascii=False))
