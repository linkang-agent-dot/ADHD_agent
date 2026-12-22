# -*- coding: utf-8 -*-
"""黑五周次顺延（用户 11-05 定：W1 福箱 11-13~22 / W2 挖孔 11-23~29 / W3 老虎机 11-30~12-06）的配置改动。
python shift_fix.py <wt>   每处先断言旧值。
"""
import sys, os
W = sys.argv[1]
P = lambda t: os.path.join(W, 'gdconfig', 'tsv', t)


def load(t): return open(P(t), 'rb').read().decode('utf-8').split('\n')
def save(t, L): open(P(t), 'wb').write('\n'.join(L).encode('utf-8'))
def idx(L, key):
    h = [i for i, l in enumerate(L) if l.split('\t', 1)[0] == key]; assert len(h) == 1, (key, len(h)); return h[0]


# ① 门头展示 TC1519：11-27 → 11-30 00:00 UTC 起，持续 7 天不变（对齐 W3 拜访 105609）
L = load('TimeCycle__TimeCycle.tsv'); i = idx(L, '1519'); f = L[i].split('\t')
assert f[5] == '2026-11-27 00:00:00' and f[7] == '6d23h59m59s', f[:8]
f[5] = '2026-11-30 00:00:00'
f[1] = '活动-26黑五节-门头装扮展示(黑金名品大厦)-2026/11/30 UTC 0点开，持续7天(对齐W3拜访105609；周次顺延11-05)'
L[i] = '\t'.join(f); save('TimeCycle__TimeCycle.tsv', L); print('TC1519 -> 2026-11-30')

# ② 预购连锁 ChainPack 876：D14 档解锁 336h(11-27) → 408h(11-30，W3 首日)
L = load('Pack__ChainPack.tsv'); i = idx(L, '876'); f = L[i].split('\t')
c = [k for k, x in enumerate(f) if x == '9|0|72|168|336']; assert len(c) == 1, c
f[c[0]] = '9|0|72|168|408'; L[i] = '\t'.join(f); save('Pack__ChainPack.tsv', L); print('ChainPack876 col', c[0], '-> 408')

# ③ P3 巡航集市能量铲 136009 恢复（新 P3 11-23~29 与挖孔 11-23~29 完全重合）；原行取自 !5148 删除前，插回原位置（136012 之后）
ROW = '136009\t1360\t1\t8501001\t能量铲\t1\t1202\t160\t50\t996\t\t\t\t\t\t'
L = load('ActvExchange__ActvExchange.tsv')
assert not [l for l in L if l.split('\t', 1)[0] == '136009'], 'already there'
a = idx(L, '136012'); L.insert(a + 1, ROW); save('ActvExchange__ActvExchange.tsv', L); print('136009 restored after 136012')
