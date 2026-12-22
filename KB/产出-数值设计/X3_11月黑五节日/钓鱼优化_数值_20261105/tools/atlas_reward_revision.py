"""用户确认移出图鉴30/32种两档；保留原12档基线，当前10档由本决策覆盖。"""
from pathlib import Path
from collections import Counter
import json,html
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'单渔场图鉴阶段投放_20261106'
ONLINE=Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_大富翁阶段累计成本_20261106')
base=json.loads((OUT/'阶段迁移数据.json').read_text('utf-8'))
cost=json.loads((OUT/'预期成本数据.json').read_text('utf-8'))
cmp=json.loads((ONLINE/'ground-truth.json').read_text('utf-8'))
assert len(base['proposed_stages'])==12
removed=[x for x in base['proposed_stages'] if x['target_unique_fish'] in (30,32)]
active=[x for x in base['proposed_stages'] if x['target_unique_fish'] not in (30,32)]
pool=Counter();granted=Counter()
for x in removed:pool.update(x['target_goods'])
for x in active:granted.update(x['target_goods'])
assert dict(pool)=={'NEW_FISH_CARD':2,'52003':10}
assert dict(granted)=={'52003':30,'NEW_FISH_CARD':6}
assert granted+pool==Counter({'52003':40,'NEW_FISH_CARD':8})
channels=[
 {'channel':'普通鱼出售、三目标结算','current':'普通鱼给鱼币；三目标命中第1/2条奖励相同，完成第3条给一轮大奖','status':'机制方向已定，具体奖励额仍待定','fit':'适合循环小奖励；增加大奖会改变每饵收益，必须重算'},
 {'channel':'鱼种首次收集','current':'每个新鱼种首次返饵，按品质3/5/10/20个；32种最多196饵','status':'保留现有返饵','fit':'适合教学及收集反馈；本轮未增加卡或信物'},
 {'channel':'图鉴阶段','current':'当前保留10档，28种收口，累计6张纪念卡+30个传奇万能信物','status':'本轮已确认移出30/32种两档；其余门槛仍属草案','fit':'本轮不将移出的奖励再塞回图鉴'},
 {'channel':'BP免费线／付费线','current':'免费线含鱼饵50个和加速；付费$9.99含鱼饵275个、定向辅助5个','status':'现有配置；新增卡/信物尚未指定','fit':'现成的分阶段投放入口，可调整具体档位'},
 {'channel':'每日补给任务','current':'登录给鱼饵；十项任务给BP经验，其中每日耗饵1/5/10/20个也给BP经验','status':'现有配置','fit':'可承接分日小奖励；按活动天数累计，避免每天重复投放整期预算'},
 {'channel':'成就礼包及常规鱼饵补给','current':'成就随等级解锁购买，新稿计划沿大富翁6档并投纪念卡；常规礼包直接购买鱼饵，含$99.99补给，部分档附定向辅助','status':'入口已有；成就新6档赠品/价格/卡数量仍为草案','fit':'可承接付费附赠，须复核整包ROI，并与现有礼包卡总量合并'},
 {'channel':'存钱罐','current':'成功钓20条解锁，$2.99购买50鱼饵，另有钻石和VIP点数','status':'现有配置','fit':'可承接附赠，但会影响礼包价值；不是免费累计消耗奖'},
 {'channel':'总排行榜','current':'按活动总榜名次，投主城相关外显与加速等奖励','status':'原配置已有；英雄皮肤与旧主城是不同资产','fit':'适合额外竞争奖励；不宜让纪念卡满级必须依赖排名'},
 {'channel':'每日排行榜','current':'按当日指定鱼的重量排名，给鱼币、加速','status':'入口已有；单渔场方案需同步改7日目标鱼','fit':'适合日常竞争奖励；每个榜是条件投放，不是人人都领'},
 {'channel':'现有节日累充','current':'按累计充值档位给福箱钥匙，后续进入福箱奖池及其阶段奖励','status':'用户已同意钓鱼付费计入；钓鱼礼包白名单尚未正式写配置','fit':'联动节日奖池，不等同钓鱼独立消耗阶段奖'},
]
revision={'status':'current_design_revision_not_configured','user_decision':'移出图鉴最后30种与32种两档，奖励放到其他位置','baseline_ref':base['ref'],
 'baseline_file':'阶段迁移数据.json（12档历史基线）','active_stages':active,'removed_stages':removed,
 'active_reward_total':dict(granted),'pending_reallocation_pool':dict(pool),'original_reward_budget':{'52003':40,'NEW_FISH_CARD':8},
 'pool_destination':'待与用户讨论选择，尚未指定，不提前计入任何渠道','channels_excluding_exchange':channels,
 'cost_interpretation':'前10档门槛及自身奖励未改，沿用冻结预算；28种P50为74.92美元。待分配奖励落地后如改变赠饵/辅助/购买方案，必须复算，不承诺最终8张卡总成本。',
 'config_changed':False}
(OUT/'图鉴阶段_当前调整.json').write_text(json.dumps(revision,ensure_ascii=False,indent=2),encoding='utf-8')
def money(x):return f'${x:,.2f}'
def goods(g):return '＋'.join(([f"传奇万能信物×{g['52003']}"] if g.get('52003') else [])+([f"纪念卡×{g['NEW_FISH_CARD']}"] if g.get('NEW_FISH_CARD') else []))
costs={x['unique_fish']:x for x in cost['stages']};online={x['unique_fish']:x for x in cmp['stages']}
lines=['# 钓鱼图鉴10档｜奖励投放位置','',
 '**本轮已定：移出30种、32种两档。** 图鉴保留10档，在28种结束；累计6张钓鱼纪念卡、30个传奇万能信物。原32种鱼仍可收集，只移出最后两档奖励，不删除鱼或等级。',
 '', '**待重新分配：纪念卡2张＋传奇万能信物10个。** 奖励总预算未减少，尚未塞入任何渠道；原40信物＋8卡仍守恒。',
 '', '## 当前图鉴阶段与美元预算','',
 '|鱼种数|本档奖励|累计纪念卡|累计信物|钓鱼预算均值|钓鱼预算P50|对应大富翁实付P50|线上N|',
 '|---:|---|---:|---:|---:|---:|---:|---:|']
for x in active:
 n=x['target_unique_fish'];v=costs[n]['cash_budget_usd'];o=online[n]
 lines.append(f"|{n}|{goods(x['target_goods'])}|{x['cumulative'].get('NEW_FISH_CARD',0)}|{x['cumulative'].get('52003',0)}|{money(v['mean'])}|{money(v['p50'])}|{money(o['p50_usd'])}|{o['reached_users']}|")
lines+=['','预算口径：钓鱼为7日期末免费任务做满、100%成功、无竿、5000条模拟轨迹的整包事后预算前沿；线上为万圣大富翁P2（2026-10-24 08:00至10-29 07:59:59，82服）本期首次到档前实际支出中位数，未分摊前期库存和跨期预购。两侧不可直接视为同一种成本。前10档预算仍可作为现有供给下的参考，待分配奖励落到具体渠道后如影响供给/购买方案需再算。',
 '', '## 除兑换商店外，当前有哪些奖励投放位置','',
 '|投放位置|当前投什么|状态|迁入奖励时要注意|','|---|---|---|---|']
for c in channels:lines.append(f"|{c['channel']}|{c['current']}|{c['status']}|{c['fit']}|")
lines+=['', '## 后续分配边界', '',
 '- BP、成就礼包、排行榜等入口已经存在；新增整期累计耗饵阶段线目前没有，若采用须另做。',
 '- 2张卡与10个信物当前只在待分配池中，其他渠道不隐性叠加。原纪念卡供给草案20张：成就6＋图鉴6＋兑换6＋待分配2；其中各渠道具体价格、门槛仍不是全部定稿。',
 '- 若希望所有目标玩家可凑满纪念卡，优先考虑BP或成就等非排名入口；将必需的卡只给排行榜名次会改变可达性。此条为建议，不代表用户已选目的地。',
 '- 本轮仅改数值设计文档，未改TSV、代码或部署。前一版12档是历史对照，不再表示当前图鉴方案。',
 '', '## 来源与复用', '',
 f"源配置冻结：{base['ref']}；阶段迁移数据.json、预期成本数据.json为原12档基线；图鉴阶段_当前调整.json为当前覆盖决策。重建最新页运行上级tools/atlas_reward_revision.py，不重跑或覆盖旧5000条模拟基线。",
 '投放位置来自本案evidence/x3_design_v2.json、sources/x3/ActvTask__ActvTask.tsv、BP/Rank/Pack与纪念卡设计稿；这些是配置或数值草案，不声称全部已上线。']
md='\n'.join(lines)
(OUT/'图鉴10档_投放调整.md').write_text(md,encoding='utf-8')
import markdown
body=markdown.markdown(md,extensions=['tables','fenced_code']).replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
css='body{margin:0;background:#101a28;color:#e6edf6;font:16px/1.8 "Microsoft YaHei",sans-serif}main{max-width:1280px;margin:auto;padding:30px 22px 70px}h1{font-size:28px}h2{margin-top:32px;color:#7bd4ff}strong{color:#ffd08a}.scroll{overflow:auto;border:1px solid #35465c;border-radius:10px}table{width:100%;border-collapse:collapse;font-size:14px;min-width:980px}th,td{border-bottom:1px solid #35465c;padding:11px 12px;text-align:left;min-width:90px}th{background:#1d3349}code{overflow-wrap:anywhere}@media(max-width:650px){main{padding:22px 14px}h1{font-size:24px}}'
css+='body{overflow-wrap:anywhere}main,.scroll{min-width:0}'
out=OUT/'FINAL_图鉴10档_奖励投放总览.html'
out.write_text('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼图鉴10档与奖励投放总览</title><style>'+css+'</style></head><body><main>'+body+'</main></body></html>',encoding='utf-8')
import re
banner='<aside id="current-revision" style="margin:12px 0;padding:18px;background:#fff0cf;color:#352714;border:2px solid #c99127;border-radius:10px"><b>本页为12档历史基线。</b>用户已移出30种和32种两档，当前图鉴10档、28种收口：6卡＋30信物，另2卡＋10信物待重新分配。<a style="color:#005b87" href="'+out.as_uri()+'">查看当前10档与奖励投放总览</a>。旧8卡预算不代表调整后完整持卡成本。</aside>'
for old in [OUT/'单渔场图鉴阶段投放_单文件.html',ONLINE/'FINAL_钓鱼与大富翁_阶段累计美元成本.html']:
    text=old.read_text('utf-8')
    text=re.sub(r'<aside id="current-revision".*?</aside>','',text,flags=re.S)
    assert '<main>' in text
    old.write_text(text.replace('<main>','<main>'+banner,1),encoding='utf-8')
print(json.dumps({'active_stages':len(active),'last_fish_count':active[-1]['target_unique_fish'],'active_rewards':dict(granted),'pending_pool':dict(pool),'path':str(out)},ensure_ascii=False))
