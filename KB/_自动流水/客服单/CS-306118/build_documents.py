from pathlib import Path
import json, csv, datetime, html, markdown, hashlib

P = Path(__file__).resolve().parent
data = json.loads((P/'evidence/shop_official.json').read_text(encoding='utf-8'))
shop = sorted(data['shop'], key=lambda r:(r['ShopType'], -int(r['Sort'])))
texts = data['texts']
history = json.loads((P/'evidence/currency_history.json').read_text(encoding='utf-8'))
used = {}
for row in history:
    if row['reason_id'] == 'shopitem_buy_item':
        key = row['reason_sub_id'].split('_')[-1]
        cfg = next((r for r in shop if r['ID'] == key), None)
        if cfg:
            n, remainder = divmod(row['change_count'], int(cfg['Price']))
            assert remainder == 0
            used[key] = used.get(key, 0)+n

def name(id, lang):
    value = texts[str(id)][lang]
    assert value, (id,lang)
    return value

def table(lang, tab):
    en = lang == 'en'
    lines = ['| Item | Quantity per exchange | Cost | Event limit | Left before closure |' if en else '| 道具 | 每次获得 | 单次价格 | 活动限购 | 结束前剩余次数 |',
             '|---|---:|---:|---:|---:|']
    for r in shop:
        if r['ShopType'] != tab: continue
        lim = int(r['Limit']) if r['Limit'] else None
        remain = lim-used.get(r['ID'],0) if lim is not None else None
        label = name(r['ItemID'],lang)
        if r['ID'] == '1721002': label += ' (50% off)' if en else '（五折档）'
        unit = ('vouchers' if tab == '1722' else 'coins') if en else ('张高级兑换券' if tab == '1722' else '枚弹珠币')
        lines.append(f"| {label} | {int(r['BuyNum']):,} | {int(r['Price']):,} {unit} | {format(lim,',') if lim is not None else ('Unlimited' if en else '不限')} | {format(remain,',') if remain is not None else ('Unlimited' if en else '不限')} |")
    return '\n'.join(lines)

def max_table(lang):
    en=lang=='en'
    lines=['| Item / option | Maximum using 1,682 vouchers alone |' if en else '| 道具／选择 | 仅用1682张券单项最多可换 |','|---|---:|']
    for r in shop:
        if r['ShopType']!='1722': continue
        limit = int(r['Limit']) if r['Limit'] else 999999
        n=min(1682//int(r['Price']),limit-used.get(r['ID'],0))
        quantity=n*int(r['BuyNum'])
        value=f'{quantity:,}'
        if r['ItemID']=='1215': value += f" ({n} exchanges)" if en else f'（{n}次兑换）'
        lines.append(f"| {name(r['ItemID'],lang)} | {value} |")
    return '\n'.join(lines)

combos = [
    [('81111',1),('55014',14),('1215',1)],
    [('81111',1),('1222',1),('55014',6)],
    [('81111',1),('1215',43)],
    [('1230',1),('5302212',1),('55014',6)],
    [('55014',50),('55015',6)],
]
premium = {r['ItemID']:r for r in shop if r['ShopType']=='1722'}
def combos_table(lang):
    en=lang=='en'
    lines=['| Example selection | Vouchers spent | Vouchers left |' if en else '| 参考组合 | 消耗高级兑换券 | 剩余高级兑换券 |','|---|---:|---:|']
    for combo in combos:
        cost=sum(int(premium[id]['Price'])*n for id,n in combo)
        assert cost<=1682 and all(n<=int(premium[id]['Limit']) for id,n in combo)
        label=' + '.join(f"{name(id,lang)} ×{int(premium[id]['BuyNum'])*n:,}" for id,n in combo)
        lines.append(f'| {label} | {cost:,} | {1682-cost:,} |')
    return '\n'.join(lines)

en = f'''# Your Halloween Pinball exchange reference

Dear ShipsAhoy,

Thank you for your patience. We have checked your Halloween Adina Pinball records and your request for **{name('81111','en')}**.

## Your unused event currency

At the end of the event on **November 6, 2026, at 23:59:59 UTC**, you had **1,682 {name('1218','en')}s** and **120 {name('1215','en')}s** left.

These unused items were reclaimed when the event ended. You collected **34,240 {name('1008','en')}** at **00:01:14 UTC on November 7**:

- 1,682 vouchers × 20 Adventure XP = 33,640 Adventure XP.
- 120 coins × 5 Adventure XP = 600 Adventure XP.

The latest account snapshot available for our check, updated at **02:21 UTC on November 20**, shows **0 Premium Exchange Vouchers and 0 Marble Coins**. The 1,682-voucher amount below is your balance before reclamation, rather than currency currently available to spend.

## Your requested island appearance

**Anniversary Celebration (Permanent)** cost **1,250 Premium Exchange Vouchers**, with an event limit of **1**. Your unused 1,682 vouchers would have covered one, leaving **432 vouchers**.

The previous event shop is closed. The lists and combinations below are a reference for reviewing your request; they do not confirm an exchange, item delivery, or compensation. Any special handling remains subject to the support team's review, including eligibility for permanent appearances you may already own.

## Previous Premium Exchange Voucher shop

Each price is the cost of one exchange for the quantity shown. Limits apply to the whole event. No purchases from this premium tab were found in your event currency records.

{table('en','1722')}

## What 1,682 vouchers could cover

These are **separate examples**, not a combined entitlement. The first three include your requested island appearance.

{combos_table('en')}

In the third example, 43 exchanges provide 2,150 Marble Coins. Together with your unused 120 coins, that would give **2,270 coins** for the normal shop. In the first example, the 50 Marble Coins would bring that total to **170 coins**.

All premium-tab prices are multiples of 10, so the most vouchers that could be spent from 1,682 is **1,680**, leaving **2**. The three 30-voucher shard listings can be mixed; at most **56 shards in total** could be obtained, with no more than 50 of any one listing. The island appearance and Universal Bond Token could not both fit within this budget.

For any other selection, add its listed prices and keep the total at or below 1,682, respecting each event limit. The following individual maxima are alternatives, not amounts that can all be claimed together:

{max_table('en')}

## Previous Marble Coin shop

Marble Coins and Premium Exchange Vouchers are separate currencies. This tab used Marble Coins. During this event, you had already exchanged the five discounted Universal Token - Legendary offers, all ten Cursed Dragonbones, and 26 regular-price Universal Token - Legendary offers. The last column accounts for those purchases.

{table('en','1721')}

Your unused **120 coins alone** could have covered one Premium Plank for 100 coins, or up to **two exchanges** of the 50-coin resource listings: 2,000 Hardwood Boards, 2,000 Adventure XP, or 1,000 of each, leaving 20 coins. Vouchers could have been exchanged for coins at **10 vouchers → 50 coins**, as shown in the premium shop.

Thank you for your understanding. We have prepared this reference so your request can be reviewed with the correct remaining amounts and event prices.
'''

cn = f'''# CS-306118｜玩家文档中文对照

ShipsAhoy 您好：

感谢您的耐心等待。我们已核对万圣阿迪娜弹弹乐记录，以及您希望兑换 **{name('81111','cn')}** 的请求。

## 活动结束前余额与当前余额

活动于 **2026年11月6日23:59:59 UTC（北京时间11月7日07:59:59）** 结束。结束前，您剩余 **1682张高级兑换券、120枚弹珠币**。

未使用道具已在活动结束时回收。您在 **11月7日00:01:14 UTC（北京时间08:01:14）** 领取了 **34240冒险阅历**：

- 高级兑换券：1682×20＝33640冒险阅历。
- 弹珠币：120×5＝600冒险阅历。

本次查询可获得的最新账号快照更新于 **11月20日02:21 UTC（北京时间10:21）**，两种代币余额均为 **0**。下文1682张是回收前余额，不代表现在可直接消费的余额。

## 您希望兑换的岛屿外观

**周年庆典（永久）** 的价格为 **1250张高级兑换券**，活动限购 **1次**。按结束前1682张计算，可覆盖1件，余 **432张**。

上期商店已关闭。以下货架与组合仅供客服复核请求，不代表已批准兑换、发放或补偿；特殊处理仍需客服审核，并核对永久外观已拥有等购买资格。

## 上期高级兑换券货架

价格均指兑换一次、获得表内数量。限购为整期活动限购。该玩家本期代币流水未发现高级页签购买记录。

{table('cn','1722')}

## 按1682张高级兑换券计算的组合

下表每行是**相互独立的参考选择，不能累加领取**。前三项包含您提出的岛屿外观。

{combos_table('cn')}

第三项43次换币共得2150枚弹珠币，加原有120枚，普通商店预算为 **2270枚弹珠币**。第一项换出的50枚弹珠币加原120枚后，为 **170枚**。

高级页签所有价格都是10的整数倍，因此1682张最多消费 **1680张**，最少余 **2张**。三种单价30张的碎片可以混选，合计最多 **56片**，单种不超过50片；岛屿1250张与万能互动信物1000张无法同时纳入1682张预算。

其他组合可按货架逐项相加，总价不得超过1682张，且不得超过各档限购。以下是每档单项上限，各行不能相加：

{max_table('cn')}

## 上期弹珠币货架

本页使用弹珠币，不能直接把高级兑换券当成弹珠币使用。本期玩家已购买五折万能传奇信物5次、诅咒的龙骸10次、原价万能传奇信物26次；末列已扣除这些历史购买次数。

{table('cn','1721')}

原剩余 **120枚弹珠币** 单独使用，可换高级木板1件（100枚），或50枚档资源共2次：硬木板2000、冒险阅历2000，或二者各1000，余20枚。高级页签的换币档为 **10张高级兑换券 → 50枚弹珠币**。

感谢您的理解。以上资料用于按准确余额与活动价格复核您的请求。
'''

reference_en, reference_cn = en, cn
eligible = [r for r in shop if r['ShopType']=='1722' and int(r['Price'])<=1682]
eligible.sort(key=lambda r:(r['ItemID']!='81111',-int(r['Sort'])))
normal = [r for r in shop if r['ShopType']=='1721' and (not r['Limit'] or int(r['Limit'])>used.get(r['ID'],0))]
codes={r['ItemID']:chr(65+i) for i,r in enumerate(eligible)}
assert len(eligible)==12 and len(normal)==9
def selection(lang):
    english=lang=='en'
    a=['| Code | Item / quantity per exchange | Price in vouchers | Maximum if chosen alone | Your quantity |' if english else '| 编号 | 道具／每次获得 | 单价（高级兑换券） | 单独选择时最多可换次数 | 您选的次数 |','|---|---|---:|---:|---|']
    for i,r in enumerate(eligible):
        maxn=min(1682//int(r['Price']),int(r['Limit']))
        item=name(r['ItemID'],lang)+f" ×{r['BuyNum']}"
        if r['ItemID']=='81111': item='**'+item+'**'
        a.append(f"| {chr(65+i)} | {item} | {int(r['Price']):,} | {maxn} | ______ |")
    b=['| Code | Item / quantity per exchange | Price in coins | Event exchanges left | Your quantity |' if english else '| 编号 | 道具／每次获得 | 单价（弹珠币） | 本期剩余可换次数 | 您选的次数 |','|---|---|---:|---:|---|']
    for i,r in enumerate(normal):
        left=int(r['Limit'])-used.get(r['ID'],0) if r['Limit'] else ('Unlimited' if english else '不限')
        b.append(f"| {chr(65+len(eligible)+i)} | {name(r['ItemID'],lang)} ×{int(r['BuyNum']):,} | {int(r['Price']):,} | {left} | ______ |")
    c=['| Item | Voucher price | Event limit |' if english else '| 道具 | 高级兑换券价格 | 活动限购 |','|---|---:|---:|']
    for r in shop:
        if r['ShopType']=='1722' and int(r['Price'])>1682:
            c.append(f"| {name(r['ItemID'],lang)} ×{r['BuyNum']} | {int(r['Price']):,} | {r['Limit']} |")
    return '\n'.join(a),'\n'.join(b),'\n'.join(c)
ae,be,ce=selection('en');ac,bc,cc=selection('cn')
en=f'''# Please choose your exchange items

Dear ShipsAhoy,

Please choose the items and quantities you would like our support team to review. Your balance before the Halloween Adina Pinball event ended was **1,682 Premium Exchange Vouchers and 120 Marble Coins**.

**Your requested island is option A: Anniversary Celebration (Permanent), 1,250 vouchers.** Choosing one would leave **432 vouchers** for other items below. You may choose A alone if you do not want anything else.

## 1. Choose items using vouchers

Write the number of exchanges you want in the last column, or reply with the item codes and quantities. **The total voucher cost must not exceed 1,682.** The maximum column applies to each item on its own; those maxima cannot all be combined.

{ae}

For option L, quantity means **exchanges**: L ×1 costs 10 vouchers and provides 50 Marble Coins.

**Reply examples — choose one, or make your own selection:**

- **A ×1** — the permanent island only; costs 1,250 vouchers, leaving 432.
- **A ×1 + {codes['1222']} ×1 + {codes['55014']} ×6** — the island, Traffic Cone marble skin and 6 Rally Horn Shards; costs 1,680 vouchers, leaving 2.
- **A ×1 + L ×43** — the island and 2,150 Marble Coins; costs 1,680 vouchers, leaving 2. Together with your original 120 coins, you could select normal-shop items worth up to 2,270 coins below.

## 2. Optional: choose items using coins

Your original coin budget was **120**. If you select L above, add **50 coins for each L exchange**. Keep the combined cost of your selections below within that coin budget. The event limits below already account for your previous purchases.

{be}

With the original 120 coins alone, you could choose **R ×1**, **T ×2**, **U ×2**, or **T ×1 + U ×1** (each example costs 100 coins and leaves 20). More expensive choices require exchanging vouchers for coins through L first.

## Other previous shop listings

These items cost more than your 1,682-voucher balance, so they are listed for reference and are **not selectable within that budget**:

{ce}

The normal shop's discounted Universal Token - Legendary offer (850 coins, limit 5) and Cursed Dragonbone (8,500 coins, limit 10) had already reached your event purchase limits and are not available in this selection.

## Account status

The event ended on **November 6, 2026, at 23:59:59 UTC**. The unused 1,682 vouchers and 120 coins were reclaimed and converted into **34,240 Adventure XP** (1,682 ×20 +120 ×5), which you collected on November 7. The latest available account snapshot, updated November 20 at 02:21 UTC, shows both event-currency balances at **0**.

This selection form uses your **pre-expiry balance** for review. Please reply with your preferred codes and quantities. Your selection does not confirm an exchange, compensation, or item delivery; support will review the request and permanent-item ownership eligibility before any special handling.
'''
cn=f'''# 请您选择希望兑换的道具｜中文对照

ShipsAhoy 您好：

请从下表选择希望客服审核兑换的道具与数量。万圣阿迪娜弹弹乐结束前，您剩余 **1682张高级兑换券、120枚弹珠币**。

**您提出的岛屿是A项：周年庆典（永久），1250张高级兑换券。** 选择1件后，还剩 **432张券**，可继续搭配下表道具。如不需要其他道具，也可以只选择A。

## 1．请选择高级兑换券道具

请在末栏填写兑换次数，或直接回复“编号×次数”。**所选道具的高级兑换券总价不得超过1682张。** “最多可换”指该项单独选择时的上限，各项上限不能相加。

{ac}

L项填写的是**兑换次数**：L×1消耗10张券、获得50枚弹珠币。

**回复示例——任选一项，或自行搭配：**

- **A×1**：只选永久岛屿，消耗1250张，余432张。
- **A×1＋{codes['1222']}×1＋{codes['55014']}×6**：永久岛屿＋路障锥弹珠造型＋6片集结号碎片，共1680张，余2张。
- **A×1＋L×43**：永久岛屿＋2150枚弹珠币，共1680张，余2张；加原有120枚后，可在下表选择总价不超过2270枚弹珠币的道具。

## 2．如需使用弹珠币，请在下表选择

原弹珠币预算为 **120枚**。上表每选L×1，可再增加 **50枚弹珠币**。下表所选总价不得超过“120＋50×L项次数”；本期剩余次数已扣除历史购买。

{bc}

只用原120枚，可选 **R×1、T×2、U×2，或T×1＋U×1** 中的一种（示例均消费100枚、余20枚）。更高价的道具，需要先通过L项用券换币。

## 上期商店其他商品

以下道具价格超过1682张，保留供了解完整货架，**不在本次余额可选范围内**：

{cc}

普通商店五折万能传奇信物（850枚、限5次）和诅咒的龙骸（8500枚、限10次）本期均已买满，不列入可选表。

## 账号状态说明

活动结束于 **2026年11月6日23:59:59 UTC（北京时间11月7日07:59:59）**。1682张券与120枚币已回收，共折成 **34240冒险阅历**（1682×20＋120×5），玩家已在11月7日领取。最新可查快照为11月20日02:21 UTC（北京时间10:21），两种代币余额均为 **0**。

选择表按**活动结束前余额**供客服审核。请回复希望兑换的编号与次数；填写选择不代表已经批准兑换、补偿或发放，客服会先复核申请及永久外观已拥有等资格，再决定特殊处理。
'''

style='''body{margin:0;background:#f2f4f7;color:#202b3b;font:17px/1.65 "Segoe UI","Microsoft YaHei",sans-serif}main{max-width:1050px;margin:32px auto;padding:34px 42px;background:white;border-radius:12px}h1{font-size:31px;line-height:1.25;color:#153859}h2{font-size:23px;margin-top:34px;color:#153859;border-bottom:2px solid #d8e5ee;padding-bottom:8px}table{width:100%;border-collapse:collapse;margin:18px 0;font-size:16px}th,td{border:1px solid #d8dfe8;padding:10px 12px;text-align:left;vertical-align:top}th{background:#e8f0f7}tr:nth-child(even){background:#f7f9fb}strong{color:#173f67}li{margin:6px 0}footer{margin-top:32px;border-top:1px solid #ccd5de;padding-top:12px;color:#526170;font-size:14px}@media(max-width:700px){main{margin:0;padding:22px 16px;border-radius:0}table{font-size:16px}th,td{padding:8px}h1{font-size:27px}}@media print{body{background:white}main{margin:0;padding:0;max-width:none}tr{break-inside:avoid}h2{break-after:avoid}}'''
for stem,lang,content in [('CS-306118_English','en',en),('CS-306118_中文对照','zh-CN',cn),('CS-306118_Reference_English','en',reference_en),('CS-306118_Reference_中文','zh-CN',reference_cn)]:
    (P/(stem+'.md')).write_text(content,encoding='utf-8')
    title=content.splitlines()[0].removeprefix('# ')
    body=markdown.markdown(content,extensions=['tables'])
    page=f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><style>{style}</style></head><body><main>{body}</main></body></html>'
    (P/(stem+'.html')).write_text(page,encoding='utf-8')

checks = {
    'audience_need':'玩家与客服需要知道回收前余额、当前可用余额、原店价格与可负担选择；不把参考计算当补偿批准。',
    'premium_rows':sum(r['ShopType']=='1722' for r in shop),
    'normal_rows':sum(r['ShopType']=='1721' for r in shop),
    'selectable_premium_rows':len(eligible),
    'selectable_normal_rows':len(normal),
    'primary_document_purpose':'Let the player select item codes and exchange quantities; island first; budget and currency conversion explicit.',
    'recycle_math':1682*20+120*5,
    'all_official_item_names_present':all(texts[r['ItemID']]['en'] and texts[r['ItemID']]['cn'] for r in shop),
    'normal_prior_purchases':used,
    'historical_master_shop_match':data['manifest']['shop_matches_historical_master'],
    'files':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in P.glob('CS-306118_*') if f.suffix in ['.md','.html']},
    'scope':'Read-only Jira/iGame/Datain/config; no award, player mutation, Jira write, or external send.'
}
assert checks['premium_rows']==16 and checks['normal_rows']==11 and checks['recycle_math']==34240
assert used=={'1721006':26,'1721004':10,'1721002':5}
(P/'evidence/document_validation.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(checks,ensure_ascii=False,indent=2))
