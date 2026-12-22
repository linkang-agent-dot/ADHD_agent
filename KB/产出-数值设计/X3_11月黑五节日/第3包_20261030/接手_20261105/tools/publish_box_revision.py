"""Publish a test candidate early: two name-only changes, source-bound local export."""
from pathlib import Path
import csv,hashlib,io,json,subprocess,sys
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=E/'P2兑换币宝箱补充';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');BASE='a468cd57b09db3f58e2d42cd0350d6798ca99da0'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(p):return subprocess.check_output(['git','-C',str(W),'show',BASE+':'+p])
snap=load(E/'review_snapshot_box_v1.json');assert not [p for p,h in snap['paths'].items() if sha(W/p)!=h]
delta=subprocess.check_output(['git','-C',str(W),'diff','--name-only',BASE,snap['review_commit']]).decode().splitlines()
assert set(delta)=={'gdconfig/tsv/Item__Item.tsv','gdconfig/tsv/i18n/Text__Text.tsv'}
def parse(b,n):
 a=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'));return a,{x[0]:dict(zip(a[n-1],x)) for x in a[n:] if x and x[0]}
name='gdconfig/tsv/Item__Item.tsv';old,od=parse(blob(name),6);new,nd=parse((W/name).read_bytes(),6)
changes=[(k,c,od[k].get(c,''),nd[k].get(c,'')) for k in set(od)|set(nd) for c in set(od.get(k,{}))|set(nd.get(k,{})) if od.get(k,{}).get(c,'')!=nd.get(k,{}).get(c,'')]
assert changes==[('3791003','Name','星璃勋章宝箱','星璃兑换币宝箱')],changes
def lc(b):
 a=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'));d={}
 for x in a[4:]:
  if x:
   for k in x[0].split('|'):d.setdefault(k,[]).append(x[3:19])
 return a[0][3:19],d
langs,oldtext=lc(blob('gdconfig/tsv/i18n/Text__Text.tsv'));_,newtext=lc((W/'gdconfig/tsv/i18n/Text__Text.tsv').read_bytes())
changed_keys=[k for k in set(oldtext)|set(newtext) if oldtext.get(k)!=newtext.get(k)];assert changed_keys==['TXT_Item_Name_3791003']
assert len(oldtext['TXT_Item_Name_3791003'])==len(newtext['TXT_Item_Name_3791003'])==1
out=Path('D:/X3Export/slot-df-20261105/numeric_v1_1558_exchange_chest_attempt9/official_export');assert out.is_dir()
log=E/'export_attempt9.log';b=log.read_bytes();text=b.decode('utf-16') if b.startswith(b'\xff\xfe') else b.decode('utf-8-sig');assert 'TASK_EXPORT_FINISHED' in text and 'numeric_v1_1558_exchange_chest_attempt9' in text
sys.path.insert(0,str(out/'python_pb'));import CustomMessage_pb2,ActvExchange_pb2
names={}
for i,l in enumerate(langs):
 p=out/'ProtoGen/i18n'/f'{l}.bytes';msg=CustomMessage_pb2.CDictStringStringInnerMessage();msg.ParseFromString(p.read_bytes());assert msg.Vals['TXT_Item_Name_3791003']==newtext['TXT_Item_Name_3791003'][0][i];names[l]={'name':msg.Vals['TXT_Item_Name_3791003'],'bytes_sha256':sha(p)}
msg=ActvExchange_pb2.CActvExchange();msg.ParseFromString((out/'ProtoGen/ActvExchange.bytes').read_bytes());assert len([x for x in msg.Configs.values() if x.ContentID==103791])==21
backup=O/'前版';backup.mkdir(exist_ok=True)
for n in ['数值配置_v1说明.md','数值配置_v1说明.html','verification_numeric_v1.json','最终交付核对.json','README.md']:
 p=E/n;q=backup/n
 if not q.exists():q.write_bytes(p.read_bytes())
v=load(backup/'verification_numeric_v1.json');assert v['snapshot']==BASE
v.update(snapshot=snap['review_commit'],source_integrity={'checked':len(snap['paths']),'changed':[]})
v['export']={'exit_code':0,'log':'export_attempt9.log','output':str(out),'source_ref':snap['review_commit'],'name_values_readback':names,'boundary':'Official full local export only. No game runtime/Unity acceptance.'}
v['compiled_input_equivalence']={'compiled_source_ref':v['compiled_input_equivalence']['compiled_source_ref'],'final_source_ref':snap['review_commit'],'client_cs_asmdef_differences':0,'server_changed_inputs':0,'delta_paths':delta,
 'note':'相对已验证a468仅Item3791003.Name和其16语改名；所有数值、C#/asmdef不变，复用实际编译来源643fc及a468到本ref的输入一致性，不伪称本轮又重编。'}
v['config_review'].update(review_ref=BASE,scope_note='基线a468的433条完整审查。当前两表名称差量已机器验证，新ref独立复查与测试按用户授权并行。',latest_revision_review_complete=False)
v['numeric'].update(review_ref=BASE,scope_note='基线重验9/10；本次实际数值增量0，P2来源/改名专项独审并行中。')
v['box_revision']={'item':3791003,'name':'星璃兑换币宝箱','base_ref':BASE,'delta_paths':delta,'changed_item_cells':changes,'changed_lc_keys':changed_keys,'numerical_delta':0,'new_items':0,'independent_review':'进行中，不挡先交试配','runtime_verified':False}
v['status']='按用户15:58先交宝箱配置与说明：WT已落、官方attempt9 exit0且16语真实bytes正确；新独立复查并行中，完整价值与运行仍未放行。'
(E/'verification_numeric_v1.json').write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
receipt={'snapshot':snap['review_commit'],'base_ref':BASE,'delta_paths':delta,'item_cells':changes,'lc_keys':changed_keys,'names_from_exported_bytes':names,'source_files':len(snap['paths']),
 'all_numeric_fields_unchanged':True,'CSharp_and_asmdef_unchanged':True,'export_exit_code':0,'export_log_sha256':sha(log),'export_output':str(out),'base_config_review':v['config_review'],'independent_review_pending':True,'shared_environment_approved':False,'deployed':False,'pushed':False,'merged':False}
(O/'先交版验证.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'snapshot':snap['review_commit'],'name':'星璃兑换币宝箱','numeric_delta':0,'export':0,'name_languages_verified_in_bytes':16,'independent_review_pending':True,'environment_ready':False},ensure_ascii=False))
