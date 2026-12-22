import json, pathlib, subprocess, hashlib, datetime, csv, io
R=pathlib.Path(__file__).resolve().parent
REF='4cdbb11f1114365b904bd557a05d15209e4e597b'
REPO=r'C:\x3-project'
def save(p,d): (R/p).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
paths={
 'server_ManufactureMeta.cs':'server/GameServer.Hotfix/PlayerMeta/ManufactureMeta.cs',
 'client_ManufactureMeta.cs':'client/Assets/Scripts/Entity/Player/ManufactureMeta.cs',
 'client_StorageMeta.cs':'client/Assets/Scripts/Entity/Player/Storage/StorageMeta.cs',
 'StorageEx.cs':'client/Assets/Scripts/CSShared/Game/ProtosExtension/StorageEx.cs',
 'BIUserAsset.cs':'client/Assets/Scripts/CSSharedHotfix/Game/Server~/BI/BIUserAsset.cs',
 'Blueprints__Blueprints.tsv':'gdconfig/tsv/Blueprints__Blueprints.tsv',
 'Item__Item.tsv':'gdconfig/tsv/Item__Item.tsv',
}
(R/'source').mkdir(exist_ok=True)
manifest=[]
for name,p in paths.items():
 b=subprocess.check_output(['git','show',REF+':'+p],cwd=REPO)
 (R/'source'/name).write_bytes(b)
 manifest.append({'path':p,'snapshot':'source/'+name,'sha256':hashlib.sha256(b).hexdigest(),'ref':REF})
save('source_manifest.json',manifest)
# TSV has multi-line cells; field names occupy the row headed ID.
config={}
for name,ids in [('Blueprints__Blueprints.tsv',{'10055'}),('Item__Item.tsv',{'10055','10050','4015'})]:
 b=(R/'source'/name).read_bytes()
 text=b.decode('utf-8-sig')
 rows=list(csv.reader(io.StringIO(text),delimiter='\t'))
 header=next(r for r in rows if r and r[0]=='ID')
 config[name]=[{k:v for k,v in zip(header,r) if k and v} for r in rows if r and r[0] in ids]
save('config_chain.json',config)
idx=json.loads((R.parent/'jira_index'/'index.json').read_text(encoding='utf-8'))['issues']
issues=list(idx.values()) if isinstance(idx,dict) else idx
matches=[j for j in issues if 'X3NEW-3455' in str(j)]
save('known_jira_3455.json',matches)
inventory=json.loads((R.parent/'inventory'/'priority6_review.json').read_text(encoding='utf-8'))
save('original_ticket.json',[i for i in inventory['items'] if str(i.get('user_id'))=='2874315'])
assets=json.loads((R/'player_assets.json').read_text(encoding='utf-8'))
rows=assets['rows']
gains=[r for r in rows if r['asset_id']=='Item_10055' and r['reason_id']=='blue_prints']
debits=[r for r in rows if r['asset_id']=='Item_10050' and r['reason_id']=='manufacture_cost' and r['reason_sub_id']=='10055']
sales=[r for r in rows if r['asset_id']=='Item_10055' and r['reason_id']=='meal_order_sell']
before=[r for r in rows if r['asset_id']=='Item_10050' and r['reason_id']=='blue_prints' and '18:56:' in r['created_at_str']]
old=json.loads((R/'craft_requests.json').read_text(encoding='utf-8'))
new=json.loads((R/'success_requests.json').read_text(encoding='utf-8'))
assert len(rows)==61 and len(gains)==2 and len(debits)==2
assert sum(r['change_count'] for r in sales)==2
assert len(before)==4 and all(json.loads(r['attribute1'])['quality']==0 for r in before)
assert all(json.loads(r['attribute1'])['quality']==1 for r in debits)
assert old['returncode']==0 and new['returncode']==0 and len(old['rows'])<1000 and len(new['rows'])<1000
save('verified_evidence.json',{'verified_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),'asset_query_at':assets['queried_at'],'asset_rows':len(rows),'complaint_at_bjt':'2026-11-01T18:59:11.298+08:00','pre_complaint_white_material_gains':before,'recipe10055_green_material_debits':debits,'finished_goods_gains':gains,'finished_goods_sales':sales,'log_windows':[{'from':d['from'],'to':d['to'],'queried_at':d['queried_at'],'rows':len(d['rows']),'returncode':d['returncode'],'limit':1000} for d in [old,new]],'source_hashes_verified':all(hashlib.sha256((R/m['snapshot']).read_bytes()).hexdigest()==m['sha256'] for m in manifest)})
save('conclusion.json',{
 'case':'AI-43984','ticketId':'6ae71b2ff46a0266109c560e','user_id':'2874315','server_id':'2940',
 'classification':'正常品质门槛；本玩家后续制作成功，不列确认待修BUG',
 'confidence':'高：实际扣料、成品入库及出售交叉验证；原投诉时完整UI/库存未保存',
 'finding':'10055分身药剂要求10050橙色药剂绿色及以上x1。投诉前18:56产出的4瓶都是quality0白色；19:34:58取得quality1后，19:35:08立即为10055扣绿色材料，19:38再次扣料。20:54与20:55各入库1瓶10055，20:55:42出售2瓶。品质门槛可解释原反馈，持续无法制作已被本玩家后续成功否定。',
 'source_logic':'客户端按最低品质且排除锁定材料计数，另减队列占用；服务端按最低品质扣料，两端均保留品质门槛。建筑等级/图纸解锁同为前置，但本案后续成功说明当时已满足，未凭原话认定所有前置一开始均满足。',
 'known_issue':'同配方历史X3NEW-3455为非缺陷，记录了绿色品质要求与提示不清的UX建议。本次结论另有本玩家新鲜数据佐证，不仅依赖历史定性。',
 'not_proven':['投诉瞬间具体选中品质、锁定和队列占用未取得','未取得投诉时客户端提示截图，因此不能逐字确认提示是否清晰','未取得该玩家生产版本完整包体；本玩家后续生产结果独立于master静态正确性'],
 'fix_owner':'无确认功能修复；若改善品质门槛提示，归制造界面客户端/交互，作为独立UX建议评估',
 'minimal_next_step':'不再扩大功能排查。可向玩家说明需要绿色及以上橙色药剂；若仍反馈，补一张同屏显示配方需求品质、库存品质/锁定与占用的截图。无须新GM或修改生产。',
 'evidence':['original_ticket.json','config_chain.json','source_manifest.json','known_jira_3455.json','player_assets.json','craft_requests.json','success_requests.json','verified_evidence.json'],
 'mutations':'只新增本证据目录的脚本、快照和报告；未改游戏代码/配置/生产/Jira或外发消息'
})
(R/'结论.md').write_text('''# AI-43984 分身药剂核查

结论：正常品质门槛，本玩家随后已成功制作、领取并出售，不列确认待修功能 BUG。

配方10055要求10050橙色药剂绿色及以上×1。11月1日18:56投诉前做出的4瓶材料均为白色；18:59玩家反馈“材料做好仍显示没有做好”。19:34:58出现绿色材料，19:35:08为10055成功扣料，19:38再扣一次；20:54/20:55两瓶分身药剂入库，20:55:42两瓶一起售出。请求日志与扣料时间匹配，成功判据采用资产结果，未把Req当作成功Ack。

客户端和服务端均检查最低品质；客户端还排除锁定与队列占用。相同配方历史单X3NEW-3455已定性非缺陷，同时指出品质提示可能不清。本案新数据支持品质不足解释，但没有原投诉截图，不声称已证明其当时每项前置或锁定状态。

下一步：无功能修复单；品质提示可由制造界面客户端/交互独立评估。若玩家仍反馈，最小补证为同屏配方需求与库存品质/锁定/占用截图，无须继续扩大日志或执行GM。

证据入口：[结论JSON](conclusion.json)、[本轮交叉验证](verified_evidence.json)、[配方字段](config_chain.json)、[源码哈希](source_manifest.json)。BI查询时间11月2日11:51 BJT，原投诉日资产61行；Loki两段短窗分别48/52行，均未达1000上限。仅写本目录取证产物，未修改业务状态。
''',encoding='utf-8')
print('ARCHIVED',len(manifest),'sources;',len(rows),'asset rows;',len(gains),'finished gains;',sum(r['change_count'] for r in sales),'sold')
