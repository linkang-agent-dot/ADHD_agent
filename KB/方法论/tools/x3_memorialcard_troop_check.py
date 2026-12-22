# -*- coding: utf-8 -*-
"""纪念卡属性 vs 英雄兵种 匹配核查（配完新纪念卡必跑）。

## 为什么要有它（2026-08-27 周年庆实证，6 张里 3 张错）
纪念卡的兵种属性应当跟随卡面英雄的兵种，但**克隆新卡会直接继承源卡的属性组**，
只改数值不改 PropType ⇒ 兵种张冠李戴，配置层零报错、导表也过，只能靠人眼发现。
实测：卡84/90(凌霜=斗士)、卡85(赛米拉=射手) 三张全被配成「猎人攻击」，
同批的 87/88/89 却是对的 —— 说明规则本身就是「跟随英雄兵种」，这三张是漏改。

## 卡 → 英雄 怎么查（config 里没有直接字段，这条链是本工具的核心）
    MemorialCard.Memory1Dialogue
      → Dialogue 链（沿 NextID 走）第一个 RoleName 非空的节点
      → 角色名 → Hero 表 TXT_Hero_Name_<id> 反查 → Hero.Soldier(col7)
    Soldier: 1=猎人Hunter 2=射手Shooter 3=斗士Fighter

⚠️ 只有带「回忆剧情」的卡能自动核（周年庆这批新卡）。
   老卡没有 Memory1Dialogue 字段值 ⇒ config 里查不到对应英雄，本工具会单独列出来，
   要核只能靠卡面图或人工映射表，别当成"通过"。

## 用法
    python x3_memorialcard_troop_check.py [--repo C:/x3-project] [--all]
（2026-09-23 默认仓已切 x3-project；读磁盘 gdconfig/tsv/，禁用老仓 C:/x3/gdconfig 会被拒）
退出码：0=全匹配；1=有不匹配（可挂 CI/收工守门）。
"""
import argparse, csv, io, os, sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）
SOLD = {'1': '猎人', '2': '射手', '3': '斗士'}


def load(repo, name):
    p = os.path.join(RR.gdconfig_dir(repo), 'tsv', name)
    return list(csv.reader(io.open(p, encoding='utf-8'), delimiter='\t'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default=RR.DEFAULT_REPO, help='x3-project 仓根/worktree（默认 %(default)s）')
    ap.add_argument('--all', action='store_true', help='把无剧情、查不到英雄的卡也列出来')
    a = ap.parse_args()

    t = {}
    for l in io.open(os.path.join(RR.gdconfig_dir(a.repo), 'tsv', 'i18n', 'Text__Text.tsv'), encoding='utf-8'):
        f = l.split('\t')
        if f and f[0].startswith('TXT_'):
            for k in f[0].split('|'):
                t.setdefault(k, f[3] if len(f) > 3 else '')

    hs = {}
    for r in load(a.repo, 'Hero__Hero.tsv')[6:]:
        if r and r[0].strip().isdigit() and len(r) > 7:
            n = (t.get('TXT_Hero_Name_%s' % r[0], '') or '').strip()
            if n and n not in hs:
                hs[n] = (SOLD.get(r[7], '兵种' + r[7]), r[0], r[2])

    dmap = {r[0]: r for r in load(a.repo, 'Dialogue__Dialogue.tsv')[6:] if r and r[0].strip().isdigit()}

    def speaker(start):
        cur, n = start, 0
        while cur and cur != '0' and n < 40:
            d = dmap.get(cur)
            if not d:
                return ''
            nm = d[6].strip() if len(d) > 6 else ''
            if nm:
                return t.get(nm, nm)
            cur = d[1].strip() if len(d) > 1 else ''
            n += 1
        return ''

    gp = {}
    for r in load(a.repo, 'MemorialCard__MemorialCardLevel.tsv')[6:]:
        if len(r) > 7 and r[0].strip().isdigit() and r[2] not in gp:
            gp[r[2]] = (r[6].split('<')[0].strip(), r[7])

    cards = [r for r in load(a.repo, 'MemorialCard__MemorialCard.tsv')[6:] if r and r[0].strip().isdigit()]
    bad, unknown, ok = [], [], []
    for r in cards:
        cid, grp = r[0], r[9]
        d1 = r[16].strip() if len(r) > 16 else ''
        nm = t.get('TXT_MemorialCard_Name_%s' % cid, '')
        attr, per = gp.get(grp, ('?', '?'))
        if not d1 or d1 == '0':
            unknown.append((cid, nm, grp, attr))
            continue
        h = speaker(d1)
        sold = hs.get(h, ('?',))[0]
        (ok if (sold != '?' and sold in attr) else bad).append((cid, nm, h, sold, grp, attr, per))

    print('纪念卡 %d 张：可自动核 %d，匹配 %d，不匹配 %d，无剧情查不到英雄 %d'
          % (len(cards), len(ok) + len(bad), len(ok), len(bad), len(unknown)))
    if bad:
        print('\n❌ 兵种不匹配：')
        print('  %-5s %-12s %-10s %-6s %-6s %-11s %s' % ('卡', '卡名', '英雄', '兵种', '组', '卡片属性', '每级'))
        for c in bad:
            print('  %-5s %-12s %-10s %-6s %-6s %-11s %s' % c)
    if ok:
        print('\n✅ 匹配：' + ', '.join('%s %s(%s)' % (c[0], c[1], c[3]) for c in ok))
    if unknown:
        print('\n⚠️ 无回忆剧情、config 查不到对应英雄的 %d 张（**不等于通过**，需人工核卡面）：' % len(unknown))
        if a.all:
            for c in unknown:
                print('     卡%-5s %-14s 组%-6s %s' % c)
        else:
            print('     加 --all 列出全部')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
