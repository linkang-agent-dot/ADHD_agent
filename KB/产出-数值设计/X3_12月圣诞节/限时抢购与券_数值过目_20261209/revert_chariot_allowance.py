# 用户 12-09：战车抽奖（星辉礼堡 chain 720）先不挂折扣券 → 清空 2026404~409/411 的 Pack.Allowance
import sys
EXP = {'2026404':'105','2026405':'105','2026406':'106','2026407':'106','2026408':'107','2026409':'107','2026411':'108'}
p = sys.argv[1].rstrip('/') + '/gdconfig/tsv/Pack__Pack.tsv'
lines = open(p,'rb').read().split(b'\n'); hit=set()
for i,l in enumerate(lines):
    f=l.split(b'\t'); k=f[0].decode()
    if k in EXP:
        assert f[49].decode()==EXP[k],(k,f[49]); f[49]=b''; lines[i]=b'\t'.join(f); hit.add(k)
assert hit==set(EXP), set(EXP)-hit
open(p,'wb').write(b'\n'.join(lines)); print('cleared',sorted(hit))
