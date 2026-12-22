# -*- coding: utf-8 -*-
"""公会远航赛 公会榜名次奖 v04（2026-10-22 用户：「公会榜应该也是段位宝箱为主，目前给的有点多了」「都要有，3-12 可以发加速」
「后面排名也可以区分一下奖励，别搞得太僵硬」）
+ 船队页/通行证页第 4 项权益文案「远航船长」→「船长铭牌(限时)」（同「船长头像框(限时)」写法，10-22 用户圈红框）。
用法：python gen_union_rank_v04.py <x3仓 gdconfig/tsv 目录>   （幂等：按组号/行号整段删了重写）

公会榜（SpecialRewardSettlement 9366~9370；奖励发给公会每个成员；组内最多 12 个公会）：
  原 = v0.1 占位（英雄美酒 + 1h 加速 + 驯养经验 2.5万~5.3万；名次段只有 1 / 2 / 3~12，3~12 名驯养经验反而比第 2 名多）
  新 = 名次段 1 / 2 / 3 / 4~6 / 7~12，本段位远航宝箱为主、加速/美酒补梯度（见 TABLE）
  被否：3~12 一刀切同一份（用户：太僵硬）；3~12 都给宝箱（全盟每人都拿，叠个人榜宝箱 5/4/3/2/1 偏多）
  量级：宝箱期望 732/1139/1609/2115/2508 钻；加速记账 800 钻/h（实际礼包成交 ≈$0.3~0.4/h，所以名次越后越靠加速）
行号 16109901~16109940（10-22 dev/df/qa 查空）；原占位行 16109069~16109100 删除。
"""
import io
import os
import sys

ROW0 = 16109901
OLD_ROWS = range(16109069, 16109101)
LEAGUE_CN = ['青铜', '白银', '黄金', '史诗', '传说']
CHEST = [1291, 1292, 1293, 1294, 1295]
WINE, SPEED = 7001, 11004
NAMES = {WINE: '英雄美酒', SPEED: '1小时通用加速'}
BRACKETS = [(1, 1), (2, 2), (3, 3), (4, 6), (7, 12)]
# 每段位每名次段：[(道具, 数量)]；道具 0 = 本段位宝箱。列 = 青铜/白银/黄金/史诗/传说
TABLE = [
    lambda li: [(0, 2), (WINE, [1, 1, 1, 2, 2][li])],
    lambda li: [(0, 1), (SPEED, [2, 2, 2, 3, 3][li])],
    lambda li: [(0, 1)],
    lambda li: [(SPEED, [2, 2, 3, 3, 4][li])],
    lambda li: [(SPEED, [1, 1, 2, 2, 2][li])],
]


CRLF, LF, TAB = chr(13) + chr(10), chr(10), chr(9)


def group_of(li, k):
    # 前三段沿用原组号 936126~936140（每段位 3 个），4~6 / 7~12 新组 936141~936150（每段位 2 个）
    return 936126 + li * 3 + k if k < 3 else 936141 + li * 2 + (k - 3)


PERK4 = ['船长铭牌(限时)', 'Captain Plate (Ltd.)', 'Placa de Capitán (lim.)', 'Plaque Capitaine (lim.)', 'Papan Nama Kapten (Terbatas)',
         'Kapitänsschild (begr.)', '선장 명패(기간 한정)', '船長銘牌(限時)', 'Табличка капитана (огр.)', 'Табличка капітана (обм.)',
         '船長ネームプレート(期間限定)', 'Targa Capitano (lim.)', 'Tabliczka Kapitana (lim.)', 'Placa de Capitão (lim.)',
         'Kaptan İsimliği (Sınırlı)', 'ป้ายชื่อกัปตัน (จำกัดเวลา)']


def main():
    tsv = sys.argv[1]
    p = os.path.join(tsv, 'Reward__Reward.tsv')
    raw = io.open(p, encoding='utf-8', newline='').read()
    nl = CRLF if CRLF in raw else LF
    lines = raw.split(nl)
    groups = {group_of(li, k) for li in range(5) for k in range(5)}
    rows = set(OLD_ROWS) | set(range(ROW0, ROW0 + 40))

    def mine(l):
        c = l.split(TAB)
        return len(c) > 1 and c[0].isdigit() and (int(c[0]) in rows or (c[1].isdigit() and int(c[1]) in groups))
    tmpl = next(l for l in lines if l.split(TAB)[1:2] == ['936126'])
    first = next(i for i, l in enumerate(lines) if mine(l))
    keep = [l for l in lines if not mine(l)]
    t = tmpl.split(TAB)
    new, rid = [], ROW0
    for li in range(5):
        for k, (lo, hi) in enumerate(BRACKETS):
            for item, n in TABLE[k](li):
                iid = CHEST[li] if item == 0 else item
                c = list(t)
                c[0], c[1], c[3], c[5], c[14] = str(rid), str(group_of(li, k)), str(iid), str(n), str(rid)
                c[4] = f'{LEAGUE_CN[li]}远航宝箱' if item == 0 else NAMES[item]
                c[11] = f'公会远航赛 名次奖 {LEAGUE_CN[li]} 公会榜 {lo}' + (f'~{hi}' if hi > lo else '') + '（v04）'
                new.append(TAB.join(c))
                rid += 1
    assert rid <= ROW0 + 40
    lines = keep[:first] + new + keep[first:]
    io.open(p, 'w', encoding='utf-8', newline='').write(nl.join(lines))
    print('Reward rows', len(new))

    p = os.path.join(tsv, 'Rank__SpecialRewardSettlement.tsv')
    raw = io.open(p, encoding='utf-8', newline='').read()
    nl = CRLF if CRLF in raw else LF
    lines = raw.split(nl)
    sg = {str(9366 + li) for li in range(5)}
    is_s = lambda l: l.split(TAB)[1:2] and l.split(TAB)[1] in sg  # noqa: E731
    first = next(i for i, l in enumerate(lines) if is_s(l))
    tmpl = lines[first].split(TAB)
    keep = [l for l in lines if not is_s(l)]
    new = []
    for li in range(5):
        for k, (lo, hi) in enumerate(BRACKETS):
            c = [''] * len(tmpl)
            c[0], c[1], c[2], c[3], c[4] = f'{9366 + li}{k + 1:02d}', str(9366 + li), str(lo), str(hi), str(group_of(li, k))
            if k == 0:
                c[5] = f'公会远航赛 名次奖 {LEAGUE_CN[li]} 公会榜（v04 1/2/3/4~6/7~12）'
            new.append(TAB.join(c))
    lines = keep[:first] + new + keep[first:]
    io.open(p, 'w', encoding='utf-8', newline='').write(nl.join(lines))
    print('Settlement rows', len(new))

    p = os.path.join(tsv, 'i18n', 'Text__Text.tsv')
    raw = io.open(p, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in raw else '\n'
    lines = raw.split(nl)
    hit = 0
    for i, l in enumerate(lines):
        c = l.split('\t')
        if c[0] == 'TXT_GuildRegatta_Perk4':
            c[3:19] = PERK4
            lines[i] = '\t'.join(c)
            hit += 1
    assert hit == 1, hit
    io.open(p, 'w', encoding='utf-8', newline='').write(nl.join(lines))
    print('i18n Perk4 ok')


if __name__ == '__main__':
    main()
