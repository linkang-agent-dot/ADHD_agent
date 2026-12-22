"""Generate two pending reward budgets using the existing free-resource basket, without guessing prices."""
from collections import Counter
import json
from pathlib import Path

root = Path(__file__).resolve().parent
case = root / '续册开发_20261120'
source = json.loads((case / 'master首轮全奖励与流通_现查.json').read_text(encoding='utf-8'))
assert not source['unexpanded_one_time_rewards_not_in_budget']
pages = Counter({int(k): v for k, v in source['totals']['pages'].items()})
cards = Counter({int(k): v for k, v in source['totals']['free_cards'].items()})
assert pages.pop(230014) == 4  # Choice-card vouchers affect collection speed, so never scale them with resource rewards.
resource = pages + cards
assert resource == Counter({230018: 32, 230019: 13, 230020: 9, 11004: 2, 7001: 2, 52003: 1})
options = {'A（推荐）': [2, 3], 'B（高奖励）': [3, 5]}
matrix = {}
for name, factors in options.items():
    rounds = []
    for factor in factors:
        page = Counter({key: value * factor for key, value in pages.items()})
        page[230014] = 4
        book = Counter({key: value * factor for key, value in cards.items()})
        total = page + book
        assert total[230014] == 4
        assert all(total[key] == amount * factor for key, amount in resource.items())
        rounds.append({'factor_vs_first_free_resources': factor, 'page_total': dict(page), 'book_total': dict(book), 'total': dict(total)})
    matrix[name] = rounds
json_path = case / '2_3轮资源预算_待定.json'
json_path.write_text(json.dumps({'master_sha': source['master_sha'], 'status': '待用户定，未写入正式数值配置',
    'resource_baseline': dict(resource), 'fixed_choice_vouchers_per_round': 4, 'options': matrix}, ensure_ascii=False, indent=2), encoding='utf-8')
names = {230018: '蓝色藏品礼盒', 230019: '紫色藏品礼盒', 230020: '橙色藏品礼盒', 11004: '1小时通用加速', 7001: '英雄美酒', 52003: '万能传奇信物'}
lines = [
'# 黑五续册第 2 / 3 轮数值建议（待用户定）',
'',
'**推荐 A：普通养成资源按首轮免费资源基线 R 的 2 倍 / 3 倍；备选 B：3 倍 / 5 倍。倍率都相对同一首轮，不连乘。自选卡券每轮固定 4 张，不随倍率增加。**',
'',
'**现首轮整本奖只有铭牌 82050 + 家具 151110，无可核的统一价格，也不应重复发外显。本稿建议续轮册奖改为同款原免费单卡资源的汇总奖；这是待拍内容，不冒称“含外显总价值翻倍”。**',
'',
'用户已定：共 3 轮，首发黑五 1081002 / 入口 AO 106113。代码上限已设 3，开关仍 0；本稿未往正式 Reward 表写任何数值。',
'',
'## 现役基线与边界',
'',
f'来源：11-20 新鲜拉取 master `{source["master_sha"]}`，54 张卡。见 [首轮全奖励与引用链](续册开发_20261120/master首轮全奖励与流通_现查.json)。',
'',
'- 首轮免费单卡：蓝盒×32、紫盒×13、橙盒×9、1小时加速×2；六页合计另有英雄美酒×2、万能传奇信物×1、自选卡券×4。',
'- **R 只含上述养成资源，不含自选卡券、两件首轮外显、付费 BP。** 礼盒按原 ID / 原内容 / 原开奖权重保留；用同款数量守相对预算，不猜美元价。`ItemType=3` 子奖励组已递归展开，按每张卡引用次数累加，没有按唯一 GID 去重少算。',
'- 230014 → `CustomCard 2330002` → 卡册 1081002，是补缺自选卡券。它的节奏价值依缺卡情况而变；每轮仍 4 张，三轮最多新领 12 张，加上原库存另计。未开包/已有券是否保留仍按当前实现与用户待拍口径处理。',
'',
'## 两档可直接落表的数量',
'',
'|道具（ID）|首轮基线 R|A 第2轮总量|A 第3轮总量|B 第2轮总量|B 第3轮总量|',
'|---|---:|---:|---:|---:|---:|',
]
for item, amount in resource.items():
    lines.append(f'|{names[item]}（{item}）|{amount}|{amount*2}|{amount*3}|{amount*3}|{amount*5}|')
lines.extend([
'|自选卡券（230014，不计入 R）|4|4|4|4|4|',
'',
'**分到哪：** 原有每页奖里，自选卡券条目仍是 1 张；英雄美酒/万能传奇信物按当轮倍率乘。新增续轮整本奖发“原免费单卡资源×当轮倍率”：A 第2轮=蓝64/紫26/橙18/加速4小时；第3轮=蓝96/紫39/橙27/加速6小时。B 对应蓝96/紫39/橙27/6小时、蓝160/紫65/橙45/10小时。',
'',
'纯自选券页不增券；它们第2/3轮内容可相同，其他资源页与整本资源奖递增。第2轮填 `RewardsFollow`，第3轮填 `RewardsFollowExtra[0]`；册奖填 `PrestigeBookRewards[0/1]`。建议另建 12 个页奖 GID + 2 个册奖 GID，隔离首轮，实际 ID 留待拍板后分配。',
'',
'## 上限、付费与推荐理由',
'',
'- 最坏每人三轮全毕业：A 共 **6R + 12张自选券 + 两件外显各1**；B 共 **9R + 12张自选券 + 两件外显各1**，均另加原付费 BP 一次。A 比 B 的新增资源少 37.5%（5R 对 8R），建议黑五剩余时间先选 A。',
'- 单卡首得和 BP 领奖集合不重置，避免同一权益无限复领；续轮同款免费资源转到整本奖集中发，不能把付费 BP 专属内容普发。BP 首轮另有紫盒32、橙盒31、酒3、红卡包1、信物1、加速2小时，后续不自动重复。**所以不承诺已购 BP 玩家第2轮总价值一定大于含 BP 的首轮；若用户要求付费档也逐轮抬高，需要另定续轮 BP 补偿。**',
'- R2/R3 沿用同星独立抽；自选券保持原量，避免资源倍率顺带加速补缺。旧库存足够的玩家仍可能很快完成续轮，需在开关开启前核库存与毕业人数。',
'- 不把奖励倍数说成 ROI：卡包新增实付、库存抵扣和真实毕业人数未查，不能算整活动收益率或承诺“不会投爆”。本稿以相同原道具数量倍数保证养成资源期望预算可算，默认关闭等待用户拍。',
'',
'## 流通度快速核对',
'',
'养成资源沿用现役物品与图标，不新增或替换品类。以下是 master Reward 的配置奖励组数，非玩家实发量；蓝/紫/橙礼盒是本案新道具，已有 Item→Reward 出口，需按本案剩余量控制。',
'',
'|道具ID|引用奖励组数|功能 / 来源|',
'|---|---:|---|',
])
for item in resource:
    entry = source['audit'][str(item)]
    item_cfg = source['items'][str(item)]
    desc = ('原礼盒奖池 ' + item_cfg['UseParameter']) if item_cfg['UseEffect'] == '2' else ('Type=' + item_cfg['Type'] + '；UseEffect=' + (item_cfg['UseEffect'] or '空'))
    lines.append(f'|{item}|{entry["reward_group_count"]}|{desc}|')
lines.extend(['',
'待拍：选 A / B 或调整倍率、同意续轮整本奖用资源替代首轮外显、长期是否只开节日册、多余卡清空/保留策略。若选定后要承诺付费玩家“全回报每轮都更高”，需同时拍续轮 BP 补偿。',
'',
'机器明细与代数核对：[2_3轮资源预算_待定.json](续册开发_20261120/2_3轮资源预算_待定.json)。方法依据：`x3-numerical-design/references/foundation.md` 的同款数量相对守恒法。',
])
target = root / '黑五续册2_3轮数值建议_20261120.md'
target.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print(target)
