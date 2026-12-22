# 10-30 用户第二轮：头像框 500、装备宝箱 8000，木板和技能书恢复原值（技能书价格+限购都恢复）。在 MR 分支当前内容上改，断言旧值。
import sys, io
RULES = {
    '1722016': [(14, '100', '500')],
    '1721003': [(14, '5500', '8000')],
    '1721009': [(14, '65', '100')],
    '1721008': [(14, '160', '350'), (19, '300', '100'), (20, '300', '100')],
}
p = sys.argv[1]; s = io.open(p, encoding='utf-8', newline='').read()
lines = s.split('\n'); hit = set()
for i, l in enumerate(lines):
    f = l.split('\t')
    if f[0] in RULES:
        for c, old, new in RULES[f[0]]:
            assert f[c] == old, (f[0], c, f[c], old)
            f[c] = new
        lines[i] = '\t'.join(f); hit.add(f[0])
assert hit == set(RULES), set(RULES) - hit
io.open(p, 'w', encoding='utf-8', newline='').write('\n'.join(lines)); print(p, 'rows', len(hit))
