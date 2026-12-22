"""Apply evidenced 13:07 re-review without changing checklist rows or hiding deferred work."""
import csv,json,re,shutil,subprocess
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parent.parent
R=P/'review'; BACK=P/'review_before_1307'
BACK.mkdir(exist_ok=True)
for f in [*R.glob('ledger_part*.csv'),R/'meta.json']:
    if not (BACK/f.name).exists():shutil.copyfile(f,BACK/f.name)
csv.field_size_limit(10**8)
original=[]
for f in sorted(BACK.glob('ledger_part*.csv')):
    for r in csv.DictReader(f.open(encoding='utf-8-sig')):original.append(dict(台账文件=f.name,**r))
failed=[r for r in original if r['结论']=='不通过']
rx=re.compile('未核|未验证|未运行|未测|未实测|未复验|未覆盖')
unknown=[r for r in failed if rx.search(r['条目原文']+r['证据'])]
other=[r for r in failed if r not in unknown]
assert len(original)==582 and len(failed)==236 and len(unknown)==216 and len(other)==20
HEAD=subprocess.check_output(['git','-C','D:/X3Worktrees/xmas-pkg1-reuse-20261124-b','rev-parse','HEAD']).decode().strip()
assert HEAD.startswith('ddcd014adef')
dec={}
def put(ids,category,result,reason,evidence,owner='',deadline='上线前'):
    for rid in ids.split():
        assert rid not in dec,rid
        dec[rid]={'分类':category,'本轮结论':result,'为什么没核及本轮处理':reason,'本轮证据':evidence,'等谁':owner,'截止':deadline}
put('PC-016 precheck-list-042 gate-festival-007','A','通过',
    '已离线扫全部源AO数字ID并逐命中判断；原把BaseActvID互斥/共享皮肤条件与代码路由混为一谈。正式皮肤ShowReq另归C，不偷换成运行已验。',
    'code_recheck_1307.json/source_scan：18个数字源AO，server与client/Assets/Scripts固定Git对象，仅1历史XML注释，0运行/测试/编辑器硬编码；ActivityMeta.cs:513-525 BaseActvID同系列互斥。')
put('PC-018','A','通过','原把“高价必须第一”的通用建议套成引擎强制规则；用户本单明确照母版数值/布局，保留已授权的折扣/专属排序。',
    '20条非未核_复核_1307.md/bug-lib035：源135701..703与9812641..643价格100/1000/10000、Sort999/998/997相同；actvexchange_def.py:35,52按Sort生成，UIActvExchange.cs:115-138按索引+售罄状态显示，无价格重排要求。')
put('PC-020','A','通过','原TC6001永久购买判断被实际owner门禁反证；静态已核，实际活动内外购买/回调另列B。',
    '752d2a5d：Pack5826579..83.ContentID10072142且AO.ActivityBoundPacks齐；GiftMeta.cs:2173-2176 IsPackOwnerActivityOpen。static_recheck_1307.json与audit.json重新读当前行确认。')
put('PC-022 PC-057 PC-058','A','通过','原未形成全包差异报告；现完成来源↔本期双向全部行/字段对照。仅核换皮完整性，不把母版一致等同价值合理，估值/实例窗另C/B。',
    'source_full_delta_1307.json：38表1081组来源/新行逐字段diff、两侧行均存在；额外11条签到为已批18格扩展。numeric_recheck_1307.json：30↔30兑换0差异、120档轨格0差异；audit.json：602奖励数量/权重、63包价格/限购0差异，酒馆3阶段2→1为已批。')
put('PC-055 PC-056','A','通过','原把静态每日配套参数问题与支付实际计数混在一起；本轮已读实际902/901行，静态结构正确，支付/跨日另B。',
    '752d2a5d；audit.json/daily_902_group_correct：KvkTask145.Group=Parameter1=3933、147=3934，901仍1105；其Reward98222424/432实际存在。')
put('PC-059 PC-060 PC-061 must-check-120 must-check-124','A','通过','逐用途重算并核共享组实际内容，关闭单价检查；不以含赠品毛价反推净价。全服余额/人数总敞口仍列B，旧共币清理授权另C。',
    'static_recheck_1307.json/all_recycle_units：1542每次耗9820047×1，R2100真实1002×1；9820048为兑换币→R82062012真实11001×1；230015在ShopItemCfg1603001..4用于兑换。符合11-04新规则。N个钥匙=N钻，N勋章=N个1分钟通用加速；实际N未假定为0。')
put('must-check-005','A','通过','已逐项检查新增付款SKU覆盖；原把本条“新建包要追加”扩大成全部线上外部付款实例未核。外部窗口/全购订单仍归must141等B。',
    'static_recheck_1307.json/whitelist_scoped_cash_skus：45个IsOn1/Price非零/GemPrice空的新增真金SKU，在10072147/154/155/158/159五张白名单差集均0，含4个BP授权包及锚点/连锁/每日。')
put('must-check-010','A','通过','先追消费者，否定“所有连锁5个背景必须清空”的范围扩大；不盲删正在被读取的底图。',
    'code_recheck_1307.json/background_consumption：Chain5089 mode0→UIChainPack.ChainItem.cs:79-84实际读BottomBg；其余4字段此链不读。Chain5090 mode9→UIActvPreorderPack.cs:99页面用prefab、254-370不读5字段。')
put('must-check-029','A','通过','已查实际排序/公式消费者，追加物理顺序不会破坏本包BP与卡等级读取。',
    'code_recheck_1307.json/order_checks：BP40行ID=Group×100+Level，导表排序GroupIds；卡1131001..6=PropertyGroup×1000+Level且等级连续，导表检查公式，升级按数值等级取。')
put('must-check-057 must-check-056 precheck-list-017 precheck-list-032','A','通过','原只有DK字符串；现已逐key核默认平台双登记、Path对象、Git实体/meta GUID。实机加载/iOS覆写/LFS载荷另B；圣诞主题交付另C。',
    'borrowed_assets.json新复跑：73/73 Display/Path/Git对象/meta通过、failed=[]；static_recheck_1307.json/borrowed_default_dk。非空/正确登记不等于最终圣诞图已验。')
put('must-check-072','A','通过','已查真实宿主消费路径，无需强求调用某一个帮助函数；动态按MainActvID/实例GroupId取真实子活动。',
    'code_recheck_1307.json/routing：UIActvVoyage.cs:1108-1148按实例GroupId找唯一Type13；Server/Center按Schedule创建子活动；12284宿主154，12285..88宿主152，静态引用完整。')
put('must-check-103 precheck-list-048','A','通过','原Text合并alias造成diff删除行，不能据行删除数推断业务Key丢失；现按官方CSV解析、首列活alias与16语值逐键核。缺译仍C。',
    'static_recheck_1307.json：38表基线旧字节完整；107899个旧业务活Key值不变/丢失0、312新增；旧报告107902多计optional/string/键值三个表头。ddcd014仅新379241独立文本16语删末条，旧15015全部保持，voyage_rule_fix_1307.json。')
put('must-check-119 precheck-list-021 gate-festival-006 bug-lib-036','A','通过','已逐SKU核数量列与币价/限购，关闭未做三元组比较的缺口。折价估值/用户待选钥匙SKU另C，未擅改。',
    'numeric_recheck_1307.json/exchange：30↔30来源/新行双向覆盖，(ChangeItem,ChangeItemNum,NeedItem,NeedItemNum,Limit)在已声明key/card换皮映射后0差异；完整逐行值在rows。')
put('precheck-list-020 bug-lib-025','A','通过','已展开奖励逐档逐轨对照，没有至尊轨复制遗漏。满级适配活跃度/整体ROI独立C，不由同源证明。',
    'numeric_recheck_1307.json/bp：40等级×3轨=120格逐ItemID/数量/权重展开，0差异；9224至尊128新钥匙+15000钻，9225至尊128罗盘+15490×1+15000钻，与来源一致。')
put('precheck-list-025','A','通过','现已双向检查来源与新增行、声明引用及新道具功能入口；正式主体/资产占位仍明列C，不把来源缺陷当通过。',
    'source_full_delta_1307.json两侧1081映射均存在；audit.json/new_ref_errors=[]；新卡9820049→Obtain965248→AO10072152、BP40ID、902两行及5锚点双向门禁已修752d2a5d。')
put('precheck-list-057','A','通过','原仍引用TC0失败旧日志，已由两次完整本地导表新证据替代。',
    'export_after_review_1307.log完整ExportTable.py exit0，本人D盘WT/table_exporter；ddcd014规则修正后再导。前次16da白名单导表exit0亦留存。ProtoGen实际生成，未触发Jolt/Jenkins或部署。')
put('gate-config-003','A','通过','按实际项目选择引用权威源。activity-check的activity_* Google QA表是P2体系，不能套到X3英文schema；本包声明外键与手工参数均离线核通。',
    '已读activity-check/SKILL.md支持表与p2_gsheet_config；X3 audit.json/new_ref_errors=[]，602Reward/63Pack/所有新表声明引用存在，BP/902/锚点/新卡参数另专项检查。完整导表exit0，不伪造P2 QA查询。')
put('bug-lib-017','A','通过','已将最小实际概率与生成字符串/客户端消费对照，原没有实际计算就写概率未核。',
    'numeric_recheck_1307.json/probability_display：福箱权重1/111112，deal_float_val三位产0.001%，UIActvCrafting.cs:489传WeighStr，概率槽直接绑字符串；许愿6项Shuffle=1/6，非数值取整成0。')

put('must-check-007','A','通过','已逐项追真实创建day索引、刷新、限购和终奖防重，纠正每天重买全5档的敞口假设。运营真实窗口和实际付费/终奖/日免人数另B，不伪填0。',
    'numeric_recheck_1307.json/daily_pack及.md：98283五槽各BuyCount1，day0..4在0/24/48/72/96小时解锁，PackDailyRefresh空；GiftMeta.Activity.cs:325-343、ActivityMeta.Pack.cs:48-71/88-125。满购$24.95=50罗盘+200钥匙+12500钻+125VIP；总量10P/20P+100B/2500P/25P/500F。')
put('precheck-list-040','A','通过','已对本包真实奖励闭包展开铭牌四样静态链，不拿全表无关条目当本包问题。最终返场映射另C、穿戴和画面另B。',
    'numeric_recheck_1307.json/nameplate_reachability与.md：335组/203物品可达3件Category2：82043→132、82044→127、82045→128；各DK_np_ID/_other/_map九图注册/实体及实际共用消费链已核，不存在字面ScreenBg/Type2Prefab字段，按真实消费链核。')
unknown_ids={r['条目ID'] for r in unknown}
Cgroups=[
('PC-003 PC-004 must-check-085 must-check-086 must-check-132 must-check-146', '跨期共币/发币消费窗或钥匙跨窗SKU尚未由用户决定；静态已证3791001共币194枚/人、全背包回收机制，以及集市160航海币买1钥匙限30。不能以单价合规代替清理授权。','用户/leader确定币种、消费窗、最终清理AO；集市等用户选，leader建议A=本期不卖福箱钥匙','合并/部署前拍板，当前未定'),
('PC-010 must-check-113','三期抢购共Priority992/Content8233是否同时开依赖尚未确认的各期窗口；代码结构已核，不擅定排序/时间。','leader/运营给三期正式窗口与入口顺序','部署前，日期未定'),
('PC-011 PC-012 must-check-046 must-check-047 must-check-055 must-check-063 must-check-101 must-check-096 precheck-list-038 bug-lib-024 bug-index-051 bug-index-062 bug-index-102','圣诞主题图/卡动态需求未定稿；73个DK默认静态链已核，原68+共享事件5。最终换图及规格不能由旧图路径名推断已批准。','用户/美术owner定稿；配置owner克隆共享岛组/事件后只换圣诞引用','主题资源12-01；动态需求未定'),
('must-check-021 must-check-032 must-check-077 must-check-150 precheck-list-022 precheck-list-024 precheck-list-036 precheck-list-023 gate-festival-004','正式英雄/卡/主城/其他返场资产映射、宣传与获取条件未定；1085英雄A/卡97、81158、15495和旧收藏箱仍占位。离线路由存在已核，不能批准最终投放。','用户/leader定款、英雄职业、返场口径；资产owner给正式ID','未定；建议12-02封包前'),
('must-check-002 must-check-074 must-check-075 must-check-130 must-check-133 must-check-135 must-check-147 precheck-list-028 precheck-list-031 gate-config-008 gate-festival-013 gate-festival-001 bug-index-044 bug-index-050','静态数量/公式现已算清，剩余是数值适配/价值或正式窗口决定：BP实际28500/36000、卡20需求/31名义投放、跨服总榜门槛空、成就包联盟箱空、自选箱81候选无钻店价。依令不擅改母版数值或把未知价值补0。','用户/数值owner定接受/调整；运营给窗口，数据owner给目标人群与价值依据','合并前明确；尚未定'),
('must-check-026 precheck-list-019','已完整dump间接共享Reward18组并列实际物品；原把逐组dump未做与价值未定混写。内容闭包已核，但返场/自选箱当前最高选项价值及总敞口缺定价依据。','数值owner给当前价值表/返场接受依据','未定；正式投放前'),
('must-check-003 bug-lib-016','展示链静态已追，签到顶栏3791001与实际发币一致；仍依赖正式圣诞币种及预览主体/卡面映射，不按旧币名字直接判配置BUG。','用户/leader及美术/资产owner','未定；建议12-02封包前'),
('must-check-112 gate-festival-008 bug-lib-005 bug-lib-006 bug-lib-018 bug-index-110','已确认真实缺译/旧主题，不再泛写未核；正式文本/规则标题与UI/错误码期待集合需本地化闭环，未定资产名依赖用户。','文案/本地化owner补译与语义校对；用户给最终名称','具体日未定；上线前补齐'),
('gate-config-009','新ID三主线碰撞检查已核，仍缺节日预留号段/登记制度的owner确认；不把“没撞号”写成已核预留规范。','leader/配置号段owner确认登记','合并前'),
('PC-002 precheck-list-001','已离线汇总225历史台账、204唯一Jira号并按origin/dev标题/改动文件查修法；仅86号有标题命中，其余标题未命中不等于没修。修复提交归属/继承证据需研发索引确认，不能伪造全量已修。','研发/QA历史BUG owner提供未命中项修复SHA或明确无需复验依据','上线前；不据此断言118个BUG未修')]
for ids,reason,owner,deadline in Cgroups:
    for rid in ids.split():
        if rid in unknown_ids and rid not in dec:
            put(rid,'C','不通过',reason,'numeric_recheck_1307.json、static_recheck_1307.json、code_recheck_1307.json、history_fix_types_1307.json及本条原始行证据；依赖逐项留在C待定表。',owner,deadline)

# Every residual row has an explicit environment/data reason and its own original scenario.
for r in unknown:
    rid=r['条目ID']
    if rid in dec:continue
    deployment=bool(re.search('iGame|提单|服列表|分页|服务器镜像|配置生效|售卖窗口|多期时间窗',r['条目原文'])) or rid in {'PC-005','PC-013','PC-015','PC-021','PC-046','PC-047','PC-048','PC-049','PC-050','PC-051','PC-052','must-check-079','must-check-083','must-check-088','must-check-141','precheck-list-016','precheck-list-053','precheck-list-054','precheck-list-056','precheck-list-059','precheck-list-064','gate-festival-003','gate-festival-012'}
    data=rid in {'must-check-076','must-check-122','must-check-125','must-check-128','precheck-list-029','precheck-list-062','bug-index-007','bug-index-214'}
    if rid=='precheck-list-065':
        reason='六事故已严格离线重跑：5例命中各自对应BLOCK；缺单例因NOT_QUERIED无真实iGame留存快照，不能用PAY-F00阻断冒充该事故的AO缺单BLOCK。'
        ev='six_incidents_OFFLINE_1307/regression-results.json及6例实际命令/输出；missing_ticket为未闭环，不声称六例全过。'
        owner='运营/QA在获准环境提供完整真实iGame历史留存快照'
    elif deployment:
        reason='TSV/源码/导表只能证结构；此条要求真实活动实例、状态、绝对时间窗/服或运行镜像。同包禁止iGame/Unity，未取得这些环境证据，不把计划日期/TC0当已部署。'
        ev='static_recheck_1307.json/deploy_structure：15独立+5随宿主，结构已核；本条具体实例核对仍需逐项执行原文场景。'
        owner='leader安排运营/QA核正式提单、实例/服和镜像；只读取证亦须由授权环境执行'
    elif data:
        reason='单位用途、数量和计算公式已离线核；总余额、持有人数/目标服买家分布只能由真实环境数据得到，未知未补0，母版一致不代替总敞口。'
        ev='static_recheck_1307.json/all_recycle_units与numeric_recheck_1307.json公式；须补真实N/D/P/B/F，逐项场景见原文与原证据。'
        owner='数据/运营owner提供真实余额、人数与服群统计，数值owner确认总敞口'
    else:
        reason='此条验收对象是实际触发后的UI、支付、跨日/重登、邮件到账、排序、穿戴或属性状态；离线引用存在不能证明该状态变化。本条静态配置/消费者已能核的证据随行保留，待QA按原场景补实测。'
        ev='code_recheck_1307.json、numeric_recheck_1307.json及原行具体表/ID；要求在本期AO10072142..161实际实例重验，不继承“旧活动已修”结论。'
        owner='QA/研发在获准Unity/beta/真机环境执行，支付由商店/支付owner配合'
    put(rid,'B','不通过',reason,ev,owner,'上线前；若需正式ID/图先等对应C交付')
assert set(dec)==unknown_ids,(set(dec)-unknown_ids,unknown_ids-set(dec))

# Explicit disposition of the other twenty; no blanket "all repaired" statement.
twenty_pass={'must-check-118':'BP至尊轨与母版逐Item一致；照母版约束下并非本轮漏抄养成。',
 'bug-lib-035':'配置Sort与母版一致，实际导表按Sort降序/售罄置后，无引擎按价格排序要求。',
 'gate-festival-010':'TopResource全局顶栏读StorageMeta.GetItemNum；不是本活动Reward预览，原比较条件错。',
 'bug-lib-013':'具体902参数缺陷已修752d2a5d并静态重读；没有具体缺配置证据的泛化silent-return风险不能继续作为已证本包缺陷，实机无响应另B。'}
twenty=[]
for r in other:
    rid=r['条目ID'];fix='';result='不通过';category='C'
    if rid in twenty_pass:
        result='通过';category='A';reason='误报/具体静态缺陷已修：'+twenty_pass[rid]
    elif rid=='precheck-list-050':
        category='B';reason='导表硬门禁已修16da，ddcd014后完整export exit0；无报错/无崩溃为运行场景，不能转通过。'
    elif rid=='must-check-012':
        reason='真正文错误已修ddcd014：379241独立alias16语删无依据的第5条，旧15015不变；同条规则标题仍有马戏外语及其他新正文缺译，完整条目仍C不通过。';fix=HEAD
    elif rid=='must-check-126':
        reason='真生命周期风险：回收整背包余额、不同cfg共币不互保。3791001/230015继续共币、清理AO与提示须用户决定，当前未修，不冒称已闭环。'
    elif rid=='must-check-070':
        reason='真美术/映射待定：1085英雄A、卡97大小图仍占位，等用户定卡/美术owner交付，不以Obtain965248已修抵消。'
    elif rid=='gate-festival-002':
        reason='真未闭环：BP/锚点/902/Obtain/白名单与导表已修；翻译/正式映射/共币决策/运行仍有明确B/C，未全部接受或完成，不通过。'
    elif rid=='must-check-111':
        reason='部分误报已纠正：三条zh馬戲巡遊可Big5编码；真实缺译/旧主题仍在，分开判据，完整条目等待本地化。'
    else:
        reason='真缺译/主题词残留，允许后补但当前未修不通过；Key存在不等于15外语已填。具体样本：AO10072142/拼图1867/Chain5090仅cn，Rule标题379241..243外语仍Circus Parade/馬戲巡遊。正式资产或币种映射另等用户，不改旧共享定义。'
    evidence='20条非未核_复核_1307.md逐ID源码/表行；'+('voyage_rule_fix_1307.json、export_after_review_1307.log；' if fix else '')
    owner='' if result=='通过' else ('QA/研发' if category=='B' else '本地化/文案owner')
    if rid=='must-check-126':owner='用户/leader决定共币清理口径，配置owner落实'
    if rid=='must-check-070':owner='用户确定英雄卡名，美术owner交卡面及派生图'
    if rid=='gate-festival-002':owner='leader分派本地化/美术/数值与QA各未闭环项'
    twenty.append(dict(条目ID=rid,分类=category,本轮结论=result,真问题或误报与处理=reason,已修commit=fix,证据=evidence,等谁=owner))

updated={r['条目ID']:r.copy() for r in original}
for rid,d in dec.items():
    row=updated[rid];row['结论']=d['本轮结论'];row['证据']=f"[13:07 {d['分类']} {HEAD[:12]}复核] {d['为什么没核及本轮处理']} 证据：{d['本轮证据']}"+(f" 等谁：{d['等谁']}；截止：{d['截止']}。" if d['等谁'] else '')+' 原具体场景证据：'+row['证据']
for d in twenty:
    row=updated[d['条目ID']];row['结论']=d['本轮结论'];row['证据']=f"[13:07二十条逐项复核] {d['真问题或误报与处理']} 证据：{d['证据']}"+' 原记录：'+row['证据']
for f in sorted(BACK.glob('ledger_part*.csv')):
    rows=list(csv.DictReader(f.open(encoding='utf-8-sig')));fields=list(rows[0])
    with (R/f.name).open('w',encoding='utf-8-sig',newline='') as out:
        w=csv.DictWriter(out,fieldnames=fields);w.writeheader()
        for r in rows:
            now=updated[r['条目ID']];assert [r[k] for k in fields[:3]]==[now[k]for k in fields[:3]]
            w.writerow({k:now[k]for k in fields})
def writecsv(name,rows):
    assert rows
    with (P/name).open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
classified=[dict(条目ID=r['条目ID'],台账文件=r['台账文件'],条目原文=r['条目原文'],原证据及占位=r['证据'],**dec[r['条目ID']]) for r in unknown]
writecsv('216条_A_B_C分流_1307.csv',classified)
writecsv('A类_离线复核结果_1307.csv',[r for r in classified if r['分类']=='A'])
B=[r.copy() for r in classified if r['分类']=='B'];C=[r for r in classified if r['分类']=='C']
for r in B:
    r['验证动作']='在本期真实实例逐项执行原文场景：'+r['条目原文']
    r['通过判据']='补齐与原文验收一致的状态/到账/显示/计数证据；禁止以引用存在、导表exit0或旧活动已修代替本期实证。'
    r['证据形式']='实际AO cfg/实例ID、服、UTC时间、客户端/服务端版本；对应流水/日志，必要时画面/前后状态；记录预期与实得。'
    if r['条目ID']=='precheck-list-040':
        r['本轮证据']+=' 已实际展开335Reward组和203可达Item：3件Category2铭牌82043→132、82044→127、82045→128，非全表无关327/342；numeric_recheck_1307.json/nameplate_reachability。穿戴/画面与最终返场资产映射仍B/C。'
writecsv('B类_上线前实机清单_1307.csv',B)
writecsv('C类_逐项待定表_1307.csv',C)
writecsv('20条_逐项处理结果_1307.csv',twenty)
allC=[dict(条目ID=r['条目ID'],项=r['条目原文'],现在用的占位及证据=r['原证据及占位'],待定原因=r['为什么没核及本轮处理'],等谁=r['等谁'],截止=r['截止']) for r in C]
for d in twenty:
    if d['分类']=='C' and d['本轮结论']=='不通过':
        old=next(r for r in other if r['条目ID']==d['条目ID'])
        allC.append(dict(条目ID=d['条目ID'],项=old['条目原文'],现在用的占位及证据=old['证据'],待定原因=d['真问题或误报与处理'],等谁=d['等谁'],截止='主题美术12-01；其他具体日未定，合并/投放前闭环'))
writecsv('C类_全部待定表_1307.csv',allC)
runtime20=next(d for d in twenty if d['分类']=='B')
B.append(dict(B[0],条目ID=runtime20['条目ID'],条目原文='无报错、无崩溃',原证据及占位=next(r['证据']for r in other if r['条目ID']==runtime20['条目ID']),本轮证据=runtime20['真问题或误报与处理'],为什么没核及本轮处理=runtime20['真问题或误报与处理'],验证动作='逐一打开本包页面、执行触发/领取/跨日/关闭重开并查客户端和服务端日志',等谁='QA/研发'))
writecsv('B类_全部上线前实机清单_1307.csv',B)
# Extra B checks remain explicit even where an original static-only rule now passes.
extras=[
 {'关联条目':'PC-020','场景':'活动开/关与未拥有状态，5锚点包展示、购买和现金回调，须门外拒购、门内到账'},
 {'关联条目':'PC-055/056','场景':'真支付后902推进、跨日清零/刷新；未支付/已领奖/重复回调防重'},
 {'关联条目':'PC-059/060/061','场景':'提供全服真实余额/持有人数、估总敞口；3791001/230015先取得用户清理口径'},
 {'关联条目':'must029/057/056/072/pre032/pre040','场景':'新成品包实载图标/图、BP升级/卡升级/宿主入口；3铭牌132/127/128实际使用/穿戴/显示，含iOS覆写、LFS载荷与各平台加载'},
 {'关联条目':'must007','场景':'按真实活动起止验证5槽购买/日免/终奖防重，提供实际P/B/F，公会旁路与累充奖励另计'},
 {'关联条目':'bug-lib013/017','场景':'本期领奖/活动打开无静默无响应；概率UI真实显示不为0%并与生成字符串一致'}]
writecsv('B类_静态通过项的运行补测_1307.csv',extras)
counts=Counter(r['结论']for r in updated.values());categories=Counter(r['分类']for r in classified)
summary={'head':HEAD,'original_failed':236,'original_unverified':216,'category_counts':dict(categories),'A_results':dict(Counter(r['本轮结论']for r in classified if r['分类']=='A')),'ledger_after':dict(counts),'other_20':dict(Counter(r['本轮结论']for r in twenty)),'twenty_pass_ids':list(twenty_pass),'partial_fix_commit':HEAD,'runtime_tests_executed':False,'no_merge':True,'all_original_rows_and_first_three_columns_preserved':True}
(P/'review_1307_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
print(json.dumps(summary,ensure_ascii=False,indent=2))
