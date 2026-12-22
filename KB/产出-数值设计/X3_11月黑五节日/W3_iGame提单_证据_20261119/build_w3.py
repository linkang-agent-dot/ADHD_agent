"""Generate the W3 handoff packet from this round's immutable read-only evidence."""
import datetime as dt
import hashlib
import html
import json
from pathlib import Path
import markdown

ROOT=Path(__file__).resolve().parent
PARENT=ROOT.parent
STEM='交接_W3_iGame提单清单_20261119'
load=lambda name:json.loads((ROOT/name).read_text(encoding='utf-8'))
S=load('source_snapshot.json'); V=load('configuration_verification.json'); P=load('plan_validations.json'); O=load('orders_all.json')
assert len(P)==10 and all(p['dryrun_exit']==0 and p['not_submitted'] for p in P)
assert all(not any(x['blocking'] for x in p['existing']) for p in P)
def fmt(m,hours=8):return (dt.datetime.fromtimestamp(m/1000,dt.UTC)+dt.timedelta(hours=hours)).strftime('%m-%d %H:%M:%S')
def window(p,hours=8):return fmt(p['startTime'],hours)+' → '+fmt(p['endTime'],hours)
def cell(s):return str(s).replace('|','／').replace('\n',' ')
def table(h,rows):return '\n'.join(['|'+'|'.join(h)+'|','|'+'|'.join('---' for _ in h)+'|']+['|'+'|'.join(cell(c) for c in r)+'|' for r in rows])
parts=['# 交接：X3黑五W3 iGame提单清单（2026-11-19）',
 'leader linkang-25需要确认W3要提哪些单、是否已有单、准确开窗及发布前提，再转用户决定是否真提交。',
 '**仅清单 + dry-run，未真提交、未删单、未改配置。** 原派单8个AO均已现查；补漏航海P4独立通行证102276，以及排期中运营控制的抢购第2期101051：共10张预演，其中9张主清单、1张运营待确认。10/10 dry-run exit0；全量查重均无该AO现单，也无卡单。',
 f'采集：{S["checked_utc"]} UTC；iGame {S["orders_count"]}单/{S["pages"]}页、最新下拉框{S["dropdown_count"]}服。W1原93服按最新master/audit MergeTo与下拉框重筛为82服，所有合并目标覆盖。数据读取固定SHA，避免主仓在途改动：master `{S["refs"]["master"]}`，df `{S["refs"]["dev_festival"]}`。',
 '## 1. 新单窗口与逐单dry-run',
 '**下表日期均北京时间（2026年）**，精确到秒；最晚提单日按北京时间建议在开窗前一天完成，可提前提未来窗。iGame payload仍用UTC毫秒。10个AO的PreviewTime现查均空，本轮previewTime=0、endShowTime=0：没有预告期，玩家可玩开始 = iGame开始；抢购有每日售卖时段，另见下文。',
 table(['活动 / AO','玩家可玩窗口（北京）','iGame开始（北京）','预告期','服 / ac,rk','最晚提单日（北京）','dry-run / 已有单'],[
  (f'{r["activity"]} / {r["ao"]}',window(r['payload']) if r['category']!='operator' else '首场12-05 10:00；末场12-07 02:00～04:00；只在固定场次可买',fmt(r['payload']['startTime']),'无；0分钟',f'82服1组 / {r["payload"]["acrossServer"]},{r["payload"]["acrossServerRank"]}',r['deadline'],f'exit0；现单{len(r["existing"])}；'+('待运营确认' if r['category']=='operator' else '未提交')) for r in P]),
 '**补漏依据**：102276的当前AO备注为“通行证-P4 星璃”，ContentID=2277，未在102818的自动子活动中，须单独提。101051在11-18现役HTML列为“限时抢购第2期（运营控制）”，ContentID=8212；本轮只预演，不擅自替运营决定开关。',
 '**抢购101051的可买时间**：iGame总实例为北京12-05 08:00:00 → 12-07 07:59:59；每天UTC 02:00/10:00/18:00各2小时，即北京12-05及12-06的10:00–12:00、18:00–20:00，以及次日02:00–04:00。首场12-05 10:00，末场12-07 02:00–04:00。总实例开始后头两小时不是售卖场次，也不是预告期。每场每档限1；0/0沿首期现单15464，不把“全服限量”字样直接当跨服榜。',
 '### UTC精确参数（iGame实际输入）',
 table(['AO','UTC开始 → 结束','previewTime / endShowTime','payload / dry-run日志'],[(r['ao'],window(r['payload'],0),'0 / 0',f'{r["key"]}_payload.json / {r["key"]}_dryrun.log') for r in P]),
 '结束边界沿本案W1/W2已验证先例：最后一天23:59:59 UTC，下一期开00:00:00，相差1秒；不混用技能通用表的次日00:00结束写法。3735英雄11-30～12-02、船只12-03～06，与W2海妖11-29结束顺接。',
 '## 2. 逐单前提与自动子活动',
 table(['活动 / AO','发布或操作前提'],[(f'{r["activity"]} / {r["ao"]}',r['prerequisite']) for r in P]),
 table(['宿主AO','自动带开AO','配置依据'],[(r['ao'],' / '.join(c['ActvID'] for c in r['children']),' / '.join(c['ID'] for c in r['children'])+'；StartTime=0，DurationType=2') for r in P if r['children']]),
 '102818自动带开101361（集市）/101844（拼图）/100656（罗盘累充）/103911（每日豪礼）；103791自动带开103792（每日任务）/103793（兑换）。这些不重复提。共享103911在P3窗口11-29结束，P4在11-30开，无重叠。独立BP102276须同窗同82服；无需等P3结束后才准备/申请未来窗。',
 '**跨服口径**：103791的CrossServerRank=1、RankID=103791，对应RankType12，ac1/rk1、82服同一跨服组；其余9张ac0/rk0，二维servers仅把82个单服装成一个池，不意味着它们变成跨服玩法。',
 '## 3. 新配置引用核验与发布前提',
 '**103017已按11-19正式方案核新链**：AO103017 → ActvPack3013 → Pack800060～800064 → Reward10301701；每包罗盘1057×10、老虎机币3791001×25、钻石1002×2500、VIP道具2022×25。买满奖励改指Reward10301702，仅老虎机币125。不是11-18旧英雄物日包，也不是150/250币的撤回草案。',
 '**105609已核新链**：AO105609 → ActvVisitPack5610；StageReward=10的157～160行均指Reward10560901（老虎机币8）；InvationReward=10560902（老虎机币1）。门头展示TC1519起点UTC11-30 00:00、时长6d23h59m59s，与拜访活动7天对齐。门头TC不是拜访AO的自动开关，105609仍TC0要独立提单。',
 table(['分支','核验SHA','103017日包25 / 大奖125','105609换币8 / 1'],[(b,v['sha'][:12],'新版本' if v['daily']['is_new'] else '旧版本','新版本' if v['visit']['is_new'] else '旧版本') for b,v in V['branches'].items()]),
 'df/master包含最新配置；落地来源：df [!5893](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5893)拜访、[!5900](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5900)日包，以及master合集[!5905](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5905)。本轮以远端内容链为证，不以旧MR文字状态判定缺失。',
 '**版本限制必须保留**：dry-run payload只引用AO编号，不能锁定配置SHA，也不会读取线上正在加载的Reward；本轮证明的是df/master源配置为新版本，不能据此声称正式服已热更。audit-2026-11-18与dev仍旧奖励：W3开前必须把上述新配置/相关资源实际发布到正式服；只部署audit基础快照不够。',
 '**依赖11-23前的基础发布**：440回收不计分修复、折扣券CouponRebate列/服务端基础逻辑须按W2要求在11-23前完成audit版部署/热更并配套DLC；折扣券列变更需要部署重启。**W3新增前提**：11-30前加载日包/拜访新配置及老虎机v2/第6轮、签到表情/门头/视频等资源；折扣券二期12-02开前确认已生效。实际部署版本、DLC与SKU审批由发布负责人确认，本轮未执行运维。',
 '## 4. 现有延续活动：审计后不重提',
 '以下既有单已覆盖当前82服并延续进W3，不能因W3另开新周而重复提。状态为本轮GET列表快照，提交/上线状态与配置实际加载分开判断。',
 table(['AO','已有单号','status','北京时间窗口','现役覆盖 / 原服数'],[(r['activityConfigId'],r['id'],r['status'],window(r),f'{len(set(S["servers"]) & {str(s) for g in r.get("servers") or [] for s in g})}/82；原{sum(len(g) for g in r.get("servers") or [])}服') for r in O if str(r.get('activityConfigId')) in {'106911','106113','106153','100657','103740','103741','106112','150501'} and r.get('status') in (2,4,5,7,9) and r.get('endTime',0)>=int(dt.datetime(2026,11,30,tzinfo=dt.UTC).timestamp()*1000)]),
 'W2双倍券103740/103741延续至UTC12-01 23:59:59；团购150501、秋林宁芙106112、全程预购/集卡册/黑金至尊/总累充均审计已有单。OAP是网页活动，不属于本轮iGame提单；钓鱼仍按用户待定处理，不补提。旧排期里的W3福箱第2期已被用户取消，不恢复。',
 '## 5. 服范围、查重能力与执行边界',
 table(['被剔除的合并源服','目标服','最新下拉框'],[(r['id'],r['mergeTo'],'已不在') for r in S['removed']]),
 '82服：\n```text\n'+','.join(S['servers'])+'\n```',
 f'查重先全量GET {S["orders_count"]}条，再按同cfg×同服×时间重叠比对，并检查status8/11/14卡单；10个候选AO目前全部无任何历史提单。官方脚本自身只查第1页300条，不能替代本轮全量查重。每张dry-run执行后已逐行写入dispatch reports。',
 '**预演边界**：官方脚本dry-run可能遇重复仍exit0，所以本轮还独立检查全量匹配。本轮10张均无匹配；dry-run没有调用submit，不能证明服务端已受理未来窗口。真提交前必须再查最新单和服列表；本轮的授权只到清单与预演，真提交、删东西、改配置一律交leader转用户拍板。不得运行W2已获授权的提交脚本来代替W3授权。',
 '## 6. 文件、接管和待确认',
 '本文件及同名HTML是交审入口。证据目录 `W3_iGame提单_证据_20261119/`：source_snapshot.json、orders_all.json及每页GET原文、tables.json、configuration_verification.json、各AO payload/dryrun/validation、plan_validations.json。`W3_全部预演10单_未授权提交.json`仅作预演输入，含待运营确认的101051，不能直接当已批准提交集合。',
 '复跑顺序：collect_w3.py（只读新快照）→ inspect_config.py → verify_sources.py → prepare_w3.py（始终带--dry-run，每单回报）→ build_w3.py → render_w3.py。无提交入口。配置取证固定远端SHA，未切换主仓分支。',
 '待leader转用户确认：①是否批准9张主清单真提交；②运营是否开101051及是否按12-05～06；③发布负责人确认基础修复、W3新配置、资源DLC和SKU实际生效。82服一组照W1/W2口径准备；只读预演不新增上线授权。',
 '回报记录：`C:/ADHD_agent/CodexDispatch/reports/01a1f1a8-9113-7120-acd3-c9bf2246cb81.md`。leader已换linkang-25。']
md='\n\n'.join(parts)+'\n'
mp=PARENT/(STEM+'.md'); hp=PARENT/(STEM+'.html')
mp.write_text(md,encoding='utf-8',newline='')
body=markdown.markdown(md,extensions=['tables','fenced_code']).replace('<table>','<div class="table-scroll"><table>').replace('</table>','</table></div>')
css="""body{margin:0;color:#1b2734;background:#f2f5f8;font:15px/1.7 'Microsoft YaHei',sans-serif}header{background:#15314c;color:white;padding:25px 4vw}main{max-width:1500px;margin:24px auto;background:white;padding:28px;border:1px solid #d8e0e9}h1{font-size:25px}h2{font-size:21px;margin-top:34px;border-top:1px solid #d8e0e9;padding-top:20px}a{color:#145da0}.table-scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px}th,td{border:1px solid #d8e0e9;padding:9px;vertical-align:top;min-width:85px}th{background:#eaf0f6;text-align:left}tr:nth-child(even){background:#f7f9fc}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#eaf0f6;padding:14px}code{overflow-wrap:anywhere}li{margin:8px 0}@media(max-width:800px){main{margin:12px;padding:16px}}"""
hp.write_text('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>黑五W3提单准备 · 仅dry-run</title><style>'+css+'</style></head><body><header><strong>W3 · 9张主清单 + 1张运营待确认 · 10/10预演通过</strong><br>未提交 · 82服 · 等leader转用户拍板</header><main>'+body+'</main></body></html>',encoding='utf-8',newline='')
save={'markdown':str(mp),'html':str(hp),'dryrun_cards':len(P),'submitted':False,'new_configuration_changes':False,'source_refs':S['refs'],'markdown_sha256':hashlib.sha256(mp.read_bytes()).hexdigest(),'html_sha256':hashlib.sha256(hp.read_bytes()).hexdigest()}
(ROOT/'deliverable_checks.json').write_text(json.dumps(save,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(save,ensure_ascii=False,indent=2))
