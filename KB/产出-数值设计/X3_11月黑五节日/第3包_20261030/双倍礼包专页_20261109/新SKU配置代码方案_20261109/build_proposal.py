"""Create review-only JSON/Markdown from frozen configuration evidence. Never writes game files."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
GT=Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_多倍券_SKU购买力对照_20261109\ground_truth.json')
e=json.loads((ROOT/'evidence.json').read_text(encoding='utf-8'))
gt=json.loads(GT.read_text(encoding='utf-8'))
tables=e['tables']; old={r['ID']:r for r in tables['Pack__Pack']['rows']}
prices={r['Id']:r for r in tables['Pack__PackPrice']['rows']}
cat={str(r['id']):r for r in gt['catalog']}
packrows=[];rewardrows=[];mapping=[];summary=[];audit=[];rid=3740301
for i,source in enumerate(map(str,gt['selected_ids']),1):
    c=cat[source];orig=old[source];new=str(3740000+i);reward=str(3740200+i)
    core={str(x['id']):int(x['base']) for x in c['bonus_items']}
    unchanged={str(x['id']):int(x['base']) for x in c['unchanged_items']}
    originals=[r for r in tables['Reward__Reward']['rows'] if r['RewardID']==orig['Content']]
    assert {r['ItemID']:int(r['MinNum']) for r in originals}==core|unchanged,(source,'ground truth mismatch')
    assert int(prices[orig['Price']]['Dollar'])==round(float(c['price'])*100)
    row={k:'' for k in tables['Pack__Pack']['headers'] if k and k!='ID检查' and not k.startswith('列')}
    row.update(ID=new,Price=orig['Price'],PackType='30',ContentID='103741',IsOn='1',Content=reward,
               TimeCycleID='6001',BuyCount='1',PlayerLv='1',TriggerExamine='1',Name=orig['Name'],Priority=str(100-i))
    for key in ['Icon','MainBg','BottomBg','ContentBg','GuildGift']:
        row[key]=orig[key]
    packrows.append(row)
    for src in originals:
        rw={k:src.get(k,'') for k in tables['Reward__Reward']['headers'] if k and not k.startswith('列')}
        rw.update(ID=str(rid),RewardID=reward,MinNum=str(int(src['MinNum'])*(2 if src['ItemID'] in core else 1)),DropPara='10000',DisplayOrder=str(rid))
        assert src['DropType']=='1' and not src['MaxNum']
        rewardrows.append(rw);rid+=1
    family=c['family']
    category='英雄' if source in ['11600','11601','11602','2810002','2810006','2810016','2810077'] else '推荐' if source in ['19220','19221','2810042','2810043','2810045'] else '船只与海妖'
    recommend={'19220':1,'19221':1,'11600':2,'11601':2,'11602':2,'2810042':3,'2810043':3,'2810045':3,'2810016':4}.get(source,0)
    mapping.append(dict(ID=new,OriginalPackID=source,NewPackID=new,ShopActivityID='103741',CouponItemID='3740000',Category=category,Family=family,RecommendedOrder=recommend,DisplayPoints=int(prices[orig['Price']]['Points']),CoreItemIDs=list(core),UnchangedItemIDs=list(unchanged)))
    coretext='；'.join(f"{x['name']}({x['id']}) {int(x['base']):,}→{int(x['base'])*2:,}" for x in c['bonus_items'])
    kept='；'.join(f"{x['name']}({x['id']}) ×{int(x['base']):,}" for x in c['unchanged_items']) or '无'
    summary.append(f"|{new}|{source}|{family}|${float(c['price']):.2f}|{orig['Price']} / {prices[orig['Price']]['Points']}|{reward}|{coretext}|{kept}|")
rewardrows.append(dict(ID=str(rid),RewardID='3740220',ItemType='1',ItemID='3740000',MinNum='1',MaxNum='',DropType='1',DropPara='10000',DisplayOrder=str(rid)))
taskrows=[]
for i,(typ,count,desc) in enumerate([(321,1,'活动期间登录1天'),(321,2,'活动期间登录2天'),(321,3,'活动期间登录3天'),(900,50,'活动期间普通累充$5'),(900,200,'活动期间普通累充$20'),(900,1000,'活动期间普通累充$100')],1):
    taskrows.append(dict(ID=str(3740100+i),ContentID='3740',TaskType=str(typ),Count=str(count),Parameter1='',Parameter2='',PreTrace='1',Reward='3740220',CustomTaskText=desc,Order=str(i)))
item=dict(ID='3740000',Name='礼包双倍券',Desc='活动期间购买双倍礼包时消耗1张。仅限礼包专区内的指定双倍礼包使用。',Type='1',UseType='0',UseEffect='',UseParameter='',IsCount='1',DK_Icon='PENDING_COUPON_DK',DK_Background='DK_Bg_CM_Item4',Order='9999',ItemLife='',ItemLife2='')
base=dict(IsOn='1',TimeController='0',PlayerLv='6,99',GroupId='3740',CloseType='1',MailID='101109',FullBg='1',ActvRechargePoints='',RechargePointPackWhitelist='',PackDailyRefresh='',Calendar='',DailyPopup='')
activities=[dict(base,ID='103740',ActvName='领券',ActvType='5',ContentID='3740',UIOverride='UIActvGiftCouponTasks',Priority='2',ActvIcon='PENDING_COUPON_DK',ActivityBoundPacks=''),dict(base,ID='103741',ActvName='礼包专区',ActvType='87',ContentID='',UIOverride='UIActvGiftCouponShop',Priority='1',ActvIcon='PENDING_EXISTING_GIFT_DK',ActivityBoundPacks='|'.join(r['ID'] for r in packrows))]
group=dict(ID='3740',Calendar='',MainEntranceName='双倍礼包',MainEntranceIcon='PENDING_COUPON_DK',Order='98',TopFrame='DK_img_Activity_anniv_entry_bar_top',BottomFrame='DK_img_Activity_anniv_entry_bar_bottom',ExitBtn='DK_img_Activity_anniv_entry_btn_exit',LightTab='DK_img_Activity_anniv_entry_tab_light',DarkTab='DK_img_Activity_anniv_entry_tab_dark',BgMask='')
alloc={'Pack__Pack':[r['ID'] for r in packrows],'Item__Item':[item['ID']],'ActvOnline__ActvOnline':[r['ID'] for r in activities],'ActvOnline__ActvGroup':[group['ID']],'ActvTask__ActvTask':[r['ID'] for r in taskrows],'Reward__Reward':[r['ID'] for r in rewardrows],'Reward__Reward:RewardID':[r['Content'] for r in packrows]+['3740220']}
for branch,sets in e['id_sets'].items():
    for table,ids in alloc.items():
        clash=sorted(set(ids)&set(sets[table]));assert not clash,(branch,table,clash)
        audit.append(dict(branch=branch,sha=e['refs'][branch],namespace=table,proposed_count=len(ids),collisions=clash))
for key,rows in [('pack',packrows),('reward',rewardrows),('tasks',taskrows)]:assert len({r['ID'] for r in rows})==len(rows)
out=dict(status='方案待leader确认；非导表输入，未写业务TSV',refs=e['refs'],source_ground_truth=str(GT),Pack=packrows,Reward=rewardrows,Item=[item],ActvTask=taskrows,ActvOnline=activities,ActvGroup=[group],ProposedCouponPackMapping=mapping,ConstCfgDelta={'DoNotRechargePoints':{'append':[r['ID'] for r in packrows],'preserve_existing':True}},RDefaultTier={'rule':'同类中该R级订单占比最高的SKU；原SKU跳入优先于R默认','concrete_map':'待交接或按既有R分层查询，不猜数值'},implementation_required=['ActvType87显式UIOverride兼容','按本活动映射创建PackType30活动实例','服务端扣券/订单幂等/本期限购','不计入所有累计充值入口','绑定资源DK与多语言key'])
r_path=ROOT/'R级默认档'/'rlevel_default_mapping.json'
if r_path.exists():
    r_data=json.loads(r_path.read_text(encoding='utf-8'))
    out['RDefaultTier']={
        'rule':'同类中该R级订单占比最高的SKU；原SKU跳入优先于R默认',
        'source':'R级默认档/rlevel_default_mapping.json',
        'definition':r_data['definition'],
        'window':[r_data['window_start'],r_data['window_end_inclusive']],
        'rows':[r for r in r_data['records'] if r['rlevel_code']!='unclassified'],
        'unclassified_orders':r_data['rlevel_orders'].get('unclassified',0),
        'runtime_unknown_r_fallback':'最低价为建议，未作为本轮用户拍板配置'}
(ROOT/'proposed_config_rows.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'allocation_audit.json').write_text(json.dumps(dict(refs=e['refs'],checks=audit,task_content_id={'value':'3740','free_in_dev_df_qa':True},note='只证明冻结版本无撞号；未执行占号，落地前须刷新'),ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'19个翻倍包.md').write_text('# 19 个翻倍包候选行\n\n共同字段：PackType=30；ContentID=103741；IsOn=1；TimeCycleID=6001；BuyCount=1；PlayerLv=1（外层活动6级可见）；无Prepack/Group/Allowance/GemPrice；原包不改。所有核心奖励已在新Reward中乘2。\n\n|新Pack.ID|原SKU|礼包族|美元价格|Price.ID / 展示积分|新RewardID|核心道具原量→新量|保持原量|\n|---|---|---|---|---|---|---|---|\n'+'\n'.join(summary)+'\n\nVIP道具2022是“100 VIP点数”包装：例如25个包装=2500 VIP点数；表中保留包装数量，不把25误写成25点。积分来自PackPrice.Points，仅保留UI展示，不新增奖励行或累充进度。GuildGift保留原价档配置。\n',encoding='utf-8')
print(json.dumps({'packs':len(packrows),'reward_rows':len(rewardrows),'reward_groups':20,'tasks':len(taskrows),'collision_checks':len(audit),'reward_row_range':[rewardrows[0]['ID'],rewardrows[-1]['ID']]},ensure_ascii=False))
