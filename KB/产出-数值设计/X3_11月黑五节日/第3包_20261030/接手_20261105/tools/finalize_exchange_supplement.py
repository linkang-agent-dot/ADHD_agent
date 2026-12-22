"""Close the exchange-only revision from current evidence, retaining all prior artifacts."""
from pathlib import Path
from collections import Counter
import csv,datetime,hashlib,json,shutil,subprocess,zipfile
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=E/'兑换丰富度补充';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
snapshot=load(E/'review_snapshot_v5.json');ref=snapshot['review_commit']
assert all(sha(W/p)==h for p,h in snapshot['paths'].items()),'WT changed since review snapshot'
assert subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD']).decode().strip()==snapshot['head_unchanged']
assert load(O/'编译输入一致性.json')['changed_paths']==['gdconfig/tsv/ActvExchange__ActvExchange.tsv']
model=load(E/'数值重算/配置读回对齐.json');assert model['checks']==model['passed']==265
depth=load(O/'兑换丰富度与池深.json');assert depth['slot_snapshot']==ref and depth['all_rows']==16
reviewdir=E/'配置审查_兑换补充_最终';ledgers=[]
for p in sorted(reviewdir.glob('ledger_part*.csv')):
 with p.open(encoding='utf-8-sig',newline='') as f:ledgers.extend(csv.DictReader(f))
assert len(ledgers)==433 and all(x['结论'] in ['通过','不通过','不适用'] and x['证据'] for x in ledgers)
q=subprocess.run(['python','-X','utf8',r'C:\Users\linkang\.claude\skills\x3-config-review\scripts\verify_ledger.py',str(reviewdir)],capture_output=True)
text=(q.stdout+q.stderr).decode('utf-8',errors='replace');(E/'verify_exchange_ledger.log').write_text(text,encoding='utf-8')
assert q.returncode==0 and '✅' in text
counts=dict(Counter(x['结论'] for x in ledgers));export=(E/'export_attempt6.log').read_text(encoding='utf-8-sig')
assert all(x in export for x in ['protoc 编译成功','generate localization bytes success.','TASK_EXPORT_FINISHED'])
independent=load(O/'独立复核_最终.json');assert independent['snapshot']==ref and independent['passed']==9 and independent['total']==10
v=load(O/'补充前说明/verification_numeric_v1.json');v.update(snapshot=ref)
v['source_integrity']={'checked':len(snapshot['paths']),'changed':[]}
v['export']={'exit_code':0,'log':'export_attempt6.log','output':'D:/X3Export/slot-df-20261105/numeric_v1_1502_exchange_sink_attempt6/official_export',
 'warnings':[x for x in export.splitlines() if 'WARN' in x or 'warning:' in x][:20],'boundary':'导表非Unity运行/资源实载验收'}
v['compiled_input_equivalence']['exchange_delta_proof']='兑换丰富度补充/编译输入一致性.json'
v['compiled_input_equivalence']['note']='新版本相较已编译0fa仅一张兑换TSV变更，全部C#/asmdef编译输入完全一致，复用两端0错及44/44证据；未重复声称本轮重编译。'
v['config_review']={'ledger_complete':True,'verify':'✅','rows':433,'counts':counts,'log':'verify_exchange_ledger.log','all_checks_passed':False,'dir':'配置审查_兑换补充_最终'}
v['numeric']={'readback':'265/265','base_self_check':'50/50，既有价值模型','independent':'9/10','blockers':1,'all_activity_ROI_verified':False,'report':'兑换丰富度补充/独立复核_最终.json'}
v['exchange_revision']={'rows':16,'distinct_items':15,'categories':8,'finite_depth':120848,'core_depth':43600,'unlimited_sink':'3791016:1 medal→11001×1, Limit0, Sort1','same_unit_value_as_existing_recovery':True,'source_box_ref':depth['source_ref_current_box']}
v['status']='兑换丰富度补充配置及离线证据完成；完整数值验收未通过，真实环境仍待leader批准。'
save(E/'verification_numeric_v1.json',v)
save(E/'独立数值复查_最终.json',independent)
(E/'独立数值复查_最终.md').write_text('# 独立数值复查：兑换补充终版\n\n'+independent['conclusion']+'\n\n'+ '\n'.join('- '+x for x in independent['human_review'])+'\n\n完整逐项结论见同名JSON；不是运行验收。\n',encoding='utf-8')
save(O/'配置未通过索引.json',{'raw_failed_rows':counts.get('不通过',0),'rows':[x for x in ledgers if x['结论']=='不通过']})
save(O/'最终静态核对.json',{'snapshot':ref,'sources_checked':len(snapshot['paths']),'changed':[],'counts':counts,'numeric_readback':'265/265','full_numeric':'9/10','runtime':False,'shared_mutations':False})
# Keep the existing whole-source baseline archive. Only one table is needed to
# reconstruct this revision; this zip is a backup, never a shared-WT installer.
p=W/'gdconfig/tsv/ActvExchange__ActvExchange.tsv';archive=O/'配置增量备份_仅1表_勿覆盖共享.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
 z.write(p,'gdconfig/tsv/ActvExchange__ActvExchange.tsv')
 z.writestr('MANIFEST.json',json.dumps({'snapshot':ref,'baseline':'0fa8458172139cae3740d0982a076b4056c27ac1','only_changed_file':str(p.relative_to(W)),'SHA256':sha(p),'not_installer':True},ensure_ascii=False,indent=2))
with zipfile.ZipFile(archive) as z:assert hashlib.sha256(z.read('gdconfig/tsv/ActvExchange__ActvExchange.tsv')).hexdigest()==sha(p)
print(json.dumps({'ref':ref,'ledger_rows':433,'counts':counts,'numeric':'9/10','sources_checked':len(snapshot['paths']),'runtime':False},ensure_ascii=False))
