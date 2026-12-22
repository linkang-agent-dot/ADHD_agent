# 圣诞折扣券可用礼包：给当期主活动锚点连锁礼包挂 Pack.Allowance（col49），照黑五逻辑。
# 用法: python apply_coupon_packs_xmas.py <worktree>
import sys
TIER2A = {'105': '105', '107': '106', '111': '107', '116': '108', '115': '109'}  # 价格档 -> PackAllowance
PACKS = ['2026404','2026405','2026406','2026407','2026408','2026409','2026411',   # 星辉礼堡探索礼包 chain 720（29.99 档 2026410 无折扣档，不挂）
         '4905018','4905019','4905020','4905022','4905023',                         # 礼物工坊·圣诞冲刺 chain 22004（29.99 档 4905021 不挂）
         '4905052','4905053','4905054']                                              # 礼物工坊·精灵特权 chain 22008（主活动 10072201 的连锁）
p = sys.argv[1].rstrip('/') + '/gdconfig/tsv/Pack__Pack.tsv'
b = open(p, 'rb').read()
lines = b.split(b'\n')
hit = {}
for i, l in enumerate(lines):
    f = l.split(b'\t')
    k = f[0].decode()
    if k in PACKS:
        assert k not in hit, ('dup', k)
        assert len(f) > 49, (k, len(f))
        tier = f[7].decode(); assert tier in TIER2A, (k, tier)
        assert f[49] == b'', (k, f[49])
        f[49] = TIER2A[tier].encode()
        lines[i] = b'\t'.join(f); hit[k] = (tier, TIER2A[tier])
assert set(hit) == set(PACKS), set(PACKS) - set(hit)
open(p, 'wb').write(b'\n'.join(lines))
for k in PACKS: print(k, 'tier', hit[k][0], '-> Allowance', hit[k][1])
