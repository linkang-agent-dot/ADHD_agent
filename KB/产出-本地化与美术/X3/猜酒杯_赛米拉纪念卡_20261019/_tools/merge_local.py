# 本地验证专用（照 x3_row_sync_branch.py：所有行逐字保留，只按 col0 键删/替换/追加）。
# 目标 = 临时 worktree（主工作区当前状态）；改动集 = 猜酒杯 worktree 相对其 HEAD 的差；
# 另补「猜酒杯 worktree 有、目标没有」的行（df 上的皮肤道具 / L50 奖励等主工作区旧分支缺的行），只补形如 ID / TXT_ 的键。
import io, re, subprocess, sys
DST, WT = 'C:/x3p-wt-winecup-local/gdconfig/tsv/', 'C:/x3p-wt-winecup/gdconfig/tsv/'
GOOD = re.compile(r'^(\d+|TXT_\S+)$')
key = lambda l: l.split('\t', 1)[0]


NEED_ITEMS = set()


def need(t, k, v):
    """目标缺的 df 行只补猜酒杯用到的：关卡/成就礼包奖励组 923xx/925xx、这些组发的道具、猜酒杯与这些道具的文案。"""
    if t.startswith('Reward'):
        return 92300 <= int(v.split('\t')[1] or 0) < 92600
    if t.startswith('Item'):
        return k in NEED_ITEMS
    if t.startswith('Hero__HeroSkin'):
        return k == '101705'   # 皮肤道具 5301705 的依赖
    if t.startswith('i18n'):
        return 'WineCup' in k or any(i in k for i in NEED_ITEMS)
    return False


def lines_of(s):
    return s.replace('\r\n', '\n').split('\n')


for t in sys.argv[1:]:
    base = {key(l): l for l in lines_of(subprocess.run(['git', '-C', 'C:/x3p-wt-winecup', 'show', 'HEAD:gdconfig/tsv/' + t], capture_output=True).stdout.decode('utf-8')) if l and GOOD.match(key(l))}
    wt = {key(l): l for l in lines_of(io.open(WT + t, encoding='utf-8', newline='').read()) if l and GOOD.match(key(l))}
    raw = io.open(DST + t, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in raw else '\n'
    lines = lines_of(raw)
    have = {key(l) for l in lines if l}
    dele = {k for k in base if k not in wt}
    upd = {k: v for k, v in wt.items() if base.get(k) != v or (k not in have and need(t, k, v))}
    if t.startswith('Reward'):
        NEED_ITEMS.update(v.split('\t')[3] for v in upd.values())
    lines = [l for l in lines if not (l and key(l) in dele)]
    idx = {key(l): i for i, l in enumerate(lines) if l and GOOD.match(key(l))}
    ch, add = 0, []
    for k, v in upd.items():
        if k in idx:
            if lines[idx[k]] != v:
                lines[idx[k]] = v
                ch += 1
        else:
            add.append(v)
    while lines and lines[-1] == '':
        lines.pop()
    lines += add + ['']
    io.open(DST + t, 'w', encoding='utf-8', newline='').write(nl.join(lines))
    print('%-40s del %d chg %d add %d' % (t, len(dele & have), ch, len(add)))
