"""Read frozen X3 git-show snapshots/P2 evidence and publish a read-only item audit.

No config repository writes or SQL execution. SQL receipts retain their own windows.
"""
from pathlib import Path
import base64,csv,hashlib,html,io,json,re

R=Path(__file__).resolve().parents[1]
E=R/'月亮球兑换券_调查证据'
S=R.parent/'_sources'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def table(name):
    rows=list(csv.reader(io.StringIO((E/name).read_text(encoding='utf-8-sig')),delimiter='\t'))
    i=next(i for i,x in enumerate(rows) if x and x[0]=='ID')
    return [dict(zip(rows[i],x)) for x in rows[i+1:] if x and x[0].isdigit()]
def mdtable(h,rs):
    return '\n'.join(['|'+'|'.join(h)+'|','|'+'|'.join(['---']*len(h))+'|']+['|'+'|'.join(str(v).replace('|','／').replace('\n','<br>') for v in x)+'|' for x in rs])
items={x['ID']:x for x in table('Item__Item.tsv')}
def item(i,q=1):return items.get(str(i),{}).get('Name','道具')+f'（{i}）×{q}'
names=load(E/'候选16语.json')
shops=load(E/'弹珠候选商店.json')
source=load(S/'p2_slot_config_2188_rows_20261029T170523Z.json')
ev=0;box=0;weights={}
for x in source['matches']:
    for a in json.loads(x['fields']['A_ARR_reward']):
        if a['id']==111130223:
            weights[a['val']]=weights.get(a['val'],0)+x['weight_from_component_21219742']
            ev+=a['val']*x['weight_from_component_21219742']/1e6
        if a['id']==111130233:box+=a['val']*x['weight_from_component_21219742']/1e6
assert weights=={12:200040,32:250005,80:92965}
tasks=load(S/'p2_slot_config_2115_rows_20261029T170523Z.json')
daily=[]
for x in tasks['matches']:
    f=x['fields'];rs=json.loads(f['A_ARR_reward'])
    q=sum(a['asset']['val'] for a in rs if a['asset']['id']==111130223)
    if q:daily.append({'id':f['A_INT_id'],'qty':q,'daily_reset':f['A_INT_daily_reset']})
assert sum(x['qty'] for x in daily)==93
raw_items=load(S/'p2_slot_config_1111_rows_20261029T170913Z.json')
chest=next(x['fields'] for x in raw_items['matches'] if x['fields']['A_INT_id']=='111130233')
drop=json.loads(chest['A_MAP_category_param'])['drop']['args']
box_ticket=sum(a['num']*a['wgt']/1000 for a in drop if a['id']==111130223)
assert abs(box_ticket-5.4)<1e-9
aud={'source_ref':'origin/dev_festival','source_commit':'3632a379b6e160a12cc19377ee3330d533cc080b',
 'x3_exact_item_exists':False,'x3_exact_name_exists':False,'x3_exact_lc_exists':False,
 'p2_item_id':111130223,'p2_class':'event','p2_icon':151106641,
 'p2_main_ticket_weights':weights,'p2_main_expected_tickets':ev,'p2_box_expected_count':box,
 'p2_box_expected_tickets_each':box_ticket,'p2_total_expected_tickets_with_boxes':ev+box*box_ticket,
 'p2_daily':daily,'p2_daily_max':93,'p2_exact_exchange_prices_verified':False,
 'x3_candidates':[1215,1218,1243],'slot_recommendation':'No P2 ticket or reused old currencies; retain proposed independent Star exchange coin; pending approval',
 'additional_supply_in_current_model':0,'numeric_model_changed':False,
 'limits':['X3 absence pertains to pinned origin/dev_festival, not proof of all historical branches or live inventories.',
 'Seven-day flows are observed through warehouse ingestion, not a full festival total or unique non-test cohort.',
 'Active-user daily balance is not an all-player/offline inventory snapshot.',
 'P2 QA exchange IDs known; 2116 live rows and localization not available due invalid_grant and stopped browser access.']}
(E/'调查结论.json').write_text(json.dumps(aud,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

parts=['''## 月亮球兑换券只读调查（14:43派单补充）

**结论：旧稿里的“月亮球·兑换券（P2）（111130223）”是 P2《Age of Apes》2026周年庆老虎机的普通兑换货币，不是 X3 既有物品，也不是星璃私密皮或互动解锁券。建议本期不投该 P2 道具、不借用弹珠旧币；只承接它的“普通兑换货币”作用，由当前方案中拟新增的星璃兑换币承担。此建议待拍板，未改奖池或配置。**

X3核对真源：`git show origin/dev_festival:gdconfig/tsv/...`，固定提交 `3632a379b6e160a12cc19377ee3330d533cc080b`。Item、Text及全部589份TSV检索均未找到“月亮球”、111130223或`LC_EVENT_slot_2026anni_ticket`文本键。这里证明当前远端分支快照未配置，不能扩大成“所有历史分支和生产环境从未出现”。

### 身份、16语与图标

X3没有该道具的ID、类型、描述、16语名称或图标；没有对应兑换店或活动可判断开关，也没有可确认的X3最近投放节日。“月亮球兑换券”这几个字来自原P2参照栏，不应继续当作X3奖励名称。P2实物ID是111130223，`event`类，图标DisplayKey为151106641；名称/描述分别引用`LC_EVENT_slot_2026anni_ticket_name`和`LC_EVENT_slot_2026anni_ticket_desc`。1111表的内部注释是“周年庆2026老虎机-月亮球（兑换券）”，不是16语译文。P2的`A_FLT_value=1000`没有被证实为X3钻石价，不能折成$2或拿来算本期ROI。

以下是**用途最接近的三个X3候选**，不是同物异名：
''']
parts.append(mdtable(['候选实物','类型/使用','实际描述','图标键'],[[item(i),'Type=1虚拟资产；UseType=0',items[str(i)]['Desc'],items[str(i)]['DK_Icon']] for i in [1215,1218,1243]]))
for i,png in [(1215,'icon_global_marble_coin.png'),(1218,'icon_global_marble_ticket.png')]:
    b64=base64.b64encode((E/png).read_bytes()).decode()
    parts.append(f'<p>{html.escape(item(i))}实际图标：<img alt="{html.escape(items[str(i)]["Name"])}" width="80" height="80" src="data:image/png;base64,{b64}"></p>')
parts.append('两个弹珠图标已按当前Git对象/本地LFS内容SHA核对，Display_Item中的GUID均闭合；黑五勋章图标键及GUID已查到，但当前本机没有对应版本的LFS图像，未伪造预览。原P2月亮球151106641图像也未取得，不能借用候选图片冒充。')
langs=list(names['TXT_Item_Name_1215'][0])
parts.append(mdtable(['语言','月亮球券在X3','弹珠币（1215）×1','高级兑换券（1218）×1','黑五纪念勋章（1243）×1'],[[lang,'未配置',*[names[f'TXT_Item_Name_{i}'][0][lang] for i in [1215,1218,1243]]] for lang in langs]))
parts.append('16语逐格抄自当前`Text__Text.tsv`实际文本，未自行翻译。完整描述16语与字段快照见证据目录`候选16语.json`、`Item__Item.tsv`。')
parts.append('''### X3候选投放、实际持有与现在还能不能换

弹珠币（1215）来自弹弹乐普通落槽/幸运环；高级兑换券（1218）来自福利关落槽，且能从庆典弹弹乐宝箱（1231）/（1241）的Reward2093/2094随机获得150张（权重1800）或300张（权重1000）。礼包212112“万圣阿迪娜弹弹乐礼包5+”及231612“特惠连锁首购”的Reward分别直接给高级兑换券（1218）×100。普通商店、兑换商店中没有“月亮球券”；候选道具也不能因为名字类似就等同它。

配置的最近候选节日是万圣阿迪娜弹弹乐：ActvOnline **101042** → Content8511 → ShopGroup **172** → 普通页签1721 / 高级页签1722。此前周年庆典弹弹乐101030 → Content8501 → ShopGroup166 → 1661/1662，使用相同两种币。两AO当前IsOn=1、TimeController=0，表示保留配置/手工部署链，**不能只凭TC=0判断线上关了**。

数仓实际口径：游戏1090、TRINO_HF、`iceberg.v1090`；资产ID必须写`Item_1215`等前缀。以下只报成功查询的范围，不把无记录当全历史零投放：
''')
flow=load(E/'x3_recent_asset.json');balance=load(E/'x3_latest_balance.json')
parts.append(mdtable(['实际资产','10-30～11-05累计增加','同期消耗','发生变动玩家','11-04活跃持有人','11-04活跃余额'],[[item(x['asset_id'].split('_')[1]),f"{x['added']:,}",f"{x['used']:,}",f"{x['observed_users']:,}",f"{next(y['holders'] for y in balance['result']['data'] if y['asset_id']==x['asset_id']):,}",f"{next(y['units'] for y in balance['result']['data'] if y['asset_id']==x['asset_id']):,}"] for x in flow['result']['data']]))
parts.append('''上述为取数时已入仓数据，11月5日不是完整自然日；未限定单个活动实例，含同币开箱、礼包和券兑币，不能叫“万圣节整期新投总量”，增加与消耗也不能相减推算全玩家存量。11月4持有取`dl_active_user_asset_balance_d`，仅该日活跃玩家且余额>0，不含离线全量玩家；不能把两币持有人数相加当去重人数。当前维度表没有111130223/Item_111130223/月亮球名称；同窗口流水与11-04活跃快照都没有月亮球或拟新增星璃兑换币3791002记录。3791002不是已分配ID，查它仅排除历史草案号码，不为新币占号。

**有线上使用证据**：11-04～11-05 ODS中仍见`actv_marble_ring_reward`、`actv_marble_slot_reward`；`shopitem_buy_item`明确命中`1721_1721008`和`1722_1722016`，最后一条框兑换是11-05 13:51:30；11-05 04:09:18礼包212112实际发高级兑换券×100。故只能说“至少仍有万圣店实际兑换及活动发币”，不能保证所有服务器当前都开，也不代表11-27老虎机窗口会继续开。数仓该次事件最晚至11-05 14:59:57（UTC+8），取数回执约15:31～15:35。

黑五纪念勋章（1243）是福箱101047/Crafting1521产出币，去101357/Content1357兑换，本轮15档已在正文完整列出。当前同范围未查到其增减/活跃持有，不等于将来黑五不投；不能与月亮球券混为一物。

### X3兑换比例：按真字段，不按旧备注

下表是有实际使用日志的万圣店172：每行花费换右侧实物；两个币没有任意双向兑换。当前1722008的备注写“1000”，**实际BuyNum=50、Price=10、ConsumeItem=1218，即10张高级兑换券换50枚弹珠币（1:5），不是1000枚**。日志也同时存在该行的出入资产。周年对应1662008同样应以完整字段清单核对，不能据备注推定。
''')
current=[x for x in shops if x['ShopType'] in ['1721','1722']]
parts.append(mdtable(['ShopItem行','花费实物','得到实物','Limit / BuyMax'],[[x['ID'],item(x['ConsumeItem'],x['Price']),item(x['ItemID'],x['BuyNum']),f"{x['Limit'] or '空'} / {x['BuyMax']}"] for x in current]))
parts.append('共27条万圣商品；周年20条与万圣27条的47行全量见`弹珠候选商店.json`及冻结`Shop__ShopItemCfg.tsv`。Limit空值不自行解释为永久不限；展示库存和运行时扣减仍按商店实现。福箱15档价格在正文第6节，本节不重复计入老虎机产出。')
parts.append('''### P2原版做什么、发多少

原版是P2 **周年庆2026老虎机抽奖21129553**，不是P2星璃英雄皮肤活动：月亮代币（111130222）×1是转动消耗，月亮球兑换券（111130223）是转动后赚取的普通商店货币；机甲核心（111130224）是另一类养成/大奖材料，不能把这两种物品合并。倍率配置为1/5/10。以下概率来自21219742挂载的216个联合结果，不是把三轴当独立事件：
''')
parts.append(mdtable(['原版结果','月亮球兑换券（P2）（111130223）数量','总权重/1000000','概率'],[['全不同',12,200040,'20.0040%'],['符号4两同',32,250005,'25.0005%'],['符号4三同',80,92965,'9.2965%']]))
parts.append(f'一次倍率1转动，直接期望 **{ev:.6f}张**；满月宝箱（P2）（111130233）期望{box:.6f}个/转，单箱以23%/23%/11%/1%分别给5/10/15/30张券，单箱券期望{box_ticket:.6f}张。只计券的直接与开箱合计 **{ev+box*box_ticket:.6f}张/转**；箱内其它奖励另计，不能重复把整个箱价值再加一次。余下箱子奖励是机甲核心2/4/8、成长线自选箱1或橙色万能碎片2，并非纯券箱。')
parts.append(mdtable(['P2每日任务','本档月亮球券（111130223）数量','每日重置'],[[x['id'],x['qty'],x['daily_reset']] for x in daily]))
parts.append('''六档全部做完每日最多93张券；这是完成相应符号收集条件后的上限，不是登录白送，也不据此假定原版节日持续七天。

**P2能兑什么、精确比例的证据缺口**：21129553明确挂了2116普通兑换21165441～21165445、21165487～21165499；21219756另挂全服限购21165486，并带机甲行军特效13960101达到3级、活动开始条件。说明它承接“常规兑换＋有条件全服兑换”体系，但本轮缺2116这些行的消耗和产出实值，**不能断言每行都耗月亮球券，更不能编造商品或比例**。P2原源快照为QA页签（2026-10-30取得），不代表生产已经开服或最近实际投放量。P2数仓维度表能确认111130223的登记名，仍不能替代兑换配置。

补取2116及P2原文16语时，GWS返回401 `invalid_grant`；浏览器访问主机不可用，原生浏览器工具因无法可靠识别当前URL停止，已停止所有浏览器输入。没有改登录或强行绕过；待leader提供2116这19条与1011相应LC键只读导出后可补齐，不影响“X3目前没有这件物品”及本期不复用旧币的建议。当前X3准备WT只有星璃老虎机币3791001的占位及旧单币逻辑，拟新增星璃兑换币/大奖核仍未落；不能把未推WT或讨论稿当远端已承接。

### 本期建议、位置与ROI（待拍板58）

推荐保留当前双币讨论方向：**星璃老虎机币（3791001）负责入场，拟新增星璃兑换币负责普通商店，拟新增星璃大奖核负责框/互动**。月亮球只是普通兑换币的P2来源说明，不再作为第三种X3货币；不放本期奖池、阶段或兑换商品，实际新增月亮球券数量为0。

普通兑换币沿正文的全不同10枚/符号4两同25枚/三同60枚、补给箱20/40/80枚、阶段累计720枚及每日奖励，含箱后的主池期望15.088565枚/消耗币保持不变；已有500普通/800私密、至尊仅榜、80核框/800核互动及15档货架建议均不因本次调查改变。**不是在现方案上再加一份18.377894张P2券**，因此本次调查对现有测算的增量ROI/投放敞口为0；不构成对既有未知估值材料的新增安全背书。

不建议直接复用1215/1218/1243：旧币有存量和跨活动出口。若接入星璃店，玩家可用往期余额换本期奖励；即便新增币投放为0，也会产生库存兑换敞口。11-04活跃快照已有34406970弹珠币、828605高级券，只是已观察到的存量，不能拿它当全量上限。按当前万圣店每张互动信物1000高级券、每人限3的简单静态上界是floor(828605/1000)=828枚（还未扣个人限购、碎余及资格），不是828枚实际兑换预测。

同物对照也证明不能1:1改名：传奇技能书（19003）×1在万圣店需350弹珠币，本方案需80星璃兑换币，票面比4.375；万能传奇信物（52003）×1首批是850弹珠币对400星璃兑换币，比2.125，常规1700对800也是2.125。不同品类比例不一致，这些只是单商品价格比，不是新老币汇率。高级券换框500/互动1000，而本方案大奖核框80/互动800，比例也不相同；不能把高级券票面价直接替换大奖核80/800的论证。

**待拍板58：是否采用“不投P2月亮球券、不借弹珠存量，使用本期独立星璃兑换币”的承接方式？** 若改选旧币，须先补全量持有分布、个人库存/消耗、旧活动结算和所有兑换出口，再重算商店ROI、养成敞口与价格；若另加第三种币，须另定获取、用途、16语、图标和回收，不能只换名称。六条用户已定方向不重问。

### 可追溯证据与未核边界

配置逐表原始字节、16语、47条商店行、图标GUID/图片SHA、三组成功数仓SQL及返回、P2冻结源SHA均在`月亮球兑换券_调查证据/`；唯一机器入口`调查结论.json`，完整指纹`来源指纹.json`。所有SQL只读，未导表、未改配置、未动共享Unity、未推未合。最新线上是否覆盖每个服、P2商店具体比例、X3全历史投放和全离线持有均未核，不用局部无记录冒充全量零。
''')
out='\n\n'.join(parts)+'\n'
(E/'月亮球调查.md').write_text(out,encoding='utf-8')
paths=list(E.glob('*.tsv'))+list(E.glob('*.json'))+[S/x for x in ['p2_slot_config_2188_rows_20261029T170523Z.json','p2_slot_config_2115_rows_20261029T170523Z.json','p2_slot_config_1111_rows_20261029T170913Z.json','p2_slot_config_2121_components_20261029T170208Z.json','p2_slot_config_21129553_20261029T165940Z.json']]
(E/'来源指纹.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.name!='来源指纹.json'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'p2_expected_tickets':aud['p2_total_expected_tickets_with_boxes'],'candidate_shop_rows':len(shops),'halloween_rows':len(current),'languages':len(langs),'section':str(E/'月亮球调查.md')},ensure_ascii=False))
