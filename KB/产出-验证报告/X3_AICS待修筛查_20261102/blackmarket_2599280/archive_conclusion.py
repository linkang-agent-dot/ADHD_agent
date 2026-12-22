import pathlib,subprocess,json,csv,hashlib,datetime as dt,io
R=pathlib.Path(__file__).resolve().parent;S=R/'source';S.mkdir(exist_ok=True)
REF='4cdbb11f1114365b904bd557a05d15209e4e597b'
paths={
 'server_BlackMarketMeta.cs':'server/GameServer.Hotfix/PlayerMeta/BlackMarketMeta.cs',
 'client_BlackMarketMeta.cs':'client/Assets/Scripts/Entity/Player/BlackMarketMeta.cs',
 'UIBlackMarketWeekTask.cs':'client/Assets/Scripts/UI/BlackMarket/UIBlackMarketWeekTask.cs',
 'UIBlackMarketWeekTask.TaskItem.cs':'client/Assets/Scripts/UI/BlackMarket/UIBlackMarketWeekTask.TaskItem.cs',
 'BlackMarketData.cs':'client/Assets/Scripts/CSShared/Game/DataModel/BlackMarketData.cs',
 'CommonTaskUpdater.cs':'client/Assets/Scripts/CSShared/Game/Task/CommonTaskUpdater.cs',
 'BlackMarketWeekTask.tsv':'gdconfig/tsv/BlackMarketTask__BlackMarketWeekTask.tsv',
 'BlackMarketTask.tsv':'gdconfig/tsv/BlackMarketTask__BlackMarketTask.tsv',
 'Reward.tsv':'gdconfig/tsv/Reward__Reward.tsv',
 'Item.tsv':'gdconfig/tsv/Item__Item.tsv',
 'TimeCycle.tsv':'gdconfig/tsv/TimeCycle__TimeCycle.tsv'}
manifest=[];texts={}
for name,p in paths.items():
 b=subprocess.check_output(['git','-C',r'C:\x3-project','show',REF+':'+p]);(S/name).write_bytes(b);texts[name]=b.decode('utf-8-sig')
 manifest.append({'ref':REF,'path':p,'snapshot':'source/'+name,'sha256':hashlib.sha256(b).hexdigest()})
def table(n):
 a=list(csv.reader(io.StringIO(texts[n]),delimiter='\t'));h=a[5];return [dict(zip(h,r)) for r in a[6:] if r and r[0].isdigit()]
tasks=table('BlackMarketTask.tsv');groups=table('BlackMarketWeekTask.tsv');rewards=table('Reward.tsv');items=table('Item.tsv');cycles=table('TimeCycle.tsv')
group301=[{k:v for k,v in r.items() if k and v} for r in tasks if r['TaskGroup']=='301']
assert len(group301)==12
g=next(r for r in groups if r['TaskGroup']=='301');assert g['WeekTaskCount']=='9' and g['WeekTaskReward']=='5014059'
reward=next(r for r in rewards if r.get('RewardID')=='5014059');assert reward['ItemID']=='160303'
item=next(r for r in items if r['ID']=='160303');assert item['Name']=='Ⅲ阶船只装备蓝图'
assert 'BmTaskState.CanClaim or BmTaskState.Claimed' in texts['server_BlackMarketMeta.cs'] and 'BmTaskState.CanClaim or BmTaskState.Claimed' in texts['client_BlackMarketMeta.cs']
assert 'CompleteTaskCount < weekTaskCfg.WeekTaskCount' in texts['server_BlackMarketMeta.cs']
assert 'CompleteTaskCount >= weekTaskCfg.WeekTaskCount' in texts['UIBlackMarketWeekTask.cs']
assert 'weekRewardClaimed = false;' in texts['BlackMarketData.cs'] and 'taskDatas.Clear();' in texts['BlackMarketData.cs']
anchor_terms={
 'server_BlackMarketMeta.cs':['public int CompleteTaskCount','public ErrorCode ClaimTaskReward','public ErrorCode ClaimWeekTaskReward','CompleteTaskCount <','data.state = BmTaskState.Claimed','private void OnRefreshNewBlackMarket(','private void Refresh()','Data.Clear();','public void SetTaskProgress'],
 'client_BlackMarketMeta.cs':['public int CompleteTaskCount','private void OnBmTaskUpdateDataNtf','public ErrorCode CheckCanClaimWeekTaskReward'],
 'UIBlackMarketWeekTask.cs':['var isFinished =','mBtnWeekLocked.SetActive','mBtnWeekClaim.SetActive','mTextSlider.text'],
 'UIBlackMarketWeekTask.TaskItem.cs':['case BmTaskState.CanClaim','case BmTaskState.Claimed','mTextProgress.text'],
 'BlackMarketData.cs':['public void Clear()','weekRewardClaimed = false;','taskDatas.Clear();'],
 'CommonTaskUpdater.cs':['private void ModifyTaskProgress','newProgress = taskCfg.Count;']}
anchors=[{'snapshot':'source/'+name,'line':i,'text':line.strip()} for name,terms in anchor_terms.items() for i,line in enumerate(texts[name].splitlines(),1) if any(t in line for t in terms)]
jira_path=R.parent/'jira_index'/'index.json';jd=json.loads(jira_path.read_text(encoding='utf-8-sig'))
jira_matches=[{k:x.get(k) for k in ['key','summary','status','resolution','url']} for x in jd['issues'] if any(w in x.get('summary','') for w in ['黑市','黑市场'])]
same_uid=[{k:x.get(k) for k in ['key','summary','status','resolution','url']} for x in jd['issues'] if '2599280' in x.get('user_ids',[])]
pics=json.loads((R/'attachment_manifest.json').read_text(encoding='utf-8'))
assert all(hashlib.sha256((R/x['file']).read_bytes()).hexdigest()==x['sha256'] for x in pics)
def save(n,x):(R/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
save('source_manifest.json',manifest);save('source_anchors.json',anchors)
save('configuration_chain.json',{'weekly_group_103':g,'task_group301_tasks':group301,'reward_group5014059':{k:v for k,v in reward.items() if k and v},'item160303':{k:v for k,v in item.items() if k in ['ID','Name','Type','Quality','GoodsQuality']},'time_cycle':next(r for r in cycles if r['ID']=='61003'),'group_inference':'原图深渊秘宝×5出售行在现配置中唯一匹配task2312/group301，故103为最匹配组；未直接读取玩家groupCfgId，不将它当运行时存档。'})
result={
 'goal':'独立筛查AI44008中的黑市周常计数/III图纸领取反馈是否为待修BUG，直接看原图并核对规则。',
 'verified_at':dt.datetime.now().astimezone().isoformat(),
 'ticket':'AI-44008','ticket_id':'6ae76dd1f46a0266109d5006','player':'2599280','server':'2660',
 'classification':'原图表现为正常机制；声称一个多月无法领取的历史故障仍待证',
 'confirmed_bug':False,'include_in_confirmed_repair_list':False,
 'summary':'两图是同一8/9周任务界面：3项由可领变已领，而周计数仍8/9，符合完成时已计数、领取不重复加的源码规则；III周大奖须完成9项，8项时灰色正确。不能用这两图确认计数丢失或领取故障。',
 'original_images_read_directly':[
  {'file':'1000275082.jpg','uploaded_bjt':'2026-11-02 02:44:03.790+08:00','top':{'completed_tasks':8,'required_tasks':9,'weekly_prize':'紫色III卷轴×1','claim_button':'灰色'},'visible_rows':[{'description':'鉴定300次','progress':'300/300','state':'绿色可领取'},{'description':'海洋遗产≥3售卖','progress':'1/1','state':'绿色可领取'},{'description':'深渊秘宝×5售卖','progress':'1/1','state':'绿色可领取'},{'description':'鉴定500次','progress':'341/500','state':'红色未完成/灰按钮'},{'description':'鉴定800次（底部部分可见）','progress':'341/800','state':'红色未完成'}]},
  {'file':'1000275083.jpg','uploaded_bjt':'2026-11-02 02:44:03.795+08:00','top':{'completed_tasks':8,'required_tasks':9,'weekly_prize':'紫色III卷轴×1','claim_button':'灰色'},'difference':'上述3项全部变为Забрано（已领取），300/300、1/1、1/1进度保留，500/800任务仍未完成。','image_time_boundary':'两图上传时间仅差5毫秒，按图中状态描述差异，不把上传间隔当作实际操作耗时。'}
 ],
 'mechanism_evidence':[
  '客户端和服务端CompleteTaskCount都Count(state is CanClaim or Claimed)：已完成待领和已领均计入，同一任务只算1。',
  '服务端SetTaskProgress完成时即state=CanClaim；领取仅将CanClaim改Claimed，因而8/9保持8/9。',
  '当前服务端点任一普通领取会批量领同组所有可领项，三行同时变已领取与该机制相容。',
  'UI顶栏只有CompleteTaskCount>=WeekTaskCount才显周领取，服务端ClaimWeekTaskReward也要求>=9；8/9不能领III符合两端。',
  '300/300和341/500并不矛盾：同一鉴定行为对应不同目标任务，通用任务更新把已完成任务进度封顶为其Count，300任务停300，500/800任务继续到341。',
  '同组12个任务，周大奖要求任选9个；图未展示所有12条，无法仅靠可见3条反算全部8条，但未见“已达9仍锁”证据。',
  '周切换/组结束会Data.Clear，清taskDatas与weekRewardClaimed；不跨周累计一个月。配置TC61001–61004对应四周轮转，截图也明确周一UTC0更新。'
 ],
 'configuration':{'best_matching_group_id':103,'task_group':301,'group_is_runtime_confirmed':False,'required_distinct_completed_tasks':9,'group_task_count':12,'weekly_reward_group':5014059,'reward_item_id':160303,'item_name':'Ⅲ阶船只装备蓝图','reward_qty':1,'comment_boundary':'奖励TSV备注有旧阶数/排行文字，判断以RewardID→ItemID→Item.Name实际引用为准。'},
 'jira_check':{'source':str(jira_path),'index_issue_count':len(jd['issues']),'scope':jd['scope'],'blackmarket_issues':jira_matches,'same_player_issues':same_uid,'same_problem_match':False,'boundary':'现役索引范围内无本周常/III图纸故障匹配；黑市换装和横幅遮挡为其他问题，不借它们确认本案。未穷尽所有历史关闭单。'},
 'unresolved':['未读取故障时完整12项taskDatas，不能独立核实顶栏8是否确与全部任务状态一致。','未取得玩家任一周已完成>=9但III仍不可领的截图/错误码/请求回包；“一个多月”口述不足证明持续系统故障。'],
 'repair_owner':'当前无代码修复归属，不列已确认待修；若后续出现同周>=9仍锁，交黑市玩法客户端/服务端程序联合查weekRewardClaimed、groupCfgId/groupEndTime及taskDatas与下发。',
 'minimal_next_step':'主对话可说明这两张图的正常规则。只有玩家提供“同一周达9/9仍灰/报错”或现有只读快照与界面矛盾时再升级功能BUG；不要求额外付费、不新GM、不改状态。',
 'actual_changes':'只在blackmarket_2599280新增原图/证据、固定源快照和结论；未改产品代码、配置、生产、Jira或发外部消息。',
 'validation':{'status':'PASS for direct image review, two-end rule agreement and reward reference chain; no runtime fix/test claim','original_image_hashes_verified':2,'source_hashes_verified':len(manifest),'live_player_state_queried':False,'browser_used':False,'new_gm_submitted':False}
}
save('conclusion.json',result)
(R/'黑市周任务与III图纸结论.md').write_text('''# 黑市周任务与III图纸：AI-44008独立问题

受众最关心：这是否是另一个需要修复的BUG。

**两张原图呈现正常机制，不列入已确认待修。** 图1顶部8/9，III周大奖灰色；鉴定300/300及两项售卖1/1绿色可领。图2这三项变“已领取”，顶部仍8/9。领取前它们已经完成并计入8项，领奖不重复增加完成数。

客户端、服务端的CompleteTaskCount都统计“可领＋已领”任务。周大奖要求完成任意9个不同任务，8/9时锁定正确。图中的300/300与341/500、341/800也不矛盾：完成任务在300封顶，较高目标继续计数。

原图“深渊秘宝×5出售”最匹配任务组301（配置103），共12项，任选9项领奖；奖励链为5014059→160303“Ⅲ阶船只装备蓝图”×1。尚未读取实际groupCfgId，不把配置匹配当运行时存档。周任务会随周切清空，不跨月累计。

玩家“一个多月不能领”的历史说法仍待证：两图没有出现9/9仍锁，也没展示完整12项，无法独立反算全部8项。若要升级功能BUG，最小证据是同一周>=9仍灰/报错，或只读任务状态与界面不一致；目前没有代码修复归属。

现役Jira索引407单内仅命中其他黑市换装/横幅问题，没有本周常领取的同类已证单；不是全历史关闭单穷尽。未改业务/配置/生产/Jira，未发外部消息、未新GM、未用浏览器。原图、SHA、源码锚点、完整引用链与边界见本目录JSON。
''',encoding='utf-8')
assert all(hashlib.sha256((R/x['snapshot']).read_bytes()).hexdigest()==x['sha256'] for x in manifest)
print(json.dumps({'classification':result['classification'],'confirmed_bug':False,'sources':len(manifest),'images':2,'reward_chain':'103 -> 5014059 -> Item160303 III x1'},ensure_ascii=False))
