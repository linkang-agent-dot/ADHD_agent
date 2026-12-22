"""Fresh documentation handoff verification, distinct from product release."""
from pathlib import Path
import json,hashlib,datetime,subprocess
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=R/'单币价值_2041'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
audit=json.loads((O/'独立数值复查.json').read_text(encoding='utf-8'))
qa=json.loads((E/'单币价值_浏览器验收/浏览器验收.json').read_text(encoding='utf-8'))
model=json.loads((O/'单币三口径_计算结果.json').read_text(encoding='utf-8'))
assert sum(x['passed'] for x in audit['checks'])==9 and len(audit['checks'])==10
assert len(audit['blocking_failures'])==1 and audit['checks'][0]['passed'] is False
assert sha(O/'独审正文_15451字.md')==audit['artifacts']['正文SHA256']
assert sha(O/'单币三口径_计算结果.json')==audit['artifacts']['模型SHA256']
before=(O/'独审正文_15451字.md').read_text(encoding='utf-8');after=(O/'单币价值_正文.md').read_text(encoding='utf-8')
cut='独立复查与网页验收：';assert before.split(cut)[0]==after.split(cut)[0]
assert all(x in after for x in audit['human_review'])
assert after in (E/'数值配置_v1说明.md').read_text(encoding='utf-8')
assert qa['htmlSHA256']==sha(E/'数值配置_v1说明.html') and len(qa['checks'])==24
assert all(x['passed'] for x in qa['checks']) and not qa['javascriptErrors'] and not qa['externalRequests']
assert qa['isolatedSingleFile'] and qa['keyboardPassed'] and qa['printAllPanels']==12
s=BeautifulSoup((E/'数值配置_v1说明.html').read_text(encoding='utf-8'),'html.parser')
assert s.select('[role=tab]')[0]['id']=='tab-11' and s.select('[role=tabpanel]')[0]['id']=='panel-11'
assert s.select_one('#tab-11')['aria-selected']=='true' and not s.select_one('#panel-11').has_attr('hidden')
assert len(s.select('#coin-historical-notices aside'))==2
assert 'ActvBP__ActvBP' not in s.select_one('#panel-11').get_text()
W='D:/X3Worktrees/bf-slot-df-b776-20261105'
def git(*args):return subprocess.check_output(['git','-C',W,*args]).decode().strip()
assert git('branch','--show-current')=='feature/bf-slot-v1-df-20261105'
assert git('rev-parse','HEAD')==model['slot_ref'] and not git('status','--porcelain')
files=[E/'数值配置_v1说明.html',E/'数值配置_v1说明.md',O/'单币价值_正文.md',O/'单币三口径_计算结果.json',O/'独审正文_15451字.md',O/'独立数值复查.json',O/'独立数值复查摘要.md',O/'往期全来源_条件样本.md',O/'README.md',E/'单币价值_浏览器验收/浏览器验收.json']
result={'created_at':datetime.datetime.now().astimezone().isoformat(),'goal':'交付单币三口径分析章供讨论；不放行完整数值活动','document_delivered':True,'product_release_allowed':False,'independent_numeric_passed':'9/10','remaining_release_blockers':audit['blocking_failures'],'known_material_ROI_lower_bounds':[5.415431862184012,5.266373314157421],'HTML_SHA256':qa['htmlSHA256'],'browser_states_passed':24,'print_panels':12,'single_file_isolated':True,'keyboard_navigation':True,'javascript_errors':[],'external_requests':[],'manual_visual_review':['coin_top_1440.png','coin_top_390.png','coin_return_1440.png','coin_chart_1440_left.png','coin_chart_390_left.png','coin_chart_390_right.png'],'audited_numerical_body_unchanged':True,'all8_human_review_verbatim':True,'slot_ref':model['slot_ref'],'reference_ref':model['reference_ref'],'game_WT_clean':True,'TSV_or_code_changes':0,'commit_push_merge_deploy_this_task':False,'export_compile_tests_rerun_this_task':False,'BP_A_B_selected':False,'artifact_SHA256':{str(p.relative_to(R)):sha(p) for p in files},'next':['leader确认整活动ROI目标范围及未知独立价值','用户选择BP/累充供币方案后再重算及脚本重放TSV','共享环境、14冲突及运行测试继续由leader排期']}
(O/'最终交付核对.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('COIN_DOCUMENT_DELIVERED; HTML24/24; numerical9/10; complete-activity ROI blocked;',qa['htmlSHA256'])
