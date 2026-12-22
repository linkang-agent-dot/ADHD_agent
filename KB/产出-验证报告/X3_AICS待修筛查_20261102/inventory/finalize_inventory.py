import sys
sys.dont_write_bytecode=True
import pathlib,json,datetime as dt,collections,hashlib
R=pathlib.Path(__file__).parent
def read(n):return json.loads((R/n).read_text(encoding='utf-8-sig'))
def save(n,d):(R/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
d=read('candidates.json');records=d['candidates'];byid={r['ticketId']:r for r in records};att=read('priority6_attachments.json')
reviews=[
('6ae783e8f46a0266109d58a7','Adina Pinball海排名入口显示世界排名','NEEDS_DIRECT_VERIFICATION','无AI号；原话明确重复描述跳转；2图未由本盘点解读。核入口按钮与实际排名类型。'),
('6ae71b2ff46a0266109c560e','分身药剂材料已制作仍不能合成','NEEDS_DIRECT_VERIFICATION','AI-43984，无附件；先核玩家具体配方、材料ID与库存，未判计数或配置错误。'),
('6ae74e9af46a0266109d2492','Stella觉醒完成后皮肤仍锁','NEEDS_DIRECT_VERIFICATION','AI-43994，无附件；需要实际觉醒/解锁条件与玩家状态，未认定同其他锁皮肤案同根因。'),
('6ae6f654f46a0266109b85b4','奇迹商店重置后首次购买前已售罄','NEEDS_DIRECT_VERIFICATION','AI-43974，无附件；核商店重置、库存与购买记录，尚未判BUG。'),
('6ae7d9a3f46a0266109d8dc5','Nightrose至尊套装已得但kiss仍锁','EXISTING_JIRA_FOLLOWUP','AI-44039，精确关联X3NEW-3957处理中；4附件，避免重复建单。Jira状态不代表已修复。'),
('6ae7606ef46a0266109d48b4','高级研究红点但无可点领取按钮','EXISTING_NONBUG_EXPLANATION_NOT_NEW_FIX','AI-44002，精确关联X3NEW-3956。11/2 11:33研发评论说明任务未达标、3000分奖励需向右滑，并点名本玩家同因；这是Jira说明，不冒充本盘点独立线上验收。'),
]
priority=[]
for tid,title,decision,note in reviews:
 r=byid[tid]
 priority.append({'ticketId':tid,'ai_keys':r['ai_keys'],'user_id':r['user_id'],'server_id':r['server_id'],'title_for_review':title,'inventory_disposition':decision,'note':note,'player_messages':r['player_messages'],'linked_X3NEW':r['linked_X3NEW'],'raw_messages_file':r['raw_messages_file'],'attachments_original':r['attachments'],'local_attachments':[x for x in att['read_only_downloads'] if x['ticketId']==tid],'AI_summary_separate':r['AI_summary_separate'],'new_bug_confirmed':False})
save('priority6_review.json',{'purpose':'分派核查而非BUG数量；4项待核、1项已有Jira跟进、1项已有明确非缺陷说明','items':priority})
secondary=[]
def secondary_item(tid,title,indices,note):
 r=byid[tid];ps=r['player_messages'];return {'ticketId':tid,'AI':r['ai_keys'],'user_id':r['user_id'],'server_id':r['server_id'],'secondary_issue_title':title,'original_player_messages':[ps[i] for i in indices],'attachments':r['attachments'],'note':note,'main_regatta_issue_excluded':True,'new_bug_confirmed':False,'raw_messages_file':r['raw_messages_file']}
secondary.append(secondary_item('6ae76dd1f46a0266109d5006','黑市任务计数器／3级图纸无法领取',[5,6,7,8],'原话明确另一问题；2图是黑市截图（此前直接看图调查已确认），本盘点保留原件但未再看图。不预设计数器与图纸是两个独立BUG。'))
secondary.append(secondary_item('6ae77bd5f46a0266109d55c5','海上旅行滚动公告持续遮挡任务区域',[0],'同句称无法截图，因滚动公告持续覆盖屏幕这部分；按界面体验线索独立保留，不因购买次数正常就丢掉。'))
secondary.append(secondary_item('6ae49652f46a026610972a68','维护后模型替换／发消息及驻防成员列表异常',[1],'原单主诉远航入口已在既有调查；其他症状不得用远航领奖恢复代替验收。这里保留副诉求，不重做根因判断。'))
save('known8_secondary_issues.json',{'reviewed_known8_ticket_ids':d['coverage']['known8_complete_ticket_ids'],'known8_main_regatta_cases_not_new':True,'secondary_issue_entries':secondary,'entries_not_independent_bug_count':True})
stats={'new_shortlisted_tickets':d['coverage']['new_candidates'],'known8_reviews':8,'new_candidates_with_existing_jira_association':sum(bool(r['linked_X3NEW']) and not r['known8_main_issue_excluded'] for r in records),'candidate_chat_status_counts':dict(collections.Counter(r['ticket_status'] for r in records)),'priority6_direct_followup':4,'priority6_existing_jira':1,'priority6_existing_nonbug_explanation':1,'confirmed_new_bugs_this_inventory':0,'all_attachments_metadata_count':sum(len(r['attachments']) for r in records),'priority_attachments_downloaded':att['downloaded']}
conclusion={'phase':'bounded_inventory_complete_followup_ready','goal':'找出旧8张以外X3反馈中需继续核查与已有关联的项目，不能把AI标签当确诊。','coverage':d['coverage'],'counts':stats,'conclusion':'147是扩展范围筛出的工单数，不能当147个BUG。六项优先线索已按4待核／1已有Jira／1已有非缺陷说明分开；本盘点没有新增确诊BUG。','priority6_file':'priority6_review.json','all_candidates_file':'candidates.json','known8_secondary_file':'known8_secondary_issues.json','short_report':'findings.md','jira_index_reused_read_only':str(R.parent/'jira_index'/'index.json'),'actual_changes':'仅inventory本地原件、索引和报告；没有业务代码/配置/生产/Jira变更、没有外发、没有loop/main/step/decide、没有全局状态修改。','next_step':'root按priority6_review把4项未有关联的明确原话线索分派源码/状态核查；Nightrose沿3957跟进；高级研究保留3956非缺陷说明，避免重复列待修。已知8单副诉求另按known8_secondary_issues核查。','verification':['prodJWT101/game1090/region201存在且未过期已先验，未输出凭证。','10页每页100，1000独立ticket，最后一页仍满；988单更新时间在近72h，非全历史。','155候选会话全部只读回拉成功，最多4并行；原话/附件/AI摘要分离。','六项优先原件索引完整，7附件下载成功并有SHA256；本盘点未用AI图像概述作事实。','407张Jira独立索引只读交叉，关联是证据链接，不是线上修复验收。']}
files=['coverage.json','candidates.json','shortlist.json','review_digest.json','priority6.json','priority6_review.json','priority6_attachments.json','known8_secondary_issues.json','evidence_manifest.json']
conclusion['evidence_files']=[{'file':n,'sha256':hashlib.sha256((R/n).read_bytes()).hexdigest()} for n in files]
save('conclusion.json',conclusion)
(R/'findings.md').write_text('''# X3 AICS 本轮只读盘点

受众重要关心的是：旧8单之外哪些值得继续查、哪些已有关联、哪些不应重复算待修。

本轮没有新增确诊BUG。10页共1000张独立工单中，按BUG标签或可见玩家异常原话筛出155张并回拉全部原话：147张扩展范围候选、8张既有单副诉求复核。**147是筛选工单数，不是147个BUG。**

优先6项已可直接分派，见`priority6_review.json`：

|项目|玩家/服|现状|
|---|---|---|
|弹珠Sea Ranking点入World Ranking，无AI号|1859440/2110|原话明确，2图已保存，待源码/实际入口核查|
|AI-43984 分身药剂材料已做仍不能合成|2874315/2940|无附件、未匹配既有Jira，待核实际配方/库存|
|AI-43994 Stella觉醒完成皮肤仍锁|2396896/2490|无附件、未匹配既有Jira，待核状态/条件|
|AI-43974 奇迹商店刚重置首次买前已售罄|2716328/2790|无附件、未匹配既有Jira，待核库存/重置记录|
|AI-44039 Nightrose套装有但kiss锁|2623769/2690|已有X3NEW-3957处理中，4图已保存，沿原单跟进|
|AI-44002 高级研究红点无领取按钮|2682885/2750|已有X3NEW-3956，研发11/2 11:33明确非缺陷并点名同因；保留说明，不重复当待修|

上述说明来自玩家原话与独立Jira索引交叉；本盘点不冒充源码根因调查或生产恢复验收。7个优先附件均已下载，路径/原URL/消息ID/哈希见`priority6_attachments.json`。完整原话按`messages/<完整ticketId>.json`保存；`candidates.json`将原话与AI摘要分开。

既有8单没有整张丢弃：AI-44008另报黑市任务计数器/3级图纸无法领（原2图），AI-44016另报滚动公告遮挡区域，AI-43823另含模型/聊天/驻防成员列表异常。见`known8_secondary_issues.json`，条目不等于独立BUG数。

范围与遗漏：近72小时起点2026-10-30 11:44:33北京时间，同时覆盖列表中较早未结BUG。列表创建时间与更新时间混排，没有见旧创建日就停；达到10页/1000元数据上限，末页仍满。不能宣称全历史穷尽；第11页以后、没有BUG标签且末条非玩家异常的工单可能漏掉。1000中988张更新时间落近72h。只对155张客观缩选会话取原话，附件共204个仅保留元数据，本次下载7个优先附件，未用AI截图描述替代看图。

只新增本inventory目录原件和报告；没有改生产/业务配置/Jira，没有发消息，没有启动自动loop或修改全局state。后续入口为`conclusion.json`，先分派4项未有关联的具体线索，已有Jira和非缺陷说明分别处理。
''',encoding='utf-8')
assert len(priority)==6 and len(att['read_only_downloads'])==7 and all(x['downloaded'] for x in att['read_only_downloads'])
assert all((R/r['raw_messages_file']).exists() for r in records)
print(json.dumps({'conclusion':str(R/'conclusion.json'),'counts':stats,'validation':'PASS_ALL_155_RAW_AND_7_ATTACHMENTS'},ensure_ascii=False))
