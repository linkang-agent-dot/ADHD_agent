# 万圣弹珠商店改价/限购 + 弹珠榜上榜门槛（用户 10-30 定）。断言旧值，命中数必须精确，保 LF 不动其他字节。
import sys, io
SHOP = {  # 行ID: [(列, 旧, 新), ...]   列 0-indexed：[14]价格 [19][20]限购
    '1722010': [(14, '16000', '1000')],
    '1722016': [(14, '1600', '100')],
    '1721003': [(14, '12000', '5500')],
    '1721005': [(14, '3400', '1600')],
    '1721008': [(14, '350', '160'), (19, '100', '300'), (20, '100', '300')],
    '1721009': [(14, '100', '65')],
    '1721006': [(19, '200', '100'), (20, '200', '100')],
    '1721007': [(19, '50', '100'), (20, '50', '100')],
}
RANK = {'2032': [(14, '250000', '150000')], '2033': [(14, '250000', '80000')]}

def apply(path, rules):
    s = io.open(path, encoding='utf-8', newline='').read()
    lines = s.split('\n'); hit = set()
    for i, l in enumerate(lines):
        f = l.split('\t')
        if f[0] in rules:
            assert f[0] not in hit, ('dup row', f[0])
            for c, old, new in rules[f[0]]:
                assert f[c] == old, (path, f[0], c, f[c], old)
                f[c] = new
            lines[i] = '\t'.join(f); hit.add(f[0])
    assert hit == set(rules), (path, set(rules) - hit)
    io.open(path, 'w', encoding='utf-8', newline='').write('\n'.join(lines))
    print(path, 'rows', len(hit))

apply(sys.argv[1], SHOP)
apply(sys.argv[2], RANK)
