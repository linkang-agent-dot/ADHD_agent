# 异族大富翁：特权「击杀奖励加成 / 格子满级」对整活动产出的解析估算（12-10 第二轮复查用）
# 用法：python -X utf8 privilege_estimate.py [nb5p1.json 路径]
# 原理：基线取 12-01 一期模拟（nb5p1.json 的 P1）。击杀奖励连返骰一起 ×m，格子伤害 ×L，
#   每次投骰的返骰 r = k0*L*ret*m，每外部骰投掷 R = 1/(1-r)（r>=1 时发散，骰子用不完），
#   价值 = 投骰池/投掷*R + 阶段伤害档/伤害*D*L*R + 击杀*R*信物概率*$10*m。
# 局限：伤害档有上限（鲸鱼偏高）；没算血上限 +6、自动复活省下的骰子（都会让产出更高）。
import json, sys
p = sys.argv[1] if len(sys.argv) > 1 else r'C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\异族大富翁_数值_20261125\收口_20261201\nb5p1.json'
d = json.load(open(p, encoding='utf-8'))['P1']
R0, K0, De, tot, pool, sig = d['rolls_per_ext'], d['kills_per_ext'], d['dmg_per_ext'], d['total'], d['pool_per_dice'], d['kill_p']
SIGV = 10.0
killv = K0 * sig * SIGV; other = tot - pool - killv
k0, ret, pr, perdmg, D0 = K0 / R0, (R0 - 1) / K0, pool / R0, other / De, De / R0
def per_ext(m, L):
    r = k0 * L * ret * m
    if r >= 1: return None
    R = 1 / (1 - r); return pr * R + perdmg * D0 * L * R + k0 * L * R * sig * SIGV * m
base = per_ext(1, 1)
for name, m, L in [('1档125%', 1.25, 1), ('2档150%', 1.5, 1), ('3档200%', 2, 1), ('3档+满级×1.5', 2, 1.5), ('3档+满级×2', 2, 2), ('3档+满级×3', 2, 3)]:
    v = per_ext(m, L); print(name, '发散' if v is None else f'${v:.2f}/外部骰 ({v / base - 1:+.0%})')

# 12-10 已拍「不做返骰」（MR !7054）：ret=0，R=1，特权只放大信物/代币
def no_return(m): return pr + perdmg * D0 + k0 * sig * SIGV * m
nb = no_return(1); print(f'无返骰基线 ${nb:.2f}/外部骰 ({nb / base - 1:+.0%} vs 含返骰)')
for name, m in [('无返骰1档', 1.25), ('无返骰2档', 1.5), ('无返骰3档', 2)]: print(name, f'${no_return(m):.2f} ({no_return(m) / nb - 1:+.0%})')
