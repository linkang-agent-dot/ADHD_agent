"""Verify the delivered box-method chapter; no product-release implication."""
from pathlib import Path
from bs4 import BeautifulSoup
import json,hashlib,datetime,subprocess
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=R/'福箱期望返还_2042'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((O/'独立数值复查.json').read_text(encoding='utf-8'));d=json.loads((O/'福箱对老虎机_期望返还测算.json').read_text(encoding='utf-8'));q=json.loads((E/'福箱期望返还_浏览器验收/浏览器验收.json').read_text(encoding='utf-8'))
assert len(a['checks'])==10 and sum(x['passed'] for x in a['checks'])==9 and len(a['blocking_failures'])==1
assert sha(O/'福箱对老虎机_期望返还测算.json')==a['artifacts']['模型SHA256']
assert sha(O/'独审正文_15867字.md')==a['addendum']['最新正文SHA256']
before=(O/'独审正文_15867字.md').read_text(encoding='utf-8');now=(O/'福箱逐项对标_主文.md').read_text(encoding='utf-8');pending='本轮独立复查进行中；旧9/10只覆盖上一轮三账，不冒称新候选已验收。\n'
assert before.endswith(pending) and now.startswith(before[:-len(pending)])
assert all(x in now for x in a['human_review']) and now in (E/'数值配置_v1说明.md').read_text(encoding='utf-8')
assert q['htmlSHA256']==sha(E/'数值配置_v1说明.html') and len(q['checks'])==24 and all(x['passed'] for x in q['checks'])
assert q['keyboardPassed'] and q['isolatedSingleFile'] and q['printAllPanels']==12
assert not q['externalRequests'] and not q['javascriptErrors']
s=BeautifulSoup((E/'数值配置_v1说明.html').read_text(encoding='utf-8'),'html.parser');t=s.select_one('#panel-11').get_text()
assert s.select('[role=tab]')[0]['id']=='tab-11' and not s.select_one('#panel-11').has_attr('hidden')
assert all(x in t for x in ['24钻','351.653680','389.696791','9.7622%','1.214559168','729.65'])
assert json.loads(s.select_one('#box-ev-data').string)==d
assert len(s.select('#coin-historical-notices aside'))==2
for p in [R/'README.md',E/'README.md',E/'决策记录_按模块.md',E/'换皮清单.md']:
 z=p.read_text(encoding='utf-8');assert z.index('<!-- box-ev-handover -->')<z.index('<!-- coin-unit-handover -->') and '<details><summary>20:41三账旧主写法' in z
W='D:/X3Worktrees/bf-slot-df-b776-20261105'
def git(*args):return subprocess.check_output(['git','-C',W,*args]).decode().strip()
assert git('branch','--show-current')=='feature/bf-slot-v1-df-20261105' and git('rev-parse','HEAD')==d['slot_ref'] and not git('status','--porcelain')
files=[E/'数值配置_v1说明.html',E/'数值配置_v1说明.md',O/'福箱逐项对标_主文.md',O/'福箱对老虎机_期望返还测算.json',O/'独审正文_15867字.md',O/'独立数值复查.json',O/'独立数值复查摘要.md',O/'README.md',E/'福箱期望返还_浏览器验收/浏览器验收.json']
result={'created_at':datetime.datetime.now().astimezone().isoformat(),'goal':'20:42用户补充：福箱既有算法、期望返还主表、逐项差额及对齐参数','document_delivery_complete':True,'complete_activity_release_allowed':False,'independent_review':'9/10; complete activity ROI cannot_verify','main_value_scope':'两边同一24钻勋章有限档共同标尺；非无限可兑现现金','slot_EV_gems':d['slot']['EV_gems'],'box_EV_gems':d['box']['EV_gems'],'slot_vs_box':d['difference'],'candidate_material_weight':d['alignment_candidate']['material_weight_candidate'],'candidate_EV_gems':d['alignment_candidate']['actual']['EV_gems'],'candidate_applied':False,'HTML_SHA256':q['htmlSHA256'],'browser_states':24,'print_panels':12,'keyboard_passed':True,'isolated_single_file':True,'external_requests':[],'javascript_errors':[],'manual_review':['coin_top_1440.png','coin_top_390.png','coin_return_1440.png','coin_chart_1440_left.png','coin_chart_390_left.png','coin_chart_390_right.png'],'audited_body_unchanged_except_append_review':True,'all5_human_review_verbatim':True,'old_2041_main_value_superseded_but_math_kept':True,'legacy4_25_not_hard_activity_limit':True,'current711_full_UI_chain':{'cash':684.90,'entries':3001},'WT_clean_at_fixed_source':True,'config_or_code_changes':0,'commit_push_merge_deploy':False,'export_compile_tests_rerun':False,'sources':{'slot':d['slot_ref'],'reference':d['reference_ref']},'artifacts_sha256':{str(p.relative_to(R)):sha(p) for p in files},'next':['leader向用户讨论保留现池或按共同标尺抬材料并接受额外敞口','待选BP/累充不擅自应用；若改给币或门槛须重算500/800','完整价值、14冲突及共享实测继续协调，不因网页交付而发布放行']}
(O/'最终交付核对.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print('BOX_EV_DOCUMENT_DELIVERED; HTML24/24; numeric9/10; no TSV/code/deploy;',q['htmlSHA256'])
