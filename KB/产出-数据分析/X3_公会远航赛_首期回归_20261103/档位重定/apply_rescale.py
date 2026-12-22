"""远航赛档位重定（11-03 用户终版）：在 x3-project worktree 里改 League 升降段 / Node 公会档 / Pass 通行证曲线。
基于 origin/master 原值断言（3afd7a92 那版），已改过再跑会断言失败停下。
用法：python -X utf8 apply_rescale.py <worktree>/gdconfig"""
import io, sys, collections
R = sys.argv[1]
def edit(path, fn):
    lines = io.open(path, encoding='utf-8', newline='').read().split('\n'); n = 0
    for i, l in enumerate(lines):
        c = l.split('\t')
        if c and c[0].isdigit():
            new = fn(c)
            if new is not None: lines[i] = '\t'.join(new); n += 1
    io.open(path, 'w', encoding='utf-8', newline='').write('\n'.join(lines)); return n
# League：列 16=UpScore 18=DownScore；用户定 升段=降段上限
L = {'930101': ('40000', '0', '3000', '0'), '930102': ('55000', '15000', '6000', '6000'), '930103': ('65000', '20000', '10000', '10000'),
     '930104': ('75000', '25000', '15000', '15000'), '930105': ('0', '30000', '0', '20000')}
def fl(c):
    if c[0] not in L: return None
    uo, do, un, dn = L[c[0]]; assert c[16] == uo and c[18] == do, (c[0], c[16], c[18]); c[16] = un; c[18] = dn
    to, tn = T[c[0]]; assert c[23] == to, (c[0], c[23]); c[23] = tn; return c
# 列 23=MeritTitleScores 功勋军衔：顶档=本段位通行证满级分，按旧比例取整 50
T = {'930101': ('350|1050|2050|3000|3950', '100|300|600|900|1200'), '930102': ('350|1050|2050|3000|3950', '150|400|700|1050|1400'),
     '930103': ('400|1100|2200|3200|4200', '150|450|850|1200|1600'), '930104': ('400|1150|2300|3400|4450', '150|500|950|1350|1800'),
     '930105': ('450|1250|2450|3600|4750', '200|600|1150|1650|2200')}
# Node 公会档（Owner=2）×0.3
M = {2500: 750, 6000: 1800, 10000: 3000, 14000: 4200, 19000: 5700, 24000: 7200, 30000: 9000, 36000: 10800, 42000: 12600, 50000: 15000,
     60000: 18000, 70000: 21000, 80000: 24000, 92000: 27600, 110000: 33000, 128000: 38400, 150000: 45000}
def fn(c):
    if c[1] in ('9321', '9322', '9323', '9324', '9325') and c[2] == '2': c[3] = str(M[int(c[3])]); return c
# Pass：用户 11-03 定 30% 参与者满级（20 级=1,200）+ 取整 50/100 + 白银以上追加级更难（每级 +200）
OLD = [100,250,400,550,700,850,1000,1200,1400,1600,1850,2100,2350,2600,2900,3150,3450,3700,4000,4400,4700,5000,5300,5600,5900]
NEW = [50,100,150,200,250,300,350,400,450,500,550,600,650,700,800,850,900,1000,1100,1200,1400,1600,1800,2000,2200]
def fp(c):  # 列：1=PassGroup 2=Level 3=Score
    if c[1] in ('9351', '9352', '9353', '9354', '9355'):
        lv = int(c[2]); assert int(c[3]) == OLD[lv - 1], (c[0], c[3]); c[3] = str(NEW[lv - 1]); return c
# 主表：买次数 500/700/1000 后锁 1000（10 次）+ 通行证额外 5 次（船长 ×2=10 靠代码）（列 5=BuyChancePrices 14=VoyageExtraChance）
def fm(c):
    if c[0] == '9301':
        assert c[5] == '100|200|300|500|800|1200' and c[14] == '3', (c[5], c[14])
        c[5] = '500|700|1000|1000|1000|1000|1000|1000|1000|1000'; c[14] = '5'; return c
print('main', edit(R + '/tsv/ActvGuildRegatta__ActvGuildRegatta.tsv', fm), '(应为 1)')
print('league', edit(R + '/tsv/ActvGuildRegatta__ActvGuildRegattaLeague.tsv', fl), '(应为 5)')
print('node', edit(R + '/tsv/ActvGuildRegatta__ActvGuildRegattaNode.tsv', fn), '(应为 71)')
print('pass', edit(R + '/tsv/ActvGuildRegatta__ActvGuildRegattaPass.tsv', fp), '(应为 111)')
