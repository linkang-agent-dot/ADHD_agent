# -*- coding: utf-8 -*-
"""钓鱼3749 基础收益表生成器：读 worktree tsv + 模拟结果 JSON，出 README.md 与单文件 HTML。只读配置。"""
import json, os, html, sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tsv import rows, T_, item, reward
from sim import FISH, LV, DROPS, HIT_CUR, COMP_CUR, TIER, FQW

OUT = sys.argv[1]
DATA = sys.argv[2] if len(sys.argv) > 2 else HERE
steady = json.load(open(os.path.join(DATA, 'steady.json'), encoding='utf-8'))
newp = json.load(open(os.path.join(DATA, 'newplayer.json'), encoding='utf-8'))
perlv = json.load(open(os.path.join(DATA, 'perlevel.json'), encoding='utf-8'))
tprob = json.load(open(os.path.join(DATA, 'targetprob.json'), encoding='utf-8'))

COIN_USD = 0.048          # 1鱼币=1勋章=24钻，500钻=$1
FLOOR_USD = 13.3333 / 500  # 1勋章换1分钟通用加速(13.33钻)的保底路线
QN = {1: '稀有', 2: '史诗', 3: '传说', 4: '非凡'}
FARM = {'21760001': '碧海渔场', '21760002': '幽蓝深渊'}
WT = 'C:\\x3p-wt-fishing-opt-20261105'
COMMIT = '80583a252f8'

def usd(x, d=3):
    return f'${x:.{d}f}'
def f2(x, d=2):
    return f'{x:,.{d}f}'

# ---------- 基础数据 ----------
unlock_lv = {}
for l in LV:
    for fid in [x.strip() for x in l['NewlyUnlockedFishIDs'].split('|')]:
        unlock_lv[fid] = int(l['Level'])
pool_of = {(l['FarmID'], int(l['Level'])): l['DropPoolID'] for l in LV}
def prob(fid, lv):
    farm = FISH[fid]['FarmID']
    p = DROPS[pool_of[(farm, lv)]]
    tot = sum(w for _, w in p)
    w = sum(w for f, w in p if f == fid)
    return w / tot
def first_bait(f):
    rs = reward(f['FirstRewardID'])
    return sum(int(r['MinNum']) for r in rs if r['ItemID'] == '9201070')

tables = []   # (id, title, intro, headers, rows, conclusions)

# ---------- 表1 鱼种基础表 ----------
h1 = ['鱼名', '品质', '所在渔场', '解锁等级', '碧海渔场出现概率（Lv8全解锁）', '幽蓝深渊出现概率（Lv8全解锁）', '解锁当级出现概率',
      'Point', '普通钓到给鱼币（免费竿，现配置）', '首次钓到额外给', '首次奖励吃不吃鱼竿加成（代码）', '是否目标鱼候选', '当选目标时命中额外鱼币（现配置）']
r1 = []
for fid in sorted(FISH):
    f = FISH[fid]; q = int(f['Quality']); farm = f['FarmID']
    p8 = prob(fid, 8); pu = prob(fid, unlock_lv[fid])
    if farm == '21760001':
        tp = tprob['cnt'].get(fid, 0) / tprob['N']
        cand = f'是；Lv8时每轮被抽中约{tp*100:.1f}%'
        c1, c2 = f'{p8*100:.2f}%', '—（不产）'
    else:
        cand = '配置上是；代码上实际抽不到（见不符#4）'
        c1, c2 = '—（不产）', f'{p8*100:.2f}%'
    r1.append([T_(f['Name']), QN[q], FARM[farm], f'Lv{unlock_lv[fid]}', c1, c2, f'{pu*100:.2f}%', f['Point'], f['Point'],
               f'鱼饵×{first_bait(f)}（图鉴里手动领，0鱼币）', '不吃', cand, HIT_CUR[q]])
tables.append(('t1', '表1 鱼种基础表（64种，两个渔场各32种）',
    '概率=该鱼在当前等级掉落池里的权重÷池内总权重（代码按权重归一，FishingGameRules.cs:44-66、186-204）。两个渔场掉落结构完全对称，所以同品质同位置的鱼概率一样。首次奖励=FirstRewardID奖励组内容，内容全是鱼饵。',
    h1, r1,
    ['一条鱼「普通钓到」给的鱼币就等于它的 Point：稀有2、史诗4、传说10、非凡50，现配置下所有鱼竿都是×1。',
     '「首次钓到」不给鱼币，只给鱼饵（稀有3/史诗5/传说10/非凡20个），要到图鉴里点领取；代码领取时不读鱼竿，所以首次奖励不吃加成，和用户口径一致。',
     '幽蓝深渊的鱼按配置能当目标鱼，但代码只在开局和「集齐」时按当前渔场抽目标，开局固定抽碧海渔场的鱼，导致在幽蓝深渊永远集不齐、拿不到目标奖励（见不符#4）。']))

# ---------- 表2 按品质汇总 ----------
h2 = ['品质', '每个渔场鱼种数', '平均Point', '平均鱼币/条（免费竿·现配置）', '出现概率合计（Lv8，每个渔场）', '出现概率合计（Lv1，每个渔场）', '首次返饵/种', '当选目标命中额外鱼币']
r2 = []
for q in (4, 3, 2, 1):
    fs = [f for f in FISH.values() if int(f['Quality']) == q and f['FarmID'] == '21760001']
    pts = [int(f['Point']) for f in fs]
    p8 = sum(prob(f['ID'], 8) for f in fs)
    p1 = sum(prob(f['ID'], 1) for f in fs if unlock_lv[f['ID']] <= 1)
    r2.append([QN[q], len(fs), f2(sum(pts)/len(pts), 1), f2(sum(pts)/len(pts), 1), f'{p8*100:.2f}%', f'{p1*100:.2f}%', f'鱼饵×{first_bait(fs[0])}', HIT_CUR[q]])
ep8 = sum(prob(f['ID'], 8) * int(f['Point']) for f in FISH.values() if f['FarmID'] == '21760001')
r2.append(['合计/期望', 32, '—', f'期望 {ep8:.3f} 币/条', '100.00%', '100.00%', '每渔场合计 鱼饵×196', '—'])
tables.append(('t2', '表2 按品质汇总',
    '同品质的鱼 Point 完全相同，所以平均 Point=该品质 Point。两个渔场数字相同，表里只列一份。',
    h2, r2,
    [f'满级（Lv8）时钓一条鱼的期望 Point 是 {ep8:.3f} 币：70.31%是稀有（2币），非凡鱼只有0.39%。',
     '品质越高 Point 越高（2/4/10/50），没有倒挂；每级掉落池的概率合计都是100%（代码按权重归一）。',
     '等级越低池子越「穷」：Lv1只有稀有+史诗，期望2.2币/条；但低等级目标鱼奖励极高，见表4-C。']))

# ---------- 表3 鱼竿加成表 ----------
rods = {r['ID']: r for r in rows('ActvFishingGameRod__ActvFishingGameRod')}
h3 = ['鱼竿', '礼包/价格', '对应竿配置', '一次钓几条（代码）', '鱼币倍率：现配置（ScoreBonusBp）', '鱼币倍率：用户11-09已确认（未落表）', '对首次奖励的影响', '对三目标的影响', '其他字段现值']
def rodrow(name, pack, rid, cnt, conf):
    r = rods[rid]
    return [name, pack, f"{rid}（{item(r['ItemID'])}）", cnt, f"×{1+int(r['ScoreBonusBp'])/10000:g}（字段={r['ScoreBonusBp']}）", conf,
            '无：首次奖励领取不读鱼竿（OrdersAndCollection.cs:125-144）',
            '奖励数额不乘倍率（Catch.cs:177-182）；一次钓多条时同种鱼一批只算一次、集齐后本批余下的鱼不进入下一轮（FishingGameRules.cs:165-167、Catch.cs:181/224-226），所以批量越大目标收入越少',
            f"判定区{int(r['HitAreaBp'])/100:g}%、重量下限+{int(r['BigFishLowerBoundBp'])/100:g}%、FishCoinBonusBp={r['FishCoinBonusBp']}"]
r3 = [rodrow('免费竿', '默认，无礼包', '21219116', '1条', '×1（不变）'),
      rodrow('×5竿', '4903086 $4.99', '21219117', '手动最多5条', '×1.2'),
      rodrow('×10竿', '4903087 $19.99', '21219119', '手动最多10条', '×1.6'),
      rodrow('跳过动画竿', '4903088 $49.99', '21219123', '手动最多10条；跳过动画=min(剩余鱼饵,50)条', '×2'),
      rodrow('一键全购', '4903089 $49.99（三档都记已买）', '21219123', '同跳过动画竿（取已买最高档，不叠加）', '×2（同最高档，不叠乘）')]
tables.append(('t3', '表3 鱼竿加成表',
    '当前竿=链式礼包960里已买的最高档（FishingGameRodRules.cs:32-54）；手动上限=min(本竿条数, 非自动竿最大条数10)，跳过动画只有自动竿能用（Catch.cs:46-48、FishingGameRodRules.cs:77-96）。每条鱼扣1个鱼饵（Catch.cs:203）。钓鱼鱼币公式：本批ΣPoint×(10000+ScoreBonusBp)÷10000，整批向下取整（Catch.cs:165）。',
    h3, r3,
    ['现配置里四根竿的鱼币倍率全是×1，买竿只买到「一次钓几条」和最高档皮肤，不多给一个鱼币。',
     '用户11-09确认的×1.2/×1.6/×2要填进 ScoreBonusBp 才生效；FishCoinBonusBp 只被已下线的交单代码读，填它没有用。',
     '任何鱼竿都不影响首次奖励；对三目标是负影响（批量越大越亏，跳过动画×50时满级目标收入少约13%）。']))

# ---------- 表4 单次期望 ----------
def tot(k):
    v = steady[k]; return v['point'] + v['hit'] + v['comp']
h4 = ['渔场', '鱼竿（每批条数）', 'Point鱼币/饵', '目标命中鱼币/饵', '集齐奖励鱼币/饵', '合计鱼币/饵：现配置', '≈美元/饵：现配置', '合计鱼币/饵：竿倍率按11-09确认', '≈美元/饵：11-09倍率']
r4 = []
rodlist = [('免费竿', 1), ('×5竿', 5), ('×10竿', 10), ('跳过动画竿', 50)]
for farm in ('21760001', '21760002'):
    for nm, b in rodlist:
        c = steady[f'{farm}|{nm}|cur|cur']; cf = steady[f'{farm}|{nm}|conf|cur']
        t = tot(f'{farm}|{nm}|cur|cur'); tc = tot(f'{farm}|{nm}|conf|cur')
        r4.append([FARM[farm], f'{nm}（{b}条/批）', f2(c['point'], 3), f2(c['hit'], 3), f2(c['comp'], 3), f2(t, 3), usd(t*COIN_USD), f2(tc, 3), usd(tc*COIN_USD)])
free_t = tot('21760001|免费竿|cur|cur'); skip_conf = tot('21760001|跳过动画竿|conf|cur'); skip_cur = tot('21760001|跳过动画竿|cur|cur')
tables.append(('t4a', '表4-A 单次期望（稳态：满级Lv8、64种首次奖励都已领完）',
    '每格=消耗1个鱼饵的期望鱼币（Point 理论值3.125，下表为模拟值≈3.12），蒙特卡洛60万饵/格（种子7，逐行复刻 Catch.cs / FishingGameRules.cs 的抽鱼、目标、集齐、整批取整逻辑）。三目标奖励用 worktree 现值（命中按鱼品质20/40/80/160，集齐200，集齐立即重抽）。美元=鱼币×$0.048。',
    h4, r4,
    [f'碧海渔场满级、免费竿：一个鱼饵≈{free_t:.2f}鱼币≈{usd(free_t*COIN_USD)}，其中 Point 3.12币、目标鱼2.23币。',
     f'现配置下买竿不多给币：跳过动画竿反而因为批量结算降到{skip_cur:.2f}币/饵；按11-09倍率落表后最高竿≈{skip_conf:.2f}币/饵≈{usd(skip_conf*COIN_USD)}。',
     '幽蓝深渊只有 Point 收入（3.12币/饵），目标鱼奖励是0，这是代码问题（不符#4）。']))

h4b = ['新号累计钓到第N条', '大约到达等级', '累计鱼币（Point+目标+集齐）', '平均鱼币/饵', '≈美元/饵', '累计首次返饵', '每饵返饵', '已收集种数（/32）', '跳过动画竿同N：平均鱼币/饵']
r4b = []
lvat = {20: 'Lv2', 70: 'Lv3', 170: 'Lv4', 320: 'Lv5', 520: 'Lv6', 820: 'Lv7', 1320: 'Lv8', 2000: 'Lv8', 3000: 'Lv8'}
for n in ['20', '70', '170', '320', '520', '820', '1320', '2000', '3000']:
    a = newp['免费竿'][n]; s = newp['跳过动画竿'][n]; N = int(n)
    coins = a['point'] + a['hit'] + a['comp']; sc = s['point'] + s['hit'] + s['comp']
    r4b.append([n, lvat[N], f2(coins, 0), f2(coins/N, 2), usd(coins/N*COIN_USD), f2(a['refund'], 1), f2(a['refund']/N, 3), f2(a['caught'], 1), f2(sc/N, 2)])
a20 = newp['免费竿']['20']; c20 = a20['point'] + a20['hit'] + a20['comp']
a1320 = newp['免费竿']['1320']; c1320 = a1320['point'] + a1320['hit'] + a1320['comp']
tables.append(('t4b', '表4-B 新号前N条（碧海渔场、免费竿、含首次奖励）',
    '从0经验开始逐条钓，300个模拟玩家取平均（种子1000~1299）；首次返饵=新种第一次钓到后在图鉴领取的鱼饵，按「钓到就领」计。鱼币不含鱼竿倍率（现配置×1，首次奖励本来就不吃加成）。',
    h4b, r4b,
    [f'新号前20个鱼饵平均拿{c20:.0f}鱼币（{c20/20:.1f}币/饵≈{usd(c20/20*COIN_USD)}），是满级稳态的约{c20/20/free_t:.0f}倍——几乎全是目标鱼奖励。',
     f'到满级（累计1320条）平均{c1320:,.0f}鱼币、{a1320["refund"]:.0f}个返饵；32种全收齐要约2000~3000条，单渔场返饵上限196个。',
     '跳过动画竿在前期吃亏最大：一批50条最多推进一轮目标，前20条平均鱼币只有免费竿的一半左右。']))

h4c = ['等级（冻结不升级）', '池内种数', 'Point鱼币/饵', '目标+集齐鱼币/饵（免费竿）', '合计（免费竿）', '平均多少饵集齐一轮（免费竿）', '合计（跳过动画竿×50）']
r4c = []
for lvn in range(1, 9):
    a = perlv[f'{lvn}|免费竿']; s = perlv[f'{lvn}|跳过动画竿']
    r4c.append([f'Lv{lvn}（≥{a["exp"]}条）', lvn*4, f2(a['point'], 3), f2(a['hit']+a['comp'], 2), f2(a['point']+a['hit']+a['comp'], 2), f2(a['bait_per_round'], 0), f2(s['point']+s['hit']+s['comp'], 2)])
tables.append(('t4c', '表4-C 为什么前期这么多：按等级拆开（碧海渔场、首次奖励不计）',
    '把等级固定住、每级各钓15万饵。目标鱼只从已解锁的鱼里抽（FishingGameRules.cs:143-146），Lv1只有4种鱼，三种目标几乎钓几竿就集齐。',
    h4c, r4c,
    [f'Lv1每饵≈{sum(perlv["1|免费竿"][k] for k in ("point","hit","comp")):.1f}币，其中目标奖励约{perlv["1|免费竿"]["hit"]+perlv["1|免费竿"]["comp"]:.1f}币；到Lv8只剩约{perlv["8|免费竿"]["hit"]+perlv["8|免费竿"]["comp"]:.1f}币目标奖励——目标鱼价值和等级倒挂。',
     '倒挂原因是目标奖励是固定数（20~160+200），而集齐一轮要的饵数从约10个涨到约160个。']))

# ---------- 表5 鱼饵成本 ----------
USD = {'102': 1.99, '103': 2.99, '105': 4.99, '107': 9.99, '111': 19.99, '112': 29.99, '115': 99.99, '116': 49.99}
P = {r['ID']: r for r in rows('Pack__Pack')}
def content(rid):
    d = defaultdict(int)
    for r in reward(rid):
        d[r['ItemID']] += int(r['MinNum'])
    return d
h5 = ['礼包', '实付', '限购', '鱼饵', '每饵美元成本（实付全算给鱼饵）', '包内钻石', '钻石按500钻=$1可抵', '扣钻后每饵成本', f'返还率：满级免费竿现配置（{free_t:.2f}币/饵）', f'返还率：满级最高竿11-09倍率（{skip_conf:.2f}币/饵）']
r5 = []
packs = [('4903077', '鱼饵补给'), ('4903078', '鱼饵补给'), ('4903079', '鱼饵补给'), ('4903080', '鱼饵补给'), ('4903081', '鱼饵补给'),
         ('4903082', '鱼饵补给'), ('4903083', '鱼饵补给'), ('4903084', '鱼饵补给'), ('4903076', '鱼饵存钱罐'),
         ('4903063', '等级成就'), ('4903064', '等级成就'), ('4903065', '等级成就'), ('4903066', '等级成就'), ('4903067', '等级成就'), ('4903068', '等级成就'), ('4903069', '等级成就'), ('4903070', '等级成就'),
         ('4903086', '鱼竿×5'), ('4903087', '鱼竿×10'), ('4903088', '鱼竿跳过动画'), ('4903089', '一键全购')]
v_free = free_t * COIN_USD; v_best = skip_conf * COIN_USD
for pid, tag in packs:
    p = P[pid]; price = USD[p['Price']]
    if pid == '4903089':
        c = defaultdict(int)
        for x in ('4903086', '4903087', '4903088'):
            for k, v in content(P[x]['Content']).items(): c[k] += v
    else:
        c = content(p['Content'])
    bait = c.get('9201070', 0); gem = c.get('1002', 0)
    per = price / bait; rest = price - gem/500
    if rest > 0.05: rest_s = usd(rest/bait)
    elif rest > -0.05: rest_s = '钻石≈实付，鱼饵等于额外赠送'
    else: rest_s = f'钻石比实付多{usd(-rest,2)}，鱼饵等于额外赠送'
    r5.append([f'{pid} {tag}', usd(price, 2), p['BuyCount'], bait, usd(per), f'{gem:,}', usd(gem/500, 2), rest_s, f'{v_free/per*100:.0f}%', f'{v_best/per*100:.0f}%'])
tables.append(('t5', '表5 一个鱼饵值多少钱（按礼包实付反推）',
    '每饵成本=实付÷包内鱼饵数（不扣钻石、VIP点、召唤海螺、鱼竿、皮肤，是「全算给鱼饵」的上限成本）。返还率=每饵期望鱼币×$0.048÷每饵成本。鱼竿包主要买的是竿，按鱼饵折算只作对照。一键全购=三档内容之和（85饵/37,500钻）。',
    h5, r5,
    [f'8个「鱼饵」补给包每饵都是≈$0.20（4.99~99.99各档同价）；等级成就礼包≈$0.10/饵，存钱罐≈$0.06/饵。按满级免费竿{usd(v_free)}/饵算，鱼币返还率分别约{v_free/0.2*100:.0f}% / {v_free/0.1*100:.0f}% / {v_free/(2.99/50)*100:.0f}%。',
     '所有鱼饵包里的钻石按500钻=$1已经等于或超过实付，鱼饵和鱼币本身是「白送」的部分，返还率是在钻石之外额外送的。',
     '鱼竿包的鱼饵很少（5/20/60个），每饵成本$0.83~$1.00，不能拿来定鱼饵价。']))

# ---------- 批量条数对比 + 逐级拆解 + 福箱对照（11-09 追加） ----------
batch = json.load(open(os.path.join(DATA, 'batch.json'), encoding='utf-8'))
dec = json.load(open(os.path.join(DATA, 'level_decomp.json'), encoding='utf-8'))
GROSS = 0.1996   # 鱼饵毛成本/饵（$4.99/25饵）
LB_RATE = '312.3822%'
hb = ['结算方式', '普通币/饵', '基础奖币/饵', '集齐币/饵', '总币/饵', '单饵期望 USD（$0.048/币）', '毛成本/饵', '主玩法返还率', '平均几饵集齐一轮', '总币/饵 模拟误差（±1标准误）']
def brows(lv):
    out = []
    for nm in ['单条', '×5', '×10', '×20', '×50', '自动逐条']:
        r = batch[f'{lv}|{nm}']; t = r['point'] + r['hit'] + r['comp']; u = t * COIN_USD
        label = nm + ('（每批1条）' if nm == '单条' else '（每条单独结算=连续单条）' if nm == '自动逐条' else f'（每批{r["batch"]}条）')
        if nm == '×20': label += '　※现代码没有这一档'
        out.append([label, f2(r['point'], 3), f2(r['hit'], 3), f2(r['comp'], 3), f2(t, 3), usd(u, 4), usd(GROSS, 4), f'{u/GROSS*100:.1f}%', f2(r['bait_per_round'], 1), f'±{r["se_total"]:.3f}'])
    return out
def btot(lv, nm):
    r = batch[f'{lv}|{nm}']; return r['point'] + r['hit'] + r['comp']
b8 = {nm: btot(8, nm) for nm in ['单条', '×5', '×10', '×20', '×50', '自动逐条']}
b1 = {nm: btot(1, nm) for nm in ['单条', '×5', '×10', '×20', '×50', '自动逐条']}
bintro = ('碧海渔场、等级冻结、首次奖励不计、鱼竿倍率按现配置×1；按当前代码批量规则：一批里同种目标只算1次，集齐后本批剩下的鱼不计入下一轮（FishingGameRules.cs:165-167、Catch.cs:181/224-226）。'
          'Lv1每档120万饵、Lv8每档600万饵（多种子取平均）。毛成本$0.1996=$4.99鱼饵包÷25饵（与表5同）。'
          '※×20 是假设档：现代码手动上限=非自动竿最大条数10、跳过动画上限50（FishingGameRodRules.cs:77-96），要上×20需改竿表/代码。')
tables.append(('t6a', '表6-A 批量条数对比 · Lv1', bintro, hb, brows(1),
    [f'Lv1 批量越大越亏：单条{b1["单条"]:.2f}币/饵 → ×10 {b1["×10"]:.2f} → ×20 {b1["×20"]:.2f} → ×50 {b1["×50"]:.2f}；×20 比×10少{(1-b1["×20"]/b1["×10"])*100:.0f}%，比单条少{(1-b1["×20"]/b1["单条"])*100:.0f}%。',
     '原因：Lv1 平均约10饵就集齐一轮，一批20条里往往能集齐两轮，但代码只给一轮。']))
tables.append(('t6b', '表6-B 批量条数对比 · 满级 Lv8', bintro, hb, brows(8),
    [f'Lv8 差距小但方向一样：单条{b8["单条"]:.3f}、×10 {b8["×10"]:.3f}、×20 {b8["×20"]:.3f}、×50 {b8["×50"]:.3f}币/饵；×20 比×10低约{(1-b8["×20"]/b8["×10"])*100:.1f}%（约{(b8["×10"]-b8["×20"])/((batch["8|×10"]["se_total"]**2+batch["8|×20"]["se_total"]**2)**0.5):.1f}个标准误），比单条低约{(1-b8["×20"]/((b8["单条"]+b8["自动逐条"])/2))*100:.1f}%。',
     '「自动逐条」和「单条」规则上完全等价，两行的差就是模拟误差的量级（约±0.02币/饵）。',
     '结论：×20 不高于×10，也低于单条；Point 部分各档一样，差全在三目标被批量吃掉。']))

lvx = dec['levels']
hd = ['等级', '可钓鱼种数', '品质概率 稀有/史诗/传说/非凡', '普通币/饵', '命中一种目标平均要钓几条', '最难那条目标平均要钓几条', '集齐一轮平均几饵', '每轮奖励（命中+集齐）', '基础奖币/饵', '集齐币/饵', '总币/饵', '单饵期望 USD', '钓鱼返还率（毛成本$0.1996）', '福箱单抽返还率（同口径对照）']
rd = []
for r in lvx:
    lv = r['lv']; ER = r['ER']; EL = r['EL']; hitper = (ER - COMP_CUR) / EL; compper = COMP_CUR / EL
    t = r['point'] + r['tgt']; u = t * COIN_USD
    qp = '/'.join(f'{r["qp"][str(q)]*100:.2f}%' for q in (1, 2, 3, 4))
    rd.append([f'Lv{lv}', r['species'], qp, f2(r['point'], 3), f2(r['inv'], 1), f2(r['maxinv'], 1), f2(EL, 1), f2(ER, 1), f2(hitper, 3), f2(compper, 3), f2(t, 3), usd(u, 4), f'{u/GROSS*100:.1f}%', f'{LB_RATE}（不随进度变）'])
L1, L8 = lvx[0], lvx[-1]; q1, q12 = dec['cf_lv8_only_q1'], dec['cf_lv8_only_q12']
import math
lnT = math.log(L8['EL'] / L1['EL'])
s_dil = math.log(q1['EL'] / L1['EL']) / lnT; s_epic = math.log(q12['EL'] / q1['EL']) / lnT; s_rare = math.log(L8['EL'] / q12['EL']) / lnT
tables.append(('t6c', '表6-C 为什么等级越高 ROI 越低（单条模式逐级，附福箱对照）',
    '解析计算（不是抽样钓鱼）：每级抽20万组目标，按「逐条钓、集齐给定3种」的精确期望公式算每轮饵数，目标币/饵=每轮平均奖励÷每轮平均饵数；与表6-A/B的模拟值误差<1%。福箱列取老虎机文档 数值配置_v1说明.md 第160/169行：黑五福箱同价首档$4.99=20钥匙（$0.2495/把），单抽主池期望$0.779394，返还率312.3822%；第202行写明源码没有按首次/进度改权重，所以是一条平线。注意两边毛成本口径不同（福箱$0.2495/把，钓鱼$0.1996/饵），只比曲线形状，不比高低。',
    hd, rd,
    [f'ROI 下降几乎全来自三目标：每轮奖励从{L1["ER"]:.0f}币只涨到{L8["ER"]:.0f}币（+{(L8["ER"]/L1["ER"]-1)*100:.0f}%），但集齐一轮要的饵从{L1["EL"]:.1f}个涨到{L8["EL"]:.1f}个（×{L8["EL"]/L1["EL"]:.1f}）；普通币反而从2.2涨到3.125，抵消不了。',
     f'集齐变慢拆成两半（按对数贡献）：①鱼种变多把单种概率摊薄（Lv1一条稀有鱼30%，Lv8只剩5.86%）——Lv8若只抽稀有目标也要{q1["EL"]:.1f}饵/轮，占{s_dil*100:.0f}%；②高等级把史诗/传说/非凡这种低概率鱼放进目标——再加史诗到{q12["EL"]:.1f}饵（{s_epic*100:.0f}%），再加传说/非凡到{L8["EL"]:.1f}饵（{s_rare*100:.0f}%）。所以「鱼种多导致稀释」只解释约四成，另外六成是难钓的高品质鱼进了目标池。',
     f'福箱单抽返还率在整个活动里都是{LB_RATE}一条平线；钓鱼从Lv1的{(L1["point"]+L1["tgt"])*COIN_USD/GROSS*100:.0f}%一路掉到Lv8的{(L8["point"]+L8["tgt"])*COIN_USD/GROSS*100:.0f}%，前期严重超发、后期偏紧。']))

# 建议：每级集齐奖 = 目标币/饵 × 每轮饵数
TGT = 2.5
hr = ['等级', '集齐一轮平均几饵（现目标规则）', f'若要每级目标收入都≈{TGT}币/饵：每轮奖励应为', '现在每轮奖励', '倍数（建议÷现在）', '调整后总币/饵', '调整后返还率']
rr = []
for r in lvx:
    need = TGT * r['EL']; t = r['point'] + TGT
    rr.append([f'Lv{r["lv"]}', f2(r['EL'], 1), f'{need:.0f}币', f'{r["ER"]:.0f}币', f'×{need/r["ER"]:.2f}', f2(t, 3), f'{t*COIN_USD/GROSS*100:.1f}%'])
tables.append(('t6d', '表6-D 建议：三目标奖励按等级走，让 ROI 平稳略升',
    f'推荐做法：把三目标的大头（集齐奖）改成按当前等级配一行，数额=目标币/饵×该级每轮平均饵数；单条命中保持小额。下表以每级目标收入≈{TGT}币/饵为例（略高于现在满级2.24）。需要改代码：现代码集齐奖不分等级也不分档位（Catch.cs:182 传-1，FishingGameRules.cs:173-176 取第一行），要改成按等级取行。',
    hr, rr,
    ['推荐「按等级配集齐奖」而不是「目标只从当前等级新解锁的鱼里抽」：新解锁的4条里每级都有当级最难钓的鱼（Lv8新解锁=锤头鲨0.20%、巨型海鳝0.98%、多宝鱼、海胆），会让每轮更长、ROI更低，方向反了。',
     f'辅助手段：目标池去掉传说和非凡鱼（Lv8只抽稀有+史诗时每轮{q12["EL"]:.0f}饵、目标收入{q12["tgt"]:.2f}币/饵），能减少「卡在一条0.2%~1%的鱼上」的挫败，但本身不能消除Lv1的超发，所以只能配合按等级配奖使用。',
     '这样做 Point 部分（2.2→3.125）自然随等级略升，整体返还率就是平稳略升，和福箱的平线形状一致。']))

# ---------- 不符清单 ----------
mismatch = [
 ('鱼竿倍率没落表', '用户11-09确认×5/×10/最高竿 鱼币×1.2/×1.6/×2（判定区35/45/60%、重量下限+3/9/15%）', 'worktree ActvFishingGameRod 四行 ScoreBonusBp/FishCoinBonusBp/BigFishLowerBoundBp 全是0、判定区全是3000', '配置（交98改表）'),
 ('倍率字段填错就无效', '鱼币和积分同源只乘一次', '钓鱼产币只读 ScoreBonusBp（Catch.cs:165）；FishCoinBonusBp 只在已下线的交单里读（OrdersAndCollection.cs:59/104，入口第50/79行直接报错返回），是死字段；鱼竿弹窗 UiFishingRodPkg.cs:121 会同时显示两个字段的+%', '配置+客户端显示'),
 ('首次奖励吃不吃加成', '首次应该不吃加成', '代码不吃：领取只发 FirstRewardID，不读鱼竿（OrdersAndCollection.cs:125-144）。✔与口径一致。但首次奖励是鱼饵不是鱼币，「首次获取多少币」=0币；且要在图鉴手动领，钓到时只记「可领」（Catch.cs:206-211）', '一致（提醒：首次给的是饵）'),
 ('幽蓝深渊拿不到目标鱼奖励', '用户11-06定「只做一个渔场」；三目标应在钓鱼时随机出现', '配置仍是双渔场（ActvFishingGameCfg.GuideGroupIDs 两个都开）；目标只在开局按默认渔场（Lifecycle.cs:41-43）和集齐时按当前渔场（Catch.cs:224-226 → FishingGameRules.cs:145-146）抽，切渔场不重抽（Catch.cs:131-138）。在幽蓝深渊永远集不齐，目标收入=0，界面挂着碧海的三条鱼', '代码（或按单渔场口径关掉第二渔场）'),
 ('目标鱼奖励和等级倒挂', '三目标是「随机性小目标」', f'Lv1每饵≈{perlv["1|免费竿"]["hit"]+perlv["1|免费竿"]["comp"]:.1f}币目标奖励（Point才2.2），Lv8只剩≈{perlv["8|免费竿"]["hit"]+perlv["8|免费竿"]["comp"]:.1f}币；新号前20饵平均≈{c20:.0f}币≈{usd(c20*COIN_USD,2)}（表4-B/4-C）。原因：目标只从已解锁鱼里抽，奖励是固定数', '数值设计（要定）'),
 ('三目标数额与收口稿不一致', '收口稿（正式值_给98，11-09）：命中按本轮档位2/5/10，集齐按档位62/120/240', 'worktree：命中按鱼品质20/40/80/160（Catch.cs:179 传鱼品质），集齐固定200；代码取集齐奖励时不分档位（Catch.cs:182 传-1 → FishingGameRules.cs:173-176 取第一行），按档位给集齐奖要改代码', '配置+代码'),
 ('目标鱼是否重复卖Point、目标奖励是否乘竿倍率', '收口稿：推进目标的那条不再按Point卖；目标奖励也乘竿倍率', '代码：本批所有鱼都按Point给币（Catch.cs:165），目标奖励不乘倍率（Catch.cs:177-182）', '代码（若坚持收口稿口径）'),
 ('买贵竿反而少拿目标奖励', '付费竿应是增益', f'同种鱼一批只算一次、集齐后本批剩余鱼不进新一轮（FishingGameRules.cs:165-167、Catch.cs:181）；现配置倍率×1时，跳过动画竿每饵{skip_cur:.2f}币 < 免费竿{free_t:.2f}币', '数值/代码'),
 ('整批向下取整吃掉小倍率', '×1.2应该多给20%', '公式是整批ΣPoint×倍率后取整（Catch.cs:165）：×5竿如果一次只钓1条稀有鱼，2×1.2=2.4→2，加成为0', '代码（建议按分母保留或四舍五入）'),
 ('兑换商店还没照抄勋章定价', '鱼币=勋章，商店照抄福箱/老虎机', 'ActvExchange 8502 现价：神秘金属×34要1250币（36.8币/个，福箱25勋章/个）、1小时通用加速60币、万能传奇信物300/400币等，未按福箱1357的15档1:1', '配置（本表$0.048/币是照抄后的目标锚）'),
 ('图鉴里程碑没按新方案落表', '11-06/09：单渔场图鉴10档（纪念卡+信物）', 'worktree 里程碑仍是双渔场各5档（4/8/16/24/32种 → 深海自选箱/万能传奇信物）', '配置'),
 ('首次返饵有两份配置', '—', 'Fish.ActivationBaitCount 代码不读，真正发的是 FirstRewardID；现在两边数相同，只改前者不生效', '提醒'),
]
checked_ok = ['Point与品质没有倒挂：稀有2 < 史诗4 < 传说10 < 非凡50。',
              '每级掉落池概率合计都等于100%：池权重合计100/200/275/350/405/460/486/512，代码按权重归一（FishingGameRules.cs:186-204）。',
              '两个渔场掉落结构完全对称，同位置鱼的权重相同。']

# ---------- 代码出处 ----------
code_refs = [
 ('钓到鱼给多少鱼币', 'Catch.cs:165-167', '本批ΣPoint×(10000+ScoreBonusBp)÷10000（long 整除，整批取整），同额计入排行 totalScore（Catch.cs:219）、入背包（Catch.cs:220-221）'),
 ('鱼本身也进背包', 'Catch.cs:204-205', '每条鱼按 ItemID 入包1个；活动结束 ItemRecycle 每条换15分钟训练加速×1（ActvOnline 10072106），本表不计这部分'),
 ('一条鱼扣几个饵', 'Catch.cs:203', '扣 catches.Count 个，即1条=1饵'),
 ('抽哪条鱼', 'FishingGameRules.cs:44-66', '每条独立按当前等级掉落池权重抽；用召唤海螺指定的鱼只替换本批第1条（56-58行）'),
 ('等级', 'FishingGameRules.cs:27-29、Catch.cs:239', '经验=累计钓到条数，两个渔场共用；等级决定掉落池'),
 ('首次钓到', 'Catch.cs:197-211、Items.cs:30-49', '只登记「可领」，不发东西'),
 ('首次奖励领取', 'OrdersAndCollection.cs:125-144', '发 FirstRewardID×1，不读鱼竿 ⇒ 不吃加成'),
 ('图鉴里程碑', 'OrdersAndCollection.cs:147-171', '按本渔场已收集种数领 RewardID'),
 ('目标命中', 'Catch.cs:177-179、FishingGameRules.cs:165-167', '本批新命中的目标（同种一批一次），按鱼品质取 TARGET_HIT_REWARD'),
 ('集齐', 'Catch.cs:181-182、224-226', '本批有新命中且三种都齐 → 发 TARGET_COMPLETE_REWARD（不分档）→ 模式1立即重抽'),
 ('目标鱼计排行', 'Catch.cs:168、174', 'TARGET_SCORE=1 时目标/集齐的鱼币也计排行'),
 ('抽目标', 'FishingGameRules.cs:134-162、Lifecycle.cs:41-43、72-73', '两层权重：档位100/50/10 → 按档位的品质权重抽3种不重复；只从当前渔场已解锁鱼里抽'),
 ('鱼竿判定', 'FishingGameRodRules.cs:32-54、77-96；Catch.cs:46-48', '取链式礼包已买最高档；手动≤min(竿条数,10)；跳过动画只限自动竿'),
 ('交单（已下线）', 'OrdersAndCollection.cs:44-122', '入口直接回「活动未开启」，FishCoinBonusBp 只在这里被读'),
]

# ---------- 口径 ----------
anchor = [
 ('鱼币美元锚（主口径）', '1鱼币 = 1勋章 = 24钻 = $0.048', '老虎机文档 数值配置_v1说明.md 第34行「600÷25＝24钻/勋章」（福箱135710/老虎机3791010：神秘金属×1=25勋章，钻店30023=600钻/个）；第128行「共同兑换标尺$0.048/枚」；500钻=$1（第22行 351.65368钻=$0.703307）。文档自注：这是设计横比标尺，受整数和限购约束，不是无限可兑现金额'),
 ('保底参考（不作主口径）', '1鱼币 → 1分钟通用加速 = 13.33钻 ≈ $0.0267', '同文档第385行「全勋章换分钟」保底路线。旧钓鱼收口稿用的「60币=1小时加速=$1.60」也等于这个数，所以旧稿的单币价值比本表低约44%'),
 ('钻石', '500钻 = $1', '同上，只用于表5「钻石可抵」一列'),
]

# ---------- 渲染 ----------
def md_table(h, rs):
    out = ['|' + '|'.join(h) + '|', '|' + '|'.join(['---'] * len(h)) + '|']
    for r in rs:
        out.append('|' + '|'.join(str(x).replace('|', '／') for x in r) + '|')
    return '\n'.join(out)

md = []
md.append('# 钓鱼大师（3749）基础收益表 · 2026-11-09')
md.append('')
md.append('> 回答四个问题：**一条鱼多少币、首次给多少、不同品质多少、带加成多少**。数据只读 worktree `' + WT + '`（分支 feature/fishing-opt-df-20261105，HEAD ' + COMMIT + '；该 worktree 正处于他人未完成的合并中，已核钓鱼相关表/代码与 HEAD 一致）。没有改任何 tsv、代码或 git 状态。')
md.append('')
md.append('## 一句话结论')
md.append('')
md.append(f'- **一条鱼 = 它的 Point 个鱼币**（稀有2/史诗4/传说10/非凡50），现配置所有鱼竿都是×1。满级期望 {ep8:.3f} 币/条。')
md.append('- **首次钓到 = 0 鱼币**，给鱼饵（3/5/10/20个，图鉴手动领），**不吃鱼竿加成**（代码事实，符合用户口径）。')
md.append(f'- **加上三目标**：满级免费竿每个鱼饵 ≈ {free_t:.2f} 币 ≈ {usd(free_t*COIN_USD)}；新号前20饵 ≈ {c20/20:.1f} 币/饵（目标奖励在低等级严重偏高）。')
md.append(f'- **带加成**：现配置没有加成；用户11-09确认的×1.2/×1.6/×2还没写进表，写进后最高竿满级 ≈ {skip_conf:.2f} 币/饵 ≈ {usd(skip_conf*COIN_USD)}。')
md.append('- 美元锚：**1鱼币 = 1勋章 = $0.048**（老虎机/福箱共用24钻勋章标尺）。')
md.append('')
md.append('## 美元口径')
md.append('')
md.append(md_table(['口径', '数值', '出处'], anchor))
md.append('')
for tid, title, intro, h, rs, concl in tables:
    md.append('## ' + title)
    md.append('')
    md.append(intro)
    md.append('')
    md.append(md_table(h, rs))
    md.append('')
    md.append('**白话结论**')
    md.append('')
    for c in concl:
        md.append('- ' + c)
    md.append('')
md.append('## 配置/代码与用户口径不符的地方')
md.append('')
md.append(md_table(['#', '问题', '用户/收口口径', '现在的配置/代码（出处）', '归谁改'], [[i+1, *m] for i, m in enumerate(mismatch)]))
md.append('')
md.append('核过、没问题的：')
md.append('')
for c in checked_ok:
    md.append('- ' + c)
md.append('')
md.append('## 代码出处（路径前缀 `server\\GameServer.Hotfix\\PlayerMeta\\Activity\\FishingGame\\`；FishingGameRodRules.cs 在 `client\\Assets\\Scripts\\CSSharedHotfix\\Common\\Utils\\`）')
md.append('')
md.append(md_table(['结论', '位置', '代码怎么算'], code_refs))
md.append('')
md.append('## 怎么复算 / 未核项')
md.append('')
md.append('- 复算：`tools\\` 下 `run_steady.py`（表4-A）、`run_new.py`（表4-B）、`run_lv.py`（表4-C）、`build.py`（出本文件和HTML）；`tools\\tsv.py` 里改 `T=` 指向别的 worktree 即可。模拟结果在 `data\\*.json`。')
md.append('- 模拟假设：小游戏100%成功（代码没有失败扣饵的路径，失败只能重来或登出清预览，Lifecycle.cs:85-106）；不用召唤海螺；不计每日排行/总排行奖励、战令、每日补给、存钱罐。')
md.append('- **未核**：深海自选箱、召唤海螺、VIP点、15分钟训练加速（活动结束鱼回收）的美元价值；本表的鱼币价值不含这些。万能传奇信物按老虎机文档第533行官方面值5000钻=$10，仅供参考。')
md.append('- 新号表按「只在碧海渔场钓」算；在幽蓝深渊钓的新号只有 Point 和首次返饵，没有目标奖励（不符#4）。')
md.append('')
md.append('## 产物')
md.append('')
md.append('- `README.md`（本文件）· `钓鱼基础收益表_单文件.html`（同源单文件，可转发）· `tools\\` 复算脚本 · `data\\` 模拟结果')
md_text = '\n'.join(md) + '\n'

# HTML
CSS = """*{box-sizing:border-box}html{color-scheme:light}body{margin:0;color:#172b3c;background:#f5f1e8;font:15px/1.8 "Microsoft YaHei","PingFang SC",sans-serif}
header{background:#172b3c;color:#fff9ed;border-bottom:6px solid #bd944e;padding:40px max(18px,calc((100vw - 1380px)/2)) 30px}
.eyebrow{color:#e2bf83;font:13px Georgia,serif;letter-spacing:3px}h1{font:500 clamp(26px,4vw,44px)/1.3 "Noto Serif SC","SimSun",serif;margin:12px 0}
header p{color:#d6dfe3;max-width:1000px;margin:6px 0}.content{max-width:1424px;margin:auto;padding:0 16px 44px}
nav{position:sticky;top:0;z-index:5;background:#f5f1e8ee;display:flex;flex-wrap:wrap;gap:4px;padding:12px 0;border-bottom:1px solid #d7cdbd}
nav a{padding:6px 12px;color:#365164;text-decoration:none;border-radius:2px}nav a:hover{background:#172b3c;color:#fff9ed}
section{background:#fffdf8;margin-top:22px;padding:24px 28px;border:1px solid #e0d5c2}
h2{margin:0 0 16px;font:500 24px "Noto Serif SC","SimSun",serif;color:#182d3e;border-bottom:1px solid #d7cdbd;padding-bottom:14px}
p{max-width:1260px;overflow-wrap:anywhere}strong{color:#8b3b20}.intro{color:#4a5a66;font-size:13px}
.table-wrap{max-width:100%;overflow:auto;margin:14px 0;border:1px solid #ddd3c4}table{border-collapse:collapse;width:100%;min-width:760px;font-size:13px;line-height:1.6}
th{background:#e9e3d6;color:#263c4d;text-align:left;font-weight:600;padding:10px;vertical-align:top;position:sticky;top:0}td{padding:9px 10px;border-top:1px solid #e5ddcf;vertical-align:top;max-width:380px;overflow-wrap:anywhere}
tr:nth-child(even) td{background:#f8f5ee}.concl{background:#172b3c;color:#fff9ed;padding:14px 20px;margin-top:12px}.concl li{margin:4px 0}.concl b{color:#e2bf83}
.key{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin:16px 0}.key>div{background:#fffdf8;border:1px solid #e0d5c2;border-left:5px solid #bd944e;padding:12px 16px}
.key .n{font:600 26px Georgia,serif;color:#8b3b20}.key .l{font-size:13px;color:#4a5a66}
.bad td:first-child{font-weight:600;color:#752d2b}footer{padding:24px 0;color:#6a716d;font-size:12px}code{font-family:Consolas,monospace;font-size:12px;overflow-wrap:anywhere}
@media(max-width:640px){header{padding:24px 16px}section{padding:18px 14px}h2{font-size:20px}table{min-width:680px}}
@media print{nav{display:none}header{background:#fff;color:#172b3c}header p{color:#172b3c}.concl{background:#fff;color:#172b3c;border:1px solid #172b3c}}"""
E = html.escape
def h_table(h, rs, cls=''):
    s = [f'<div class="table-wrap"><table class="{cls}"><thead><tr>' + ''.join(f'<th>{E(str(x))}</th>' for x in h) + '</tr></thead><tbody>']
    for r in rs:
        s.append('<tr>' + ''.join(f'<td>{E(str(x))}</td>' for x in r) + '</tr>')
    s.append('</tbody></table></div>')
    return ''.join(s)
H = ['<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼基础收益表</title><style>' + CSS + '</style></head><body>']
H.append('<header><div class="eyebrow">X3 · 钓鱼大师 3749 · 数值地基</div><h1>一条鱼到底给多少鱼币</h1>')
H.append(f'<p>只读 worktree <code>{E(WT)}</code>（feature/fishing-opt-df-20261105 @ {COMMIT}）。收益怎么算一律以服务端代码为准，每条结论标了文件和行号。没有改任何配置、代码和 git 状态。</p>')
H.append('<p>美元锚：<b>1鱼币 = 1勋章 = 24钻 = $0.048</b>（老虎机/福箱共用勋章标尺；500钻=$1）。</p></header><div class="content">')
nav = [('key', '结论'), ('anchor', '美元口径')] + [(t[0], t[1].split(' ')[0]) for t in tables] + [('bad', '不符口径'), ('code', '代码出处'), ('note', '未核/复算')]
H.append('<nav>' + ''.join(f'<a href="#{a}">{E(b)}</a>' for a, b in nav) + '</nav>')
H.append('<section id="key"><h2>四个问题的答案</h2><div class="key">')
for n, l in [(f'= Point', '一条鱼普通钓到给多少币：稀有2 / 史诗4 / 传说10 / 非凡50（现配置所有竿×1）'),
             ('0 币', '首次钓到给多少币：不给币，给鱼饵3/5/10/20个（图鉴手动领），不吃鱼竿加成'),
             (f'{ep8:.3f} 币', '满级钓一条鱼的期望 Point（70%是稀有鱼）'),
             (f'{free_t:.2f} 币 ≈ {usd(free_t*COIN_USD)}', '满级·免费竿·含三目标：一个鱼饵的期望'),
             (f'{c20/20:.1f} 币/饵', '新号前20饵（几乎全是目标奖励，低等级倒挂）'),
             (f'{skip_conf:.2f} 币/饵', '用户11-09确认的竿倍率落表后：满级最高竿（现在未落表，现值×1）')]:
    H.append(f'<div><div class="n">{E(n)}</div><div class="l">{E(l)}</div></div>')
H.append('</div></section>')
H.append('<section id="anchor"><h2>美元口径</h2>' + h_table(['口径', '数值', '出处'], anchor) + '</section>')
for tid, title, intro, h, rs, concl in tables:
    H.append(f'<section id="{tid}"><h2>{E(title)}</h2><p class="intro">{E(intro)}</p>' + h_table(h, rs))
    H.append('<div class="concl"><b>白话结论</b><ul>' + ''.join(f'<li>{E(c)}</li>' for c in concl) + '</ul></div></section>')
H.append('<section id="bad"><h2>配置/代码与用户口径不符的地方</h2>' + h_table(['#', '问题', '用户/收口口径', '现在的配置/代码（出处）', '归谁改'], [[i+1, *m] for i, m in enumerate(mismatch)], 'bad'))
H.append('<p><b>核过、没问题的：</b></p><ul>' + ''.join(f'<li>{E(c)}</li>' for c in checked_ok) + '</ul></section>')
H.append('<section id="code"><h2>代码出处</h2><p class="intro">路径前缀 server\\GameServer.Hotfix\\PlayerMeta\\Activity\\FishingGame\\；FishingGameRodRules.cs 在 client\\Assets\\Scripts\\CSSharedHotfix\\Common\\Utils\\。</p>' + h_table(['结论', '位置', '代码怎么算'], code_refs) + '</section>')
notes = [l[2:] for l in md_text.split('\n') if l.startswith('- ') and ('复算' in l or '模拟假设' in l or '未核' in l or '新号表按' in l)]
H.append('<section id="note"><h2>未核项 / 怎么复算</h2><ul>' + ''.join(f'<li>{E(n)}</li>' for n in notes) + '</ul></section>')
H.append('<footer>生成：基础收益表_20261109\\tools\\build.py · 数据：worktree tsv + data\\*.json 模拟结果 · 2026-11-09</footer></div></body></html>')
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'README.md'), 'w', encoding='utf-8').write(md_text)
open(os.path.join(OUT, '钓鱼基础收益表_单文件.html'), 'w', encoding='utf-8').write(''.join(H))
print('ok', len(md_text))
