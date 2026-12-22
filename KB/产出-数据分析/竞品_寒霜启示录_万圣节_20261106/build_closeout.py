"""Build the local closeout from already archived sources. No network access."""
from pathlib import Path
from datetime import datetime
import json, html, re, hashlib
from collections import defaultdict

ROOT=Path(__file__).parent
SRC=ROOT/'sources'
OUT=ROOT/'证据_寒霜启示录万圣节_20261106.html'
E=html.escape
SOURCES={}
def source(key, label, quotes):
    meta=json.loads((SRC/(key+'.json')).read_text(encoding='utf-8'))
    raw=(SRC/(key+'.txt')).read_text(encoding='utf-8')
    norm=' '.join(raw.split())
    count=0
    for en,zh in quotes:
        assert ' '.join(en.split()) in norm, (key,en)
        count+=len(en.split())
    assert count<=25,(key,count)
    SOURCES[key]={'meta':meta,'label':label,'quotes':quotes,'words':count}

source('official_tweet','官方（官号原文，经公开镜像读取）',[
 ('Chiefs ranked 11–200 who reach the required points','第11–200名且达到要求积分'),
 ('Permanent [Nocturnal Rider Name Card]','永久 Nocturnal Rider 名片'),
 ('unlock a festive March Skin','解锁节日行军皮肤')])
source('official_preview','官方（官方Wiki公告）',[
 ('Top 1-25: ranking rewards unchanged.','前1–25名：排名奖励不变'),
 ('Top 26+: extra Permanent Name Card','第26名以后：额外永久名片'),
 ('Certain items may different based on server progress.','部分道具随服务器进度不同')])
source('official_october_wiki','官方（官方Wiki版本预告）',[
 ('Royal Counselor Justus','新专家 Justus'),
 ('10/26/2026','2026年10月26日'),
 ('They offer no combat stats/bonuses','礼物不提供战斗属性或加成')])
source('justus','第三方（WoSTools；技能数值未实机复验）',[
 ('Dynasty Honor Chests','王朝荣誉宝箱'),
 ('up to 40 chests a day','每天最多40箱'),
 ('73,500 Books of Knowledge','73,500本知识之书')])
source('old_shop_2024','官方Wiki·社区攻略（页面标注2024-04-10，可后续编辑）',[
 ('April 10, 2024','2024年4月10日'),
 ('Widget / Mythic General Shards','专属装备材料／神话通用碎片')])
source('old_shard_2024','第三方（页面标注2024-04-15）',[
 ('Mythic General Hero Shard','神话通用英雄碎片')])
source('old_treasure_2024','第三方（2024寻宝攻略；可后续编辑）',[
 ('Mythic General Hero Shard x10','神话通用英雄碎片10片')])
source('shard_item','官方（官方Wiki道具说明）',[
 ('Reddem for shard of a summoned Legendray Hero (excluding Natalia and Jeronimo).','兑换已召唤传说英雄的碎片；不含Natalia、Jeronimo。原文拼写照录')])
source('old_bluestacks','第三方（2025-10-31旧版对照）',[
 ('Ghoul Baron','旧版付费轨一'),('Scarlet Count','旧版付费轨二'),
 ('Baldur','2025同期新增专家之一'),('Fabian','2025同期新增专家之二'),
 ('October 30','旧版Wish House起始日'),('two Hunter Points','旧版每次攻击2猎人积分')])
source('vortex_change','第三方（开发者反馈转述）',[
 ('Starting with the 2026 Halloween event','从2026万圣活动起'),
 ('40 million points or ranking within the top 25','4000万分或前25名')])
source('treabar','第三方（2026-10-27攻略）',[
 ('The major 2026 change','2026主要变化'),
 ('10, 30, 70, 200, and 400 wishes','10、30、70、200、400次许愿')])
source('mone_skin','第三方／与官号条件冲突',[
 ('Finish in the top 10','排名前10'),
 ('Reach 12,500 Hunter Points','达到12,500猎人积分'),
 ('even outside the top 10','即便前10名之外')])
source('mone_event','第三方（2026-10-26攻略）',[
 ('Treat 40 million as the working figure until then.','4000万只是当时暂用数值'),
 ('Players in the top 25 keep their ranking rewards unchanged.','前25名维持原排名奖励')])
source('wostools_candy','第三方（工具站；本次实机未核）',[
 ('2 Mythic General Hero Shards','2片神话通用英雄碎片'),
 ('300 Hunter Points','300猎人积分'),
 ('100 Mythic General Hero Shards','100片神话通用英雄碎片'),
 ('top 200','前200名'),
 ('3h General Speedup','3小时通用加速')])
source('wostools_wish','第三方（通用轮次参考；服龄及本次实机未核）',[
 ('Kasia\'s Shop','Kasia商店'),
 ('10 × Mythic General Hero Shard','10片神话通用英雄碎片'),
 ('50 · limit 10','价格50，限购10份'),
 ('Wishful Packs','许愿券礼包'),('Wish Milestones','许愿里程碑')])
source('mone_wish','第三方（通用Wish House攻略）',[
 ('250 Dream Marks for 5 pieces','250 Dream Marks换5秘银'),
 ('10,000 Arena Coins','10,000竞技场币'),
 ('three per season','每赛季3个')])
source('shard_arena','第三方（常驻竞技场参考；本次实机未核）',[
 ('1x Mythic General Hero Shard','1片神话通用英雄碎片'),('2,500','2,500竞技场币')])
source('hall_heroes','官方Wiki·社区玩法攻略（当前服实机未核）',[
 ('1800 gems/shard vs 2500 gems/shard','英雄殿堂约1800钻／片，对照VIP店2500钻／片')])
source('alliance_2025','第三方（2025-03-03新增渠道说明）',[
 ('2 shards for 100,000 Alliance Tokens each','每片10万联盟币，限2片'),
 ('unlocks with server age','随服龄解锁')])
source('wrong_wishful_link','冲突／错引，已撤销为Wish House依据',[
 ('three reward slots','三个自选奖励槽')])

def mdlink(key,label=None):
    return f'[{label or key}]({SOURCES[key]["meta"]["url"]})'

shop=[
 ('100点装备经验组件×5',5,5,'每日1份','1币／个组件'),
 ('火晶×60',60,100,'本轮50份','5/3币／个'),
 ('神话通用英雄碎片×10',10,50,'本轮10份，共100片','5币／片'),
 ('幸运英雄装备箱×12',12,50,'本轮300份','25/6币／箱'),
 ('100点装备经验组件×24',24,50,'本轮300份','25/12币／个组件'),
 ('精华石×12',12,50,'本轮100份','25/6币／个'),
 ('秘银×1',1,50,'本轮60份','50币／个'),
 ('领主装备设计图×60',60,100,'本轮50份','5/3币／张'),
 ('领主装备材料箱×24',24,100,'本轮50份','25/6币／箱'),
 ('护符设计图×20',20,50,'本轮100份','2.5币／张'),
 ('护符指南×24',24,50,'本轮100份','25/12币／个'),
 ('1小时通用加速×24',24,40,'本轮100份','5/3币／小时')]
packs=[('每日免费包',0,1,'每日1次'),('Wishful 1',4.99,10,'每日1次'),('Wishful 2',9.99,18,'每日1次'),('Wishful 3',19.99,35,'每日1次'),('Wishful 4',49.99,80,'每日1次'),('Wishful 5',99.99,152,'每日3次')]
shards=[
 ('Kasia商店','50 Dream Marks／10片＝5币／片','本轮10份＝100片','wostools_wish','同币种常驻店未核；不可拿Dream Marks直接对比钻石'),
 ('Pumpkin每日宝箱','当日300猎人积分；150击、最多3000糖，整箱含2片＋3精华石＋3小时通用加速','每日1箱','wostools_candy','3000糖是整箱触发成本，不能全部分摊为2片的售价；随机攻击另有奖励'),
 ('Pumpkin目标选择箱','第三方称12,500猎人积分且前200；可选100片或主城皮肤','本次限购／重复领取未核','wostools_candy','100片为放弃皮肤的选项，非额外加送；积分数字／箱内容官方未核'),
 ('Wish House随机奖池','1券／次，可随机出碎片；固定单价未核','概率／份数依轮盘，未核','wostools_wish','券会产出多种奖励，不能按礼包券价当碎片售价'),
 ('常驻竞技场店','2,500竞技场币／片','限购未核','shard_arena','异币种，与Kasia不能直接比较折扣'),
 ('VIP商店','2,500钻／片（Wiki攻略对照值）','限购未核','hall_heroes','当前服价格未实机复验'),
 ('周期英雄殿堂','约1,800钻／片（Wiki攻略估算）','限购未核','hall_heroes','同攻略口径比VIP的2,500钻低28%；不是万圣专属折扣'),
 ('常驻联盟店','100,000联盟币／片','每周2片，需对应服龄','alliance_2025','2025新增的是购买渠道，不是神话碎片道具本身')]

section='''## 8. 新内容与设计变化 + 养成线兑换

> 2026-11-06 收口，**只使用11:45停手前已抓取的资料，无新增联网调研**。用户口径：“新养成线”看本次活动是否新拿到可继续养成的内容，同时看节日设计变化。以下覆盖初稿相冲突的判断；公开图／公告证据不等于本轮游戏实测。

### 8.1 用户关心的两个结论

1. **万圣节新增可养成对象：未核。** 已核的万圣奖励包括永久主城皮肤、Nocturnal Rider永久名片、累充节日行军皮肤和常规养成物品；没有足够证据认定此次新增英雄、宠物或专家进了万圣奖池，也不能据此断言完全没有。神话通用英雄碎片不是今年新出的养成道具：2024-04-10官方Wiki社区攻略、2024-04-15联盟总动员奖励表已出现，2024寻宝攻略亦有。首发日未核。
2. **Justus是同期新增专家，未证实由万圣获得。** 官方10月版本预告写10月26日向合资格服开放；万圣公告没有把Justus列为奖励。第三方介绍其产出Dynasty Honor Chests，帮助其他专家成长；“万圣可拿Justus／其专属养成材料”未核。2025的Baldur、Fabian不能当2026新增。
3. **能确认的设计增量是永久名片增加达标路径。** 2026公告：前25名维持排名奖；第26名以后达到要求积分，也能拿永久Nocturnal Rider名片，已有临时版按官号说明升级永久。2025攻略只描述阶段／总榜奖励，开发者反馈转述明确称2026开始引入达标路径。官方本次公告没有给数值；4000万分仍是第三方／前瞻值，未核。
4. **主城现行条件已澄清：前10名，或第11–200名且达标。** 官号原文明确排名边界；仅写“12,500点、不限名次拿皮肤”的攻略遗漏了条件。12,500这个数值与箱内100碎片选项仍仅第三方；是否今年首次增加这条主城路径，缺旧版官方规则，未核。
5. **累充给节日行军皮肤为官方确认，本年首次改法未核。** 原稿“所有来源未提及行军皮肤”撤回。南瓜攻击→积分BP、日常产糖、七阶段榜、宾果、变装、独立许愿店在2025攻略已有；目前看核心骨架延续，未证实整体玩法重做。Wish House档位的不同列表先保留差异，不据此判为今年改档。

来源与证据级别：
'''
for key in ['official_tweet','official_preview','official_october_wiki','old_shop_2024','old_shard_2024','old_treasure_2024','old_bluestacks','vortex_change','justus']:
    section+=f'- {mdlink(key)} — {SOURCES[key]["label"]}；抓取日期2026-11-06。\n'
section+='''
### 8.2 与往年设计对照

| 项 | 2025已知 | 2026已知 | 判断与来源 |
|---|---|---|---|
| 永久名片 | 旧攻略描述阶段榜＋总榜，未提达标保底 | 官号明确前25名／榜外达标永久 | 官方规则＋第三方年度变化转述；达标路径是已找到的明确增量 |
| 主城皮肤 | 旧版官方完整门槛未核 | 前10名；11–200名达标也给永久 | 官方当前规则；是否本年首改未核 |
| 行军皮肤 | 旧版累充完整奖励未核 | Top-up Benefits累充解锁节日行军皮肤 | 官方当前投放；新增皮肤样式或路径是否首次未核 |
| 核心玩法 | 南瓜攻击、积分轨、榜、日常产糖、宾果、许愿已存在 | 同一组模块仍在 | 第三方2025攻略＋官方2026公告，多源对照；不能因概览相同断言所有数值未改 |
| Wish House里程碑 | 本次未抓到2025完整档表 | treabar列10/30/70/200/400，工具站还列600/1000 | 第三方列表完整度不同，不能确认为版本改档；2026实机未核 |

对应来源：'''+mdlink('old_bluestacks')+'；'+mdlink('official_tweet')+'；'+mdlink('treabar')+'；'+mdlink('wostools_wish')+'；'+mdlink('vortex_change')+'。\n'
section+='''
### 8.3 Kasia商店12类商品

**币种统一为Dream Marks；这是WoSTools通用轮次目录，服龄、本期2026万圣节价格与库存未实机核对。** 数量是每份商品，限购数是份数。与常驻商店同币同物的完整价格表未获得，除明确列出的参考外，一律不判“更划算”。工具站美元估值不当作真实售价。

| 每份商品 | 价格（Dream Marks） | 限购 | 单位比例（本报告算术） | 比常驻商店 | 来源／可信度 |
|---|---:|---|---|---|---|
'''
for name,qty,price,limit,rate in shop:
    section+=f'| {name} | {price} | {limit} | {rate} | 未核 | {mdlink("wostools_wish","WoSTools")}／第三方通用表 |\n'
section+='\n秘银交叉核验：Mone写250币换5个，折合50币／个，与上表单位价一致，商品包装粒度不同；Mone另写竞技场10,000币／个、每赛季3个。**Dream Marks与竞技场币没有稳定兑换关系，不能判哪边便宜。** '+mdlink('mone_wish','Mone Wish House攻略')+'。\n'
section+='''
### 8.4 Wishful许愿券包

| 包 | 美元价 | 许愿券 | 每券价格（仅总价÷券数） | 限购 | 来源／可信度 |
|---|---:|---:|---:|---|---|
'''
for name,price,n,limit in packs:
    section+=f'| {name} | {price:.2f} | {n} | {price/n:.3f} | {limit} | {mdlink("wostools_wish","WoSTools")}／第三方通用表 |\n'
section+='\n礼包另带钻石、VIP经验、资源箱等；上表只比较取得券的名义单价，不是礼包整体ROI。许愿随机产出多物，**不能由$0.499／券推出碎片$0.499／片**。单看券价，$4.99包最低；常驻同款券包对照未核。\n'
section+='''
### 8.5 神话通用碎片渠道与常驻对照

官方道具说明：给已召唤英雄兑换碎片，排除Natalia与Jeronimo；不等于能用它直接解锁任意未拥有英雄。'''+mdlink('shard_item','官方道具页')+'。\n\n| 渠道 | 单价／条件 | 限购／数量 | 比较与边界 | 来源／可信度 |\n|---|---|---|---|---|\n'
for name,cost,limit,key,note in shards:
    section+=f'| {name} | {cost} | {limit} | {note} | {mdlink(key)}／{SOURCES[key]["label"]} |\n'
section+='''
以上是本轮资料覆盖的渠道，不是全游戏穷举。3000糖是每日宝箱的无免费攻击上限估算；免费攻击会减少实际花糖。主城目标奖与日箱均不能当作固定碎片兑换店。

### 8.6 初稿纠错与剩余缺口

- **Mythic误写紫将：已更正为神话通用英雄碎片**；同处“3h General Speedup”更正为3小时通用加速。此前“将领加速”是误译。
- **Wishful Emporium错引：撤销。** 该页是三个槽位的自选礼包，不是Kasia’s Wish House；现用上列WoSTools与Mone许愿店资料。
- **皮肤排名遗漏：已用官号补齐11–200名边界。** 数字12,500、100碎片选择箱内容仍标第三方；不把冲突静默合并。
- **行军皮肤“未提及”撤回：** 官号明确累充有节日行军皮肤；其具体属性、档位、是否今年首次投放未核。
- 官号原文已通过公开镜像取回并存档；官方Wiki已有2026公告配图。未进入游戏、未看2026实录；公开配图不能证明本服库存和界面。
- 未核项：本次新增可养成英雄／专家／宠物是否进万圣奖池、Justus与万圣投放关系、各皮肤属性和今年新增性、官方目标分、2025完整商店与奖励清单、2026本服实价／库存。未核不等于没有。

原文与可信度见同目录 `证据_寒霜启示录万圣节_20261106.html`。原始抓取在 `sources/`，抓取时间写在各JSON；公开镜像传输身份另有标注。本节为现役结论，§0–7保留调研脉络，矛盾处以本节为准。
'''

readme=ROOT/'README.md'
current=readme.read_text(encoding='utf-8')
assert '## 8.' not in current, 'Section 8 exists; reread before updating'
current=current.replace('紫将碎片','神话通用英雄碎片').replace('3h 将领加速','3h 通用加速')
bad='Wish House 通用机制：https://heaven-guardian.com/whiteout-survival-wishful-emporium-guide-tips/ 与搜索摘要（2025 及此前版本，非 2026 实测）。'
assert bad in current
current=current.replace(bad,'【错引撤销，见§8】原Wishful Emporium链接是另一个自选礼包，不能作为Wish House依据。正确商店来源见§8。')
current=current.replace('> 只读调研，全部来自公开攻略站/官方公告转述，**未进游戏、未看到 2026 实录视频**。看不到的写「未核」。','> 只读调研，**未进游戏、未看到2026实录视频**。2026-11-06收口已补官方公告原文与公开配图；现役结论和纠错见§8，前文冲突处以§8为准。')
readme.write_text(current.rstrip()+'\n\n'+section,encoding='utf-8')

rows=[]
def add(conclusion,key,note=''):
    rows.append((conclusion,key,note))
add('万圣新增可养成对象：未核。公告能证主城／名片／行军外显和常规养成投放，尚未证实新英雄、专家或宠物进入万圣奖池。','official_tweet','官方已列内容；新增养成对象未核')
add('永久名片：前25名拿；第26名以后达标也拿。名为Nocturnal Rider，限时版按官号规则升级永久。官号没有积分数字。','official_preview','官方')
add('“今年改了什么”：2026引入永久名片达标路径有开发者反馈转述支持；4000万分是前瞻值，最终游戏数字未核。','vortex_change','第三方转述／最终数字未核')
add('主城：前10名；第11–200名达到要求积分也能拿永久。是否今年首次增加该路径未核。','official_tweet','官方现行规则／年度新增性未核')
add('主城攻略写前10或12,500点，遗漏11–200名边界；不能照该攻略当无排名条件保底。12,500数值官号未写。','mone_skin','冲突：官号优先，数字未核')
add('累充Top-up Benefits给节日行军皮肤。是否为今年第一次新增此路径／具体属性未核，原稿“未提及行军皮肤”撤回。','official_tweet','官方本期投放／是否今年首次未核')
add('Justus是10月26日同期开放的专家；不是已证实的万圣奖励。10月版本另有礼物／Prestige外观等，不能自动归入万圣。','official_october_wiki','官方同期内容／万圣关联未核')
add('Justus产出王朝荣誉宝箱并帮助其他专家成长，第三方称满养每天最多40箱；其材料是否进万圣商店未核。','justus','第三方／万圣投放未核')
add('神话通用英雄碎片至少2024已有。官方Wiki商店攻略标2024-04-10；准确首发日期未核，旧网页可后续编辑。','old_shop_2024','官方Wiki社区攻略／历史存在性')
add('另一2024-04-15联盟总动员奖励表已列神话通用英雄碎片。','old_shard_2024','第三方／历史交叉核验')
add('2024寻宝攻略列10片神话通用英雄碎片奖励，支持它是旧养成道具。','old_treasure_2024','第三方／历史交叉核验')
add('碎片用途是兑换已召唤英雄的碎片，不含Natalia、Jeronimo；原稿写成紫将有误。','shard_item','官方道具说明／纠错')
add('2025已存在南瓜攻击、双付费轨、七阶段榜、宾果、日常产糖、变装、独立许愿店。2025新增Baldur、Fabian不能当2026新内容。','old_bluestacks','第三方2025对照；未证明全部数值相同')
add('Wish House档位：treabar列10/30/70/200/400；工具站再列600/1000，可能只是列表不完整，未证实本年改档。','treabar','第三方列表差异／实机未核')
add('同上档位工具站列表为10/30/70/200/400/600/1000；不是已核2026万圣全服配置。','wostools_wish','第三方通用轮次／本期未核')
for name,qty,price,limit,rate in shop:
    add(f'Kasia每份：{name}；{price} Dream Marks；{limit}；{rate}。比常驻商店：未核。','wostools_wish','第三方通用表／2026万圣本服未核')
for name,price,n,limit in packs:
    add(f'{name}：${price:.2f}／{n}券；{limit}；${price/n:.3f}／券（算术，仅券价，非碎片单价或整体ROI）。','wostools_wish','第三方通用表／本期未核')
for name,cost,limit,key,note in shards:
    add(f'碎片渠道·{name}：{cost}；{limit}。{note}。',key,SOURCES[key]['label'])
add('秘银：Mone的250币换5个＝50币／个，与工具站单位价相同；参考竞技场1万币／个、每赛季3个。异币不能断言节日折扣。','mone_wish','第三方多源单位价一致；本期未核')
add('原稿Wishful Emporium错引撤销：该页讲三个自选奖励槽，不能支持Wish House的机制、日期或商品。','wrong_wishful_link','错引／已更正')

seen=set(); body=[]
for i,(text,key,note) in enumerate(rows,1):
    s=SOURCES[key]; m=s['meta']
    if key not in seen:
        quote=''.join(f'<blockquote lang="en">{E(en)}</blockquote><p class="translation">{E(zh)}</p>' for en,zh in s['quotes'])
        excerpt=f'<div id="q-{key}">{quote}</div><p class="small">摘录只作定位；该行完整数值请点来源查看对应表。</p>'
        seen.add(key)
    else:
        excerpt=f'<a href="#q-{key}">见本页该来源原文摘录 ↑</a><p class="small">原文定位：'+E('Kasia’s Shop / Wishful Packs / Wish Milestones' if key=='wostools_wish' else m['title'])+'</p>'
    body.append(f'<tr><td><span class="num">{i:02}</span>{E(text)}</td><td>{excerpt}</td><td><a target="_blank" rel="noopener noreferrer" href="{E(m["url"],quote=True)}">{E(m["title"])}</a><p class="small">抓取 {E(m["fetched_at"][:19])} UTC</p></td><td>{E(note)}</td></tr>')
css='''body{font:16px/1.75 "Microsoft YaHei","Noto Sans CJK SC",sans-serif;color:#242c32;background:#faf9f5;margin:0;padding:36px}main{max-width:1440px;margin:auto}h1{font-size:30px;line-height:1.4;margin:0 0 14px}p{margin:8px 0 16px}.lead{border-left:5px solid #2a6b66;padding:16px 22px;background:#edf5f2}.table-wrap{overflow:auto}table{width:100%;border-collapse:collapse;table-layout:fixed;background:white}th,td{border:1px solid #d4ddd9;padding:16px;vertical-align:top;overflow-wrap:anywhere}th{background:#233d3d;color:white;text-align:left}th:nth-child(1){width:38%}th:nth-child(2){width:28%}th:nth-child(3){width:20%}th:nth-child(4){width:14%}a{color:#176d70;text-decoration-thickness:1px;text-underline-offset:3px}blockquote{margin:0 0 5px;padding:8px 12px;background:#f1f3f2;border-left:3px solid #a6bdb4;font-size:15px}.translation{font-size:15px;color:#42534f}.small{font-size:14px;color:#64716c}.num{display:block;color:#75857d;font-size:14px;margin-bottom:5px}tr:nth-child(even){background:#fcfdfb}@media(max-width:760px){body{padding:18px}table{min-width:1000px}h1{font-size:25px}}@media print{body{padding:0}thead{display:table-header-group}tr{break-inside:avoid}a{color:inherit}}'''
document='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>寒霜启示录万圣节｜新内容与设计变化证据</title><style>'+css+'</style></head><body><main><h1>寒霜启示录万圣节｜新内容与设计变化证据</h1><p class="small">Whiteout Survival · 2026-11-06 · 仅用已抓资料收口 · 未进游戏</p><p class="lead"><strong>核心结论：</strong>未证实本次万圣新投放可养成英雄、专家或宠物；神话通用碎片至少2024已有。永久名片新增达标路径证据较明确；主城与行军皮肤本期获取规则已核，但其年度新增性未核。Justus为同期新增专家，万圣获取关系未核。</p><p>四列依次为结论、原文定位短摘及中文释义、可点来源、可信度。相同来源只摘一次，后续行可跳回；避免重复长引。表内价格是第三方通用参考，空缺写“未核”；异币种不强行算折扣。官号通过公开镜像读取，原始响应已留本地。</p><div class="table-wrap"><table><thead><tr><th>结论／兑换参考</th><th>原文摘录与中文释义</th><th>来源链接／抓取日期</th><th>可信度与边界</th></tr></thead><tbody>'+''.join(body)+'</tbody></table></div><p class="small">仅在本机生成；无外部字体、脚本或图片依赖。正文对应README第8节。剩余缺口：本服库存与实价、官方目标分、2025完整奖励清单、万圣新养成对象。未核不等于没有。</p></main></body></html>'
OUT.write_text(document,encoding='utf-8')
(ROOT/'_目录说明.md').write_text('''# 本案入口

- **现役结论**：README.md第8节「新内容与设计变化 + 养成线兑换」；按用户最新口径判断活动新增可获取内容，分别标注同期版本新增与节日内投放。
- **可转发证据页**：证据_寒霜启示录万圣节_20261106.html，单文件简单表；公开来源短摘、中文释义、抓取日期及可信度。
- **历史脉络**：README第0–7节；与第8节冲突时以第8节为准，错引与误译已说明。
- **原始资料**：sources/内TXT与JSON；仅公开资料，未上传内部内容。通用工具站表不是2026本服实测配置。
- **复用**：build_closeout.py为本案离线构建脚本；首次运行写入第8节，已存在会拒绝覆盖。collect_sources.py为前轮抓取脚本，本次收口未再联网。
- **待核**：万圣新增可养成对象、Justus万圣投放关系、目标分、外显属性、本服价格库存、旧版完整对照。用户11:45停手后仅按11:46派单完成已抓资料收口。
''',encoding='utf-8')
report={'created_at':datetime.now().isoformat(),'rows':len(rows),'sources':len(seen),'quotes_words_by_source':{k:SOURCES[k]['words'] for k in seen},'html_sha256':hashlib.sha256(OUT.read_bytes()).hexdigest(),'html_bytes':OUT.stat().st_size,'readme_section8':True,'network_requests':0}
(ROOT/'收口_静态验证.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
