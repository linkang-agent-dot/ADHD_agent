r"""X3 某道具在各礼包里「每美元给多少个」统计（给节日代币/钥匙/老虎机币估价、横比两期礼包用）。
用法(在 C:\x3-project 下): python -X utf8 x3_currency_per_dollar.py <itemID> [<itemID>...] [--ref origin/dev_festival]
口径: Pack.Price 是 PackPrice 表 ID（不是美元），美元=PackPrice.Dollar/100；Pack.Content=Reward 组号；锚点礼包的每$数量≈该道具官方单价。"""
import csv, io, subprocess, sys, collections, statistics
args = [a for a in sys.argv[1:] if not a.startswith('--')]
ref = sys.argv[sys.argv.index('--ref') + 1] if '--ref' in sys.argv else 'origin/dev_festival'
args = [a for a in args if a != ref]
def load(t):
    s = subprocess.run(['git', 'show', f'{ref}:gdconfig/tsv/{t}.tsv'], capture_output=True, check=True).stdout.decode('utf-8')
    return list(csv.reader(io.StringIO(s), delimiter='\t'))
rw, pk, pp = load('Reward__Reward'), load('Pack__Pack'), load('Pack__PackPrice')
price = {r[0]: int(r[1]) / 100 for r in pp[6:] if r and r[0].isdigit() and r[1].isdigit()}
H = pk[5]; C = H.index('Content'); P = H.index('Price')
grp = collections.defaultdict(dict)
for r in rw[6:]:
    if len(r) > 5 and r[1] and r[5].strip().isdigit():
        grp[r[1]][r[3]] = grp[r[1]].get(r[3], 0) + int(r[5])
for item in args:
    out = sorted((grp[r[C]][item] / price[r[P]], price[r[P]], grp[r[C]][item], r[0], r[2][:30])
                 for r in pk[6:] if len(r) > C and r[P] in price and r[C] in grp and item in grp[r[C]])
    if not out: print(item, '无礼包投放'); continue
    print(f'## {item} n={len(out)} 每$数量 中位={statistics.median(x[0] for x in out):.2f} 最低={out[0][0]:.2f} 最高={out[-1][0]:.2f}')
    for x in out[:3] + out[-3:]: print('   %.2f/$  $%s x%d %s %s' % x)
