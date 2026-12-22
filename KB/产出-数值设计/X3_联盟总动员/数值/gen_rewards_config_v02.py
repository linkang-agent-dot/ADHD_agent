# -*- coding: utf-8 -*-
"""公会远航赛：把 rewards_v02（= 14_奖励内容_v1.0）的格子写进 X3 配置表，替换 gen_config_v01 留下的占位 Reward 786051。
用法：python gen_rewards_config_v02.py <x3仓 gdconfig/tsv 目录>   （幂等：先删本脚本号段再重写）
写什么：
- Reward__Reward.tsv：公会档 17 组（937001~937017）+ 通行证 60 组（938011~938203，=938000+等级*10+列，列 1免费/2远航/3船长）
  行号 16109101 起，插在名次奖块（16109001~16109100，SpecialRewardSettlement 已是正式内容）后面
  + 个人称号 5 组（937101~937105，各 1 行 = 称号道具 82031~82035 ×1，见习水手..传奇船长）（2026-10-15）
  + 938203（Lv20 船长列）末尾追加「远航船长」头像框道具 80132 ×1 + 「远航船长」铭牌道具 82036 ×1（2026-10-15）
- ActvGuildRegattaNode：Owner=2 公会档按组内顺序挂 9370xx；Owner=1 个人称号节点按组内积分升序挂 937101~937105
  （称号/头像框本体 = PlayerTitle 120~124 / AvatarFrame 10098 / 道具 Item 82031~82035、80132，14 天限时、纯外显无属性；
   这些行不归本脚本，在 Item / PlayerTitle / PersonalizeAvatarFrameCfg 表手配）
- ActvGuildRegattaPass：Free/Voyage/Captain 三列
号段 10-15 在 dev/df/qa/master 四分支查空。改数值改 rewards_v02.py 再重跑，禁手改 tsv。
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rewards_v02 as RW  # noqa: E402

ROW0 = 16109101
G_LADDER = 937000
G_PASS = 938000
G_TITLE = 937100
TITLE_ITEMS = [(82031, '见习水手（14天）'), (82032, '熟练水手（14天）'), (82033, '大副（14天）'),
               (82034, '航海长（14天）'), (82035, '传奇船长（14天）')]  # 组 937101~937105
FRAME_ITEM = (80132, '远航船长头像框（14天）')  # 追加进 938203
CAPTAIN_PLATE_ITEM = (82036, '远航船长（14天）')  # 铭牌 PlayerTitle 125，同追加进 938203（10-15 用户定：和头像框并存）
COLS = ('free', 'adv', 'lux')
COL_CN = {'free': '免费', 'adv': '远航', 'lux': '船长'}


def ladder_cells():
    w = [1 + i / 6 for i in range(12)]
    s = sum(w)
    cells = [RW.fill_cell(items, RW.LADDER_BUDGET * w[i] / s) for i, (_, _, items) in enumerate(RW.LADDER)]
    cells += [RW.fill_cell(items, 2000) for (_, _, _, items) in RW.EXTRA]
    return cells  # 17 档


def pass_cells():
    w = RW.weights()
    return [[RW.fill_cell(RW.SCHED[k][lv], RW.BUDGET[k] * w[lv]) for k in COLS] for lv in range(20)]


def read(path):
    with io.open(path, encoding='utf-8', newline='') as f:
        data = f.read()
    nl = '\r\n' if '\r\n' in data else '\n'
    return data, nl


def main(tsv):
    rp = os.path.join(tsv, 'Reward__Reward.tsv')
    data, nl = read(rp)
    lines = data.split(nl)
    tpl = next(l for l in lines if l.startswith('16109001\t')).split('\t')

    def row(rid, gid, item, n, remark, name=None):
        r = list(tpl)
        r[0], r[1], r[3], r[4], r[5], r[11], r[-1] = str(rid), str(gid), str(item), name or RW.ITEM[item][0], str(n), remark, str(rid)
        return '\t'.join(r)

    def mine(l):
        h = l.split('\t', 2)
        return len(h) > 2 and h[1].isdigit() and (G_LADDER < int(h[1]) < G_LADDER + 100 or G_TITLE < int(h[1]) < G_TITLE + 100 or G_PASS < int(h[1]) < G_PASS + 300)

    lines = [l for l in lines if not mine(l)]
    new, rid = [], ROW0
    for t, cell in enumerate(ladder_cells(), 1):
        for item, n, _ in cell:
            new.append(row(rid, G_LADDER + t, item, n, f'公会远航赛 公会档 {t}'))
            rid += 1
    for lv, cells in enumerate(pass_cells(), 1):
        for c, cell in enumerate(cells, 1):
            for item, n, _ in cell:
                new.append(row(rid, G_PASS + lv * 10 + c, item, n, f'公会远航赛 通行证 Lv{lv} {COL_CN[COLS[c-1]]}'))
                rid += 1
    # 938203 是最后一组，头像框紧跟其后 => 同组行号连续
    new.append(row(rid, G_PASS + 203, FRAME_ITEM[0], 1, '公会远航赛 通行证 Lv20 船长 头像框', FRAME_ITEM[1]))
    rid += 1
    new.append(row(rid, G_PASS + 203, CAPTAIN_PLATE_ITEM[0], 1, '公会远航赛 通行证 Lv20 船长 铭牌', CAPTAIN_PLATE_ITEM[1]))
    rid += 1
    for t, (item, name) in enumerate(TITLE_ITEMS, 1):
        new.append(row(rid, G_TITLE + t, item, 1, f'公会远航赛 个人称号 {t}', name))
        rid += 1
    at = max(i for i, l in enumerate(lines) if l.startswith('16109100\t')) + 1
    lines[at:at] = new
    with io.open(rp, 'w', encoding='utf-8', newline='') as f:
        f.write(nl.join(lines))
    print(f'Reward: {len(new)} 行 {ROW0}~{rid-1}')

    # Node
    np_ = os.path.join(tsv, 'ActvGuildRegatta__ActvGuildRegattaNode.tsv')
    data, nl = read(np_)
    out, idx = [], {}
    rank = {}  # 个人节点：组内按积分升序 -> 第 k 档称号
    for l in data.split(nl):
        f = l.split('\t')
        if len(f) > 5 and f[0].isdigit() and f[1].startswith('932') and f[2] == '1':
            rank.setdefault(f[1], []).append((int(f[3]), f[0]))
    rank = {g: {nid: k for k, (_, nid) in enumerate(sorted(v), 1)} for g, v in rank.items()}
    assert rank and all(len(v) == len(TITLE_ITEMS) for v in rank.values()), rank
    for l in data.split(nl):
        f = l.split('\t')
        if len(f) > 5 and f[0].isdigit() and f[1].startswith('932'):
            if f[2] == '2':
                idx[f[1]] = idx.get(f[1], 0) + 1
                f[5] = str(G_LADDER + idx[f[1]])
            else:
                f[5] = str(G_TITLE + rank[f[1]][f[0]])
            l = '\t'.join(f)
        out.append(l)
    with io.open(np_, 'w', encoding='utf-8', newline='') as fh:
        fh.write(nl.join(out))
    print('Node 公会档数/组:', idx)

    # Pass
    pp = os.path.join(tsv, 'ActvGuildRegatta__ActvGuildRegattaPass.tsv')
    data, nl = read(pp)
    out = []
    for l in data.split(nl):
        f = l.split('\t')
        if len(f) > 6 and f[0].isdigit() and f[1] == '9351':
            lv = int(f[2])
            f[4], f[5], f[6] = (str(G_PASS + lv * 10 + c) for c in (1, 2, 3))
            l = '\t'.join(f)
        out.append(l)
    with io.open(pp, 'w', encoding='utf-8', newline='') as fh:
        fh.write(nl.join(out))
    print('Pass: 20 级 × 3 列')


if __name__ == '__main__':
    main(sys.argv[1])
