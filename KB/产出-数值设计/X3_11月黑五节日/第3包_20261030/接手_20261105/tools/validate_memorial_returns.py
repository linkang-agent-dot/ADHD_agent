"""Record fresh, source-bound local evidence; runtime stays explicitly pending."""
from pathlib import Path
from collections import Counter
import csv,datetime,hashlib,io,json,re,subprocess,sys
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=E/'纪念卡返场补充';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def txt(p):
 b=p.read_bytes();return b.decode('utf-16') if b.startswith((b'\xff\xfe',b'\xfe\xff')) else b.decode('utf-8-sig')
snap=load(E/'review_snapshot_cards_v2.json');prior=load(E/'review_snapshot_cards_v1.json');ref=snap['review_commit']
changed=[p for p,h in snap['paths'].items() if sha(W/p)!=h];assert not changed,changed
diff=subprocess.check_output(['git','-C',str(W),'diff','--name-only',prior['review_commit'],ref]).decode().splitlines()
assert len(diff)==4 and all(p.endswith('.tsv') for p in diff),diff
alignment=load(E/'数值重算/计算结果.json')['configuration_alignment'];assert alignment['checks']==alignment['passed']==270 and not alignment['failures']
assert len({x['check'] for x in alignment['entries']})==270
p=W/'gdconfig/tsv/i18n/Text__Text.tsv';rows=list(csv.reader(io.StringIO(txt(p)),delimiter='\t'));langs=rows[0][3:19];assert len(langs)==16
live={};counts=Counter()
for row in rows[4:]:
 if not row:continue
 for key in row[0].split('|'):live[key]=row[3:19];counts[key]+=1
tips=load(O/'获取提示修复.json');required=tips['keys']+tips['label_auto_keys']+['Text_ActvExchange_ReturningCommemorativeCards','Text_ActvExchange_MemorialCard_MaxLevel']
for key in required:assert counts[key]==1 and len(live[key])==16 and all(live[key]),key
for key in tips['keys']:assert '返场' in live[key][0],key
for key in tips['label_auto_keys']:assert live[key][0]=='返场纪念卡'
server=O/'server_compile_cards.log';s=txt(server);assert re.search(r'0 个错误',s) and re.search(r'129 个警告',s)
tests=O/'slot_tests_cards.log';s=txt(tests);assert '通过:    44' in s and '失败:     0' in s
client_dir=O/'client_offline';result=load(client_dir/'GameMainLogic/result.json');assert result['compiled'] and result['exit_code']==0 and not result['errors'] and result['source_count']==7452
assert result['tree']==prior['tree']
log=client_dir/'GameMainLogic/compile.log';s=txt(log);warnings=Counter(re.findall(r'\bwarning ([A-Z]+\d+)',s))
assert not re.search(r'\berror [A-Z]+\d+',s) and not any(k in warnings for k in ['CS8032','CS8784','CS8785'])
receipt={'created_at':datetime.datetime.now().astimezone().isoformat(),'compiled_source_ref':prior['review_commit'],'final_config_ref':ref,'compiled_tree':result['tree'],
 'source_count':7452,'exit_code':0,'errors':0,'warnings':sum(warnings.values()),'warning_codes':dict(warnings),'generator_load_errors':0,
 'source_equivalence':{'diff_to_final':diff,'CSharp_changes':0,'asmdef_changes':0},'dependency_reuse_evidence':load(client_dir/'input_manifest.json')['dependency_source_comparison'][1:],
 'log':str(log),'log_sha256':sha(log),'rsp_sha256':result['rsp_sha256'],'Unity_connected':False,'shared_workspace_written':False,'runtime_verified':False}
(client_dir/'offline_compile_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
export=E/'export_attempt8.log';s=txt(export);assert 'TASK_EXPORT_FINISHED' in s and 'numeric_v1_1502_cards_attempt8' in s and 'protoc 编译成功' in s and 'generate localization bytes success.' in s
assert (Path('D:/X3Export/slot-df-20261105/numeric_v1_1502_cards_attempt8/official_export')).is_dir()
export_root=Path('D:/X3Export/slot-df-20261105/numeric_v1_1502_cards_attempt8/official_export')
sys.path.insert(0,str(export_root/'python_pb'))
import ActvExchange_pb2,MemorialCard_pb2,Item_pb2,CustomMessage_pb2
ex=ActvExchange_pb2.CActvExchange();ex.ParseFromString((export_root/'ProtoGen/ActvExchange.bytes').read_bytes())
assert len([x for x in ex.Configs.values() if x.ContentID==103791])==21
card_plan=load(O/'返场配置计划.json')
for c in card_plan['cards']:
 row=ex.Configs[c['exchange_id']];assert (row.ChangeItem,row.ChangeItemNum,row.NeedItem,row.NeedItemNum,row.Limit)==(c['item'],1,3791002,c['price'],c['limit'])
mem=MemorialCard_pb2.CMemorialCard();mem.ParseFromString((export_root/'ProtoGen/MemorialCard.bytes').read_bytes())
for c in card_plan['cards']:assert mem.Configs[c['card']].PropertyGroup==int(c['group'])
export_bytes={}
for name in ['ActvExchange','Item','MemorialCard','MemorialCardLevel']:
 p=export_root/'ProtoGen'/f'{name}.bytes';assert p.stat().st_size>0;export_bytes[str(p)]={'bytes':p.stat().st_size,'sha256':sha(p)}
for lang_i,lang in enumerate(langs):
 p=export_root/'ProtoGen/i18n'/f'{lang}.bytes';v=CustomMessage_pb2.CDictStringStringInnerMessage();v.ParseFromString(p.read_bytes())
 for key in required:assert v.Vals[key]==live[key][lang_i],(key,lang)
 export_bytes[str(p)]={'bytes':p.stat().st_size,'sha256':sha(p),'live_keys_values_equal':len(required)}
out={'snapshot':ref,'source_integrity':{'checked':len(snap['paths']),'changed':changed},'local_export':{'exit_code':0,'log':str(export),'sha256':sha(export),'source_matches_frozen':True,
 'output':str(export_root),'cwd':str(W/'gdconfig/Tools/table_exporter'),
 'command':'X3_SLOT_REPLAY_WT='+str(W)+'; python -X utf8 tools/run_official_export.py numeric_v1_1502_cards_attempt8',
 'bytes_readback':{'shop_rows':21,'new_card_rows':5,'i18n_values_equal':len(required)*16,'artifacts':export_bytes},
 'warnings':[x for x in txt(export).splitlines() if 'warning:' in x][:20],
 'boundary':'Official full local exporter only, no Jenkins/jolt; runtime and some club material checks remain unverified'},
 'server_compile':{'exit_code':0,'errors':0,'warnings':129,'log':str(server),'sha256':sha(server),'same_source_as_final':True},
 'client_offline_compile':receipt,'slot_tests':{'exit_code':0,'passed':44,'failed':0,'total':44,'log':str(tests),'sha256':sha(tests)},
 'numeric_readback':{'passed':270,'total':270,'unique_checks':270},'i18n':{'keys_checked':len(required),'languages':16,'missing':[],'duplicate_keys':[],'live_Text_sha256':sha(p)},
 'max_level_implementation':{'source':'365dc4512f7f254f7f595f77ec4308b7d7c1bf5d','files':5,'static_rule':'actual current level reaches configured maximum; server rejects1043004 before debit','unverified_runtime':True,
 'known_boundaries':['unseen NEW can precede max-level redpoint filter','unused inventory not treated as upgraded level','near-max bulk purchase not truncated']},
 'shared_environment':{'approved':False,'deployed':False,'runtime_verified':False,'continuous_recording':False},'pushed':False,'merged':False,'MR4876':'WIP unchanged'}
(O/'本轮离线验证.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
p=O/'gui-evidence.json';g=load(p);g['build']={'status':'pass','exit_code':0,'path':str(log),'receipt':str(client_dir/'offline_compile_receipt.json')};g['pending_reason']='Leader has not approved shared Unity/3080 window; no runtime or recording results exist.';p.write_text(json.dumps(g,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'snapshot':ref,'source_files':len(snap['paths']),'export':0,'server_errors':0,'server_warnings':129,'client_errors':0,'client_warnings':receipt['warnings'],'unit_tests':'44/44','numeric_readback':'270/270','i18n_keys':len(required),'runtime':False},ensure_ascii=False))
