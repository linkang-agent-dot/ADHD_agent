"""Close the draft handoff only after official review and fresh HTML checks."""
from pathlib import Path
from collections import Counter
import json,hashlib,csv,subprocess,datetime,shutil
R=Path(__file__).resolve().parents[1];O=R/'外部供币_BP与累充_2039';E=R/'数值配置_v1_1502';C=O/'配置审查_推荐A'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rows=[]
for n in range(1,5):rows.extend(csv.DictReader((C/f'ledger_part{n}.csv').open(encoding='utf-8-sig')))
assert len(rows)==446 and all(r['结论'] in ['通过','不通过','不适用'] and len(r['证据'])>=8 for r in rows)
log=O/'配置台账verify.log';p=subprocess.run(['python','-X','utf8',r'C:\Users\linkang\.claude\skills\x3-config-review\scripts\verify_ledger.py',str(C)],capture_output=True)
log.write_bytes(p.stdout+p.stderr);assert p.returncode==0 and '✅ 台账完整' in p.stdout.decode('utf-8')
cfg=Counter(r['结论'] for r in rows);failed=[r for r in rows if r['结论']=='不通过']
fix=json.loads((O/'规则修复增量复核.json').read_text(encoding='utf-8'))
mail_fix=json.loads((O/'补发回收修复增量复核.json').read_text(encoding='utf-8'));assert mail_fix['result']['attempt4_source_SHA_and_generated_mapping_verified'] and mail_fix['result']['all_24_conditional_serial_orders_no_double_compensation']
numeric=json.loads((O/'独立数值复查.json').read_text(encoding='utf-8'));assert sum(c['passed'] for c in numeric['checks'])==9
numeric_delta=json.loads((O/'独立数值复查_回收差量.json').read_text(encoding='utf-8'));assert numeric_delta['prior_conclusion']['still_applicable'] and numeric_delta['diff_scope']['passed'] and numeric_delta['mathematical_invariants']['passed']
browser=json.loads((E/'BP累充草案_浏览器验收/浏览器验收.json').read_text(encoding='utf-8'));assert browser['htmlSHA256']==sha(E/'数值配置_v1说明.html');assert len(browser['checks'])==22 and not browser['javascriptErrors'] and not browser['externalRequests']
assert browser['printAllPanels']==11 and browser['isolatedSingleFile'] and browser['keyboardPassed']
plans={}
for key in ['A','B']:
 d=O/f'方案{key}';source=json.loads((d/'最终源文件导表核对.json').read_text(encoding='utf-8'));w=Path(json.loads((d/'配置草案.json').read_text(encoding='utf-8'))['wt'])
 git=lambda *args:subprocess.check_output(['git','-C',str(w),*args]).decode().strip()
 assert source['commit']==git('rev-parse','HEAD') and not git('status','--porcelain')
 for rel,digest in source['export']['input_hashes'].items():assert sha(w/rel)==digest
 plans[key]=source
baseline=Path('D:/X3Worktrees/bf-slot-config-df-20261106');base='1fd081fd97f1aa3d915ea59d645035434d4381d0'
assert subprocess.check_output(['git','-C',str(baseline),'rev-parse','HEAD']).decode().strip()==base
assert not subprocess.check_output(['git','-C',str(baseline),'status','--porcelain']).strip()
remote=subprocess.check_output(['git','-C',r'C:\x3-project','ls-remote','origin','refs/heads/feature/bf-slot-config-v2-dev_festival-20261106','refs/heads/draft/bf-slot-bp-cum-plan-a-20261106','refs/heads/draft/bf-slot-bp-cum-plan-b-20261106']).decode().strip();assert remote==base+'\trefs/heads/feature/bf-slot-config-v2-dev_festival-20261106'
ticket=R.parents[1]/'iGame提单总表_20261103.md';assert ticket.exists();txt=ticket.read_text(encoding='utf-8');assert all('|'+str(i)+'|' in txt for i in [103794,103795])
record={'created_at':datetime.datetime.now().astimezone().isoformat(),'status':'local_drafts_for_user_choice_not_release','baseline_mr':5229,'baseline_commit':base,'baseline_clean_unchanged':True,'remote_branch_readback':remote,'plans':plans,'configuration_review':{'scope':'RecommendedA five AOs; original numeric ref plus text-only repair delta','original_ref':'2ff43907a613f41d0e453b92595e5ff2df619c0a','rows':446,'counts':dict(cfg),'verify_complete':True,'verify_log':str(log),'independent_rule_fix':str(O/'规则修复增量复核.json'),'all_rules_passed':False,'alternateB_full_checklist_review':False},'numerical':{'passed':9,'total':10,'complete_roi':'cannot_verify','report':str(O/'独立数值复查.json')},'browser':browser,'artifact_sha256':{str(p.relative_to(R)):sha(p) for p in [E/'数值配置_v1说明.html',E/'数值配置_v1说明.md',O/'02_老虎机BP与专属累充_两方案待审.md',O/'两方案_精确采购与供币模型.json',O/'独立数值复查.json']},'igame_todo':{'path':str(ticket),'sha256':sha(ticket),'new_ao':[103794,103795],'actual_submissions':0},'pushed':False,'merged':False,'deployed':False,'runtime_verified':False,'new_cs_compile_claim':False,'continuous_recording':False,'next':['用户选择A/B及BP完成目标和通用白名单','补服务端BuyLv拒绝及结束补发回收次序','配套507/508/协议/满级停售与UI资源由ed整合验收','固定新AO同服同秒窗口并实际提iGame单','补完整价值与人群需求数据，不能作为发布放行']}
record['configuration_review']['scope']='RecommendedA five AOs; frozen numeric ref plus rule-text and three own-AO recycle-cell repairs'
record['configuration_review']['independent_mail_fix']=str(O/'补发回收修复增量复核.json')
record['numerical']['latest_delta_report']=str(O/'独立数值复查_回收差量.json')
record['conditions']=['all same-currency consuming AOs on same SID/schema and end second','no early individual child shutdown while main consumption is active','no full ROI or runtime release approval']
record['next'][1]='补服务端BuyLv拒绝/有效耗币计分，并实测同秒关期、禁止提前单关与508补发接入'
record['artifact_sha256'].update({str(p.relative_to(R)):sha(p) for p in [O/'独立数值复查_回收差量.json',O/'补发回收修复增量复核.json',O/'配置审查_问题处置.md',O/'配置审查汇总.json']})
(O/'草案交付核对.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
for filename in ['最终交付核对.json','说明页生成回执.json']:
 p=E/filename;j=json.loads(p.read_text(encoding='utf-8'));backup=O/(p.stem+'_1fd基线_历史.json')
 if not backup.exists():shutil.copyfile(p,backup)
 j['artifact_status']='historical_v1_baseline_before_BP_chapter; original artifact hashes remain historical'
 j['current_bp_draft_receipt']=str(O/'草案交付核对.json');j['current_html_sha256']=sha(E/'数值配置_v1说明.html');j['bp_draft_not_in_mr_5229']=True
 p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
print('DRAFT_HANDOFF_VERIFIED',dict(cfg),'numeric9/10','HTML22states','baseMRunchanged','no_push_or_deploy')
