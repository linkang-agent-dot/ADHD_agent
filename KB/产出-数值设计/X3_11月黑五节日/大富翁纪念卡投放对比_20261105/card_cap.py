# -*- coding: utf-8 -*-
"""大富翁纪念卡「真实可获得上限」核算（按列识别引用，不靠全仓 grep 行数）。
python card_cap.py <ref> <card...>  → 打印明细 + 写 card_cap_<ref短>.json
途径：
  集市      ActvExchange.ChangeItem=卡道具 → Limit×数量
  阶段奖励  ActvVoyageOtherReward.RewardID=含卡 Reward 组 → 每个节点 1 次
  成就礼包  Pack.Content=含卡组 且 IsOn=1 → BuyCount 次
  拼图终奖  ActvPuzzleReward 第 5 列(RewardID)=含卡组 → 1 次
  其他      含卡 Reward 组被其他表引用的，列出待人工判断（不计入）
"""
import csv, io, json, subprocess, sys, collections, os
sys.stdout.reconfigure(encoding='utf-8'); csv.field_size_limit(10 ** 8)
REPO = r'C:\x3-project'
ref, cards = sys.argv[1], sys.argv[2:]


def tsv(t):
    raw = subprocess.run(['git', '-C', REPO, 'show', f'{ref}:gdconfig/tsv/{t}.tsv'], capture_output=True, check=True).stdout.decode('utf-8')
    return list(csv.reader(io.StringIO(raw), delimiter='\t'))


mc = {r[0]: r for r in tsv('MemorialCard__MemorialCard')[6:] if r}
lv = collections.defaultdict(int)
for r in tsv('MemorialCard__MemorialCardLevel')[6:]:
    if len(r) > 4 and r[2] and r[4].isdigit():
        lv[r[2]] += int(r[4])
rw = tsv('Reward__Reward'); ex = tsv('ActvExchange__ActvExchange'); pk = tsv('Pack__Pack')
orw = tsv('ActvVoyage__ActvVoyageOtherReward'); pz = tsv('ActvPuzzle__ActvPuzzleReward')
ph = pk[5]; P = {k: ph.index(k) for k in ('Content', 'IsOn', 'BuyCount', 'ContentID')}
out = {}
for c in cards:
    item = str(180000 + int(c)); need = lv[mc[c][9]]
    groups = collections.Counter()
    for r in rw:
        if len(r) > 5 and r[3] == item:
            groups[r[1]] += int(r[5])
    ch = []
    for r in ex:
        if len(r) > 8 and r[3] == item:
            ch.append(('集市', f'ActvExchange {r[0]}（{r[6]}×{r[7]}）', int(r[5]), int(r[8] or 0)))
    for g, q in groups.items():
        for r in orw:
            if len(r) > 4 and r[3] == g:
                ch.append(('阶段奖励', f'OtherReward {r[0]} 节点{r[4]} → {g}', q, 1))
        for r in pk:
            if len(r) > P['Content'] and r[P['Content']] == g and r[0].isdigit():
                on = r[P['IsOn']] == '1'
                ch.append(('成就礼包' if on else '成就礼包(关闭)', f'Pack {r[0]} {r[2][:24]} → {g}', q, int(r[P['BuyCount']] or 1) if on else 0))
        for r in pz:
            if len(r) > 4 and r[4] == g:
                ch.append(('拼图终奖', f'PuzzleReward {r[0]} → {g}', q, 1))
    used = {x[1].split('→ ')[-1] for x in ch if '→' in x[1]}
    orphan = [g for g in groups if g not in used]
    tot = sum(q * n for _, _, q, n in ch)
    by = collections.Counter()
    for k, _, q, n in ch:
        by[k] += q * n
    out[c] = dict(name=mc[c][2], item=item, need=need, total=tot, by=dict(by), channels=ch, unreferenced_groups=orphan)
    print(f'### {c} {mc[c][2]} need={need} total={tot} {dict(by)} 未被引用的组={orphan}')
    for k, d, q, n in ch:
        print(f'   {k:8} {d}  每次{q}×{n}次 = {q * n}')
os.makedirs('out', exist_ok=True)
json.dump(out, open(f'out/card_cap_{ref.replace("/", "_")[:20]}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
