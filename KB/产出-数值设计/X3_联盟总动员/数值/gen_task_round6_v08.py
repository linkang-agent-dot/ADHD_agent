# -*- coding: utf-8 -*-
"""公会远航赛 任务池第六轮（2026-10-20）= 第五轮（完成率定数量/积分）+ 行为倍率（BUFF/DEBUFF）+ 三档数量递增修正。自包含，取代 v07。
用法：python gen_task_round6_v08.py <x3仓 gdconfig/tsv 目录>   （写绝对值，幂等；基于 7c2489f7b72 或已跑过 v07 的表都行）

规则：
1) 数量：有数仓完成率的行（task_completion_20261020.json）= 建议数量（8h≈25~30% / 24h≈15% / 48h≈10%）；没数据的行数量不动
2) 基础积分：有数据 = 90 + 207 × (ln0.275 − ln 完成率)，取整 10、夹 [40,450]；「不可达」（参与率封顶，数量=1 也到不了目标）按时限标准完成率给；
   没数据 = 时限标准分 8h 90 / 24h 210 / 48h 300；付费 901 = 原价位分（$4.99 池 150/200/250，$9.99 池 200/250/300）
3) 倍率（用户 10-20 定的四档思路）：白嫖·点一点 ×0.6 / 白嫖·要花时间 ×0.8 / 普通消耗 ×1.0 / 值钱消耗 ×1.2 / 约会抽卡·招募英雄 ×1.4 / 重要付费物品消耗 + 付费 ×1.5
4) 品质跟积分档：<150 稀有 / 150~249 史诗 / ≥250 传说（用户确认品质跟着倍率变）
5) 8h 档完成率 <10% 的删掉（船装 18 级、藏品赠送、驯养经验 10 万、神秘金属 8 个），史诗/传说池同步删
6) 史诗/传说池（9313/9314）：有数据的行数量 = 对应 9311/9312 行 ×1.3；积分同青铜~黄金池
7) 同任务三档数量必须递增：短档 ≥ 长档（或短档没数据、长档有数据且短档超过长档一半）时，短档 = 长档 ÷3（取整）；同任务积分递增
   捐献银币（联盟池）单独定：8h 数据只要 25（大部分人只捐少量钻石），24h/48h 原 20000/30000 无数据、8h 1 万只 8.9% ⇒ 改 5000/10000（估）
"""
import io
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DROP_MIN_8H = 0.10
TARGET_CR = {480: 0.275, 1440: 0.15, 2880: 0.10}
STD = {480: 90, 1440: 210, 2880: 300}
PACK_BASE = {'9311': {1: 150, 2: 200, 3: 250}, '9312': {1: 150, 2: 200, 3: 250},
             '9313': {1: 200, 2: 250, 3: 300}, '9314': {1: 200, 2: 250, 3: 300}}
TIERS = {
    0.6: ('白嫖·点一点就完成', ['210', '220', '230', '331', '469', '143', '290', '311']),
    0.8: ('白嫖·要花时间玩', ['410', '451', '450', '4003', '710', '730', '1100', '1102', '620', '621', '332']),
    1.0: ('普通消耗', ['420', '432', '270', '275', '292', '262', '440:1008', '440:4800001', '440:7001', '440:7002', '440:1142', '466', '646', '670']),
    1.2: ('值钱消耗', ['441', '442', '443', '445', '440:1002', '440:19003', '440:1022']),
    1.4: ('重要消耗（约会抽卡 / 招募英雄 / 同游票）', ['800', '271', '440:140033']),
    1.5: ('重要付费物品消耗 / 付费', ['444', '440:55100', '440:55101', '901']),
}
MULT = {k: m for m, (_, ks) in TIERS.items() for k in ks}
COUNT_FIX = {'9312040': 5000, '9312041': 10000,  # 捐银币（10-20 审查：8h 数据 25 个=大部分人只捐几钻，25 银币拿 90 分太松）
             '9311089': 1700000,  # 售卖金币 8h：旧值 20 万无数据，24h 数据 500 万 ⇒ 取 1/3
             # 海妖集结（10-20 用户：门槛太低）：全服参与率封顶 19%（只有有海妖的人做），按「有海妖的人里约 1/4 能完成」定：
             # 8h 7 次=全服 5.3%÷19% ≈ 28%；24h 15 / 48h 30 同比例
             '9311096': 7, '9311097': 15, '9311098': 30, '9312032': 7, '9312033': 15, '9312034': 30,
             # 采集（用户 10-20：100 小时太变态）：按「一支队伍不停采」定 500/1500/3000 分钟（多队伍会叠加，原 6000 分钟≈4~5 队×20 多小时）
             '9311126': 5, '9311127': 10, '9311128': 20,  # 传奇英雄信物
             '9311063': 3,  # 拜访点赞只留 8h：原靠 24h 档 ÷3 得 3，24h 删后要写死
             '9311054': 500, '9311055': 1500, '9311056': 3000, '9312019': 500, '9312020': 1500, '9312021': 3000}
NO_DATA = {'9312040'}  # 这些行不吃完成率曲线，按时限标准分
DROP_TYPES = {'710', '1100', '1102', '730', '450', '210', '220', '230', '290', '271', '620', '270'}
# 270 升级英雄：消耗的就是冒险阅历，和「使用冒险阅历」重复计分；按价值要几十级做不到（用户 10-20：直接干掉）
# 620 黑市售卖：每单要先鉴定≥5次，数量提不上去（24h 3 单完成率 15%），积分压到 40 回报率仍 570%；和鉴定重复 ⇒ 删（用户 10-20：黑市 ROI 不正常）
# 271 招募英雄：容易超上限（用户 10-20：可以干掉）
# 210/220/230/290 女仆涨价/闲聊/打折/制作商品：商店玩法只留一条「通过售卖赚取金币」（用户 10-20：shop 内容保留一个，卖货或制作商品）
# 1100/1102 珍宝舰队护送/劫掠：运输船活动只跟 KVK 赛季开（ActvOnline 103201 只被 ActvKvkSeason 引用，12 级起），非赛季抽到做不了（用户 10-20：KVK 的都删）
# 730 开拓航道：爬塔只算首通新层，卡关推不动，每座塔每周开 2 天（用户 10-20：可能不开的不放进来）
# 450 集结击败 N 级海兽：「及以上」在 CommonTaskType.Ex.cs:58 被注释，实际只算恰好 N 级，玩家多打 6 级；451 击败海兽（全部集结击杀）可替代
# 海妖类（4003 海妖集结 / 1142 驯养经验 / 4800001 低温蜡烛）虽要 14 级+开服天数，用户 10-20 定保留  # 竞技场胜利：24h 赢 4 次 41%→9 次 4%，断崖=每天 5 次免费上限，要 6/12 次=逼买次数（同上午删 700 的理由）
# 囤货道具（10-20 用户：「按价值来做，可以去掉低档」）：参与率封顶，按完成率定数量 = 有囤货白拿高分
# ⇒ 三档都留（10-20 用户先说去低档，随后改口「80分档还是可以保留」）；积分按时限标准分 × 倍率，数量按直购价反推，让 ROI 落在同品质目标（稀有 90% / 史诗 68% / 传说 60%）
HOARD_UNIT = {'800:': 472,  # 约会抽卡：每抽 1 朵永生玫瑰（UNIT 472）；10-20 审查：按完成率定量时一抽 67 分、ROI 715% 全表最高，和同游票（一张 9 分）差 8 倍 ⇒ 同按囤货规则
              '444:3': 1000,  # 史诗英雄信物：成交价 $2/个
              '621:': 70,  # 黑市鉴定：每次扣 1000 金币 + 1 遗失秘宝(45 钻)≈70 钻；玩家成批连鉴，完成率对数量不敏感 ⇒ 按价值定数量（用户 10-20：黑市 ROI 不正常）
              '440:140033': 500,  # 同游票：与她同游礼包 $1→1 张（另配足额钻石，同永生玫瑰礼包族）
              '440:55100': 50, '440:55101': 125, '440:4800001': 0.01, '440:1142': 0.03}  # 钻/个，同 task_unit_value_20261019.json
TARGET_ROI = {'1': 0.90, '2': 0.68, '3': 0.60}
CLONE_SRC = {}  # 联盟池克隆行 → 个人池源行
# 积分直接指定（用户 10-20：海妖 ROI 太高）：海妖集结每次≈112 钻（P2 类比），按价值要 35 次/8h 做不到 ⇒ 数量不动、积分压到下限附近
PTS_FIX = {'4003': {480: 40, 1440: 60, 2880: 80},
           '444': {480: 140, 1440: 240, 2880: 360}}  # 史诗信物只有 8h/24h；传奇信物三档稀有/史诗/传说  # 史诗英雄信物（用户 10-20：砍点，改成稀有 + 史诗两条弱任务）
LIMIT_FIX = {'9311049': 480, '9311050': 1440, '9313049': 480, '9313050': 1440}  # 史诗信物两条 24h/48h → 8h/24h
DROP_FAMS = {'440:1022'}  # 使用永生玫瑰：抽约会卡就是消耗玫瑰，和「约会抽卡」同时涨进度（用户 10-20：删永生玫瑰，留约会抽卡）
DROP_IDS = {'9312042', '9314042',  # 捐公会银币传说档（用户 10-20：删掉传说的）
            '9311064', '9313064'}  # 拜访点赞只留最简单的 8h 档（用户 10-20）
# 新增行（用户 10-20：「消耗同游票可以放进去」）：模板=同池永生玫瑰 8h 行；ID 9311123~125 / 9313123~125（dev/df/qa/master 查空）
ADD_ROWS = [  # (新ID, 模板行, 时限, 权重, 参数, 描述模板)
    ('9311123', '9311028', 480, 92, '140033', '累计使用 1 张同游票'), ('9311124', '9311028', 1440, 22, '140033', '累计使用 1 张同游票'),
    ('9311125', '9311028', 2880, 15, '140033', '累计使用 1 张同游票'),
    ('9313123', '9313028', 480, 92, '140033', '累计使用 1 张同游票'), ('9313124', '9313028', 1440, 22, '140033', '累计使用 1 张同游票'),
    ('9313125', '9313028', 2880, 15, '140033', '累计使用 1 张同游票'),
    # 消耗传奇英雄信物（用户 10-20：加稀有档，5/10/20 个，要求比原方案 20/40 削一半）；Parameter1=英雄品质 4（Hero.Quality 4=传奇）；模板=史诗信物行
    ('9311126', '9311049', 480, 60, '4', '消耗 1 个传奇英雄信物'), ('9311127', '9311049', 1440, 40, '4', '消耗 1 个传奇英雄信物'),
    ('9311128', '9311049', 2880, 25, '4', '消耗 1 个传奇英雄信物'),
    ('9313126', '9313049', 480, 60, '4', '消耗 1 个传奇英雄信物'), ('9313127', '9313049', 1440, 40, '4', '消耗 1 个传奇英雄信物'),
    ('9313128', '9313049', 2880, 25, '4', '消耗 1 个传奇英雄信物'),
]


def curve(cr):
    cr = max(cr, 0.005)
    return min(450, max(40, int(round((90 + 207 * (math.log(0.275) - math.log(cr))) / 10.0)) * 10))


def r10(x):
    return min(450, max(40, int(round(x / 10.0)) * 10))


def band(pts):
    return '1' if pts < 150 else ('2' if pts < 250 else '3')


def nice(x):
    if x < 10:
        return max(1, int(math.floor(x + 0.5)))
    p = 10 ** (int(math.floor(math.log10(x))) - 1)
    return int(math.floor(x / p + 0.5) * p)


def mult_of(tt, p1):
    return MULT.get(f'{tt}:{p1}', MULT.get(tt, 1.0))


def base_id(rid):
    return {'9313': '9311', '9314': '9312'}.get(rid[:4], rid[:4]) + rid[4:]


def main(tsv):
    comp = {it['ID']: it for it in json.load(io.open(os.path.join(HERE, 'task_completion_20261020.json'), encoding='utf-8'))['items']}
    p = os.path.join(tsv, 'ActvGuildRegatta__ActvGuildRegattaTask.tsv')
    data = io.open(p, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in data else '\n'
    lines = data.split(nl)
    h = next(l for l in lines if l.split('\t', 1)[0] == 'ID').split('\t')
    ix = {k: h.index(k) for k in ('Pool', 'TaskType', 'Parameter1', 'Count', 'Score', 'Quality', 'LimitMinutes')}
    # 新增行：缺就按模板插在模板后（幂等：已有则跳过）
    have = {l.split('	', 1)[0] for l in lines}
    for nid, tpl, lim, w, param, desc in ADD_ROWS:
        if nid in have:
            continue
        i = next(k for k, l in enumerate(lines) if l.split('	', 1)[0] == tpl)
        f = lines[i].split('	')
        f[0], f[ix['Parameter1']], f[ix['LimitMinutes']], f[h.index('Weight')] = nid, param, str(lim), str(w)
        f[-1] = desc
        j = max(k for k, l in enumerate(lines) if l.split('	', 1)[0] in have and l.split('	', 1)[0][:4] == nid[:4]) + 1
        lines.insert(j, '	'.join(f))
        have.add(nid)
    # 联盟池覆盖个人池全部任务（用户 10-20：「联盟池应该覆盖所有个人池的任务」）：个人池有、联盟池没有的类别整类克隆过去，
    # 数量 / 积分 / 品质和对应个人池行一致（9312←9311，9314←9313）；联盟原有类别和公会专属（帮助 / 捐银币）不动
    CLONE_SRC.clear()
    have = {l.split('	', 1)[0] for l in lines}
    fam_of = lambda f: (f[ix['TaskType']], f[ix['Parameter1']])  # noqa: E731
    for src_pool, dst_pool in (('9311', '9312'), ('9313', '9314')):
        live = [l.split('	') for l in lines if l.split('	', 1)[0].isdigit() and l.split('	')[1:2] == [src_pool]]
        data_drop = {r for r, it in comp.items() if int(it['LimitMinutes']) == 480 and float(it['rec_completion']) < DROP_MIN_8H}
        data_drop |= {'9313' + r[4:] for r in data_drop}
        live = [f for f in live if f[ix['TaskType']] not in DROP_TYPES and f[0] not in DROP_IDS and fam_of(f) not in {tuple(k.split(':')) for k in DROP_FAMS}
                and (f[0] not in data_drop or f"{f[ix['TaskType']]}:{f[ix['Parameter1']]}" in HOARD_UNIT)]  # 囤货道具 8h 档按价值保留，不吃低完成率删除
        dst_fams = {fam_of(l.split('	')) for l in lines if l.split('	', 1)[0].isdigit() and l.split('	')[1:2] == [dst_pool]
                    and l.split('	', 1)[0][4] != '5' and l.split('	', 1)[0][4] != '6'}  # 不含本脚本克隆出来的
        j = max(k for k, l in enumerate(lines) if l.split('	')[1:2] == [dst_pool]) + 1
        for f in live:
            if fam_of(f) in dst_fams:
                continue
            nid = dst_pool + str(int(f[0][4:]) + 500)
            CLONE_SRC[nid] = f[0]
            if f[0] in LIMIT_FIX:
                LIMIT_FIX[nid] = LIMIT_FIX[f[0]]
            if nid in have:
                continue
            g = list(f)
            g[0], g[ix['Pool']] = nid, dst_pool
            lines.insert(j, '	'.join(g))
            j += 1
            have.add(nid)
    rows = {}
    for l in lines:
        f = l.split('\t')
        if f[0].isdigit() and len(f) > ix['Quality'] and f[ix['Pool']] in PACK_BASE:
            if f[0] in LIMIT_FIX:
                f[ix['LimitMinutes']] = str(LIMIT_FIX[f[0]])
            rows[f[0]] = f
    # 数据行：数量 + 基础分（青铜~黄金池）
    drop, dplan = set(), {}
    for rid, it in comp.items():
        cr = float(it['rec_completion'])
        if int(it['LimitMinutes']) == 480 and cr < DROP_MIN_8H:
            drop.add(rid)
            continue
        if it.get('note', '').startswith('不可达'):
            cr = TARGET_CR[int(it['LimitMinutes'])]
        dplan[rid] = [int(it['rec_count']), curve(cr)]
    for r in NO_DATA:
        dplan.pop(r, None)
    drop |= {('9313' if r.startswith('9311') else '9314') + r[4:] for r in drop}
    # 每行：数量 / 基础分
    plan = {}
    for rid, f in rows.items():
        tt, lim, cnt = f[ix['TaskType']], int(f[ix['LimitMinutes']]), int(f[ix['Count']])
        b = base_id(rid)
        hk = f"{tt}:{f[ix['Parameter1']]}"
        if rid in drop and hk not in HOARD_UNIT:  # 囤货道具按价值定数量，不吃「8h 完成率 <10% 删」
            continue
        drop.discard(rid)
        if tt in DROP_TYPES or rid in DROP_IDS or hk in DROP_FAMS:
            drop.add(rid)
            continue
        if hk in HOARD_UNIT:
            pts = PTS_FIX.get(tt, {}).get(lim) or r10(STD[lim] * mult_of(tt, f[ix['Parameter1']]))
            c = nice(pts * 0.1 / TARGET_ROI[band(pts)] * 500 / HOARD_UNIT[hk])
            plan[rid] = [c if rid == b else nice(c * 1.3), STD[lim]]
            dplan.pop(b, None)
            continue
        if tt == '901':
            plan[rid] = [cnt, PACK_BASE[f[ix['Pool']]][cnt]]
        elif b in dplan:
            c, s = dplan[b]
            plan[rid] = [c if rid == b else nice(c * 1.3), s]
        else:
            plan[rid] = [cnt, STD[lim]]
    for rid, c in COUNT_FIX.items():
        if rid not in plan:  # 已删的行
            continue
        plan[rid][0] = c
        m = {'9311': '9313', '9312': '9314'}[rid[:4]] + rid[4:]
        if m in plan:
            plan[m][0] = nice(c * 1.3)
    # 同任务三档：数量递增（长档往短档压）+ 基础分递增
    fam = {}
    for rid in plan:
        f = rows[rid]
        if f[ix['TaskType']] != '901':
            fam.setdefault((f[ix['Pool']], f[ix['TaskType']], f[ix['Parameter1']]), []).append(rid)
    for ids in fam.values():
        ids.sort(key=lambda r: int(rows[r][ix['LimitMinutes']]))
        for i in range(len(ids) - 2, -1, -1):
            a, b = plan[ids[i]][0], plan[ids[i + 1]][0]
            if a >= b or (base_id(ids[i]) not in dplan and base_id(ids[i + 1]) in dplan and a * 2 > b):  # 短档没数据、长档有数据且短档超过长档一半 = 旧值没跟上
                plan[ids[i]][0] = nice(plan[ids[i + 1]][0] / 3.0)
        prev = 0
        for r in ids:
            plan[r][1] = max(plan[r][1], prev + 10)
            prev = plan[r][1]
    # 数量取整（用户 10-20：「非 5、10 的任务要求可以取整一下」）：<10 不动；10~99 取整到 5；100 起取整到 10（大数本来两位有效数字）
    #   取整后同任务三档若撞车，长档往上加一个步长，保证递增
    def round_req(n):
        if n < 10:  # 10-20 用户：「小于 10 的可以不管」（约会抽卡 8 次这类保留原值）
            return n
        step = 5 if n < 100 else 10 ** max(1, len(str(n)) - 2)
        return max(step, int(n / step + 0.5) * step)
    for key in sorted(fam, key=lambda k: k[0] in ('9313', '9314')):  # 先青铜~黄金池，史诗/传说池再按它 ×1.3（读回的旧值不参与，保证幂等）
        ids = fam[key]
        prev = 0
        for r in ids:
            b = base_id(r)
            if r != b and b in plan:
                plan[r][0] = nice(plan[b][0] * 1.3)
            c = round_req(plan[r][0])
            if c <= prev:
                c = prev + (1 if prev < 10 else 5 if prev < 100 else 10 ** max(1, len(str(prev)) - 2))
            plan[r][0] = prev = c
    for nid, src in CLONE_SRC.items():  # 克隆行 = 个人池对应行的最终数量 / 积分
        if src in plan and nid in plan:
            plan[nid] = list(plan[src])
    # 倍率 + 品质
    out, n_set, n_drop = [], 0, 0
    for l in lines:
        f = l.split('\t')
        rid = f[0]
        if rid in drop:
            n_drop += 1
            continue
        if rid in LIMIT_FIX:
            f[ix['LimitMinutes']] = str(LIMIT_FIX[rid])
        if rid in plan:
            c, s = plan[rid]
            s = r10(s * mult_of(f[ix['TaskType']], f[ix['Parameter1']]))
            s = PTS_FIX.get(f[ix['TaskType']], {}).get(int(f[ix['LimitMinutes']]), s)
            if f[ix['Count']] != str(c) and f[-1]:
                f[-1] = re.sub(r'\d[\d,]*', f'{c:,}', f[-1], count=1)
            f[ix['Count']], f[ix['Score']], f[ix['Quality']] = str(c), str(s), band(s)
            l = '\t'.join(f)
            n_set += 1
        out.append(l)
    io.open(p, 'w', encoding='utf-8', newline='').write(nl.join(out))
    print(f'写 {n_set} 行（四个池），删 {n_drop} 行')


if __name__ == '__main__':
    main(sys.argv[1])
