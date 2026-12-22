# 一期落表值清单（NB5a-一期档）+ 二期增量 → 一期落表值_20261201.md
# 旧值逐行读配置分支 feature/monster-monopoly-config-m4@4d8e811054d（git show，只读）；新值来自 nb5p1.json（一期）/ nb5.json（二期）
import json, subprocess, csv, io, sys
sys.stdout.reconfigure(encoding='utf-8')
C = '4d8e811054d'; REPO = 'C:/x3-project'


def load(n):
    raw = subprocess.run(['git', '-C', REPO, 'show', f'{C}:gdconfig/tsv/{n}.tsv'], capture_output=True).stdout.decode('utf-8', 'replace')
    R = list(csv.reader(io.StringIO(raw), delimiter='\t'))
    hi = max(i for i, r in enumerate(R[:8]) if r and r[0] == 'ID')
    H = R[hi]; rows = {}
    for ln, r in enumerate(R[hi + 1:], hi + 2):
        if r and r[0].strip() and r[0] != '1': rows[r[0]] = (ln, dict(zip(H, r + [''] * (len(H) - len(r)))))
    return rows


SQ = load('ActvMonsterMonopolySquare__ActvMonsterMonopolySquare')
MO = load('ActvMonsterMonopolyMonster__ActvMonsterMonopolyMonster')
OR = load('ActvMonsterMonopolyOtherReward__ActvMonsterMonopolyOtherReward')
RW = load('Reward__Reward')
P1 = json.load(open('nb5p1.json', encoding='utf-8')); P1a = P1['P1']
N5 = json.load(open('nb5.json', encoding='utf-8')); N5a = N5['NB5a']
out = []; W = out.append
def row(t, rid, f, old, new, note=''):
    ln = ''
    for tab in (SQ, MO, OR, RW):
        if rid in tab: ln = f"（第 {tab[rid][0]} 行）"; break
    esc = lambda x: str(x).replace("|", chr(92) + "|")
    W(f"|{t}|{rid}{ln}|{f}|{esc(old)}|**{esc(new)}**|{note}|")

# ---------- 格子映射（一期 / 二期同一套 ID，16 行全改） ----------
# 新身份：(SquareType, Variant, 说明)；类型 0起点 2冰 3火 4武 5回血；Variant 1 = 高级格（一期新约定，要配代码第 1、2 / 11、12 项）
MAP = {'5101001': (0, 0, '起点'), '5101002': (2, 0, '普通冰（原魔法骰）'), '5101003': (2, 0, '普通冰'), '5101004': (2, 1, '**大冰**'),
       '5101005': (3, 0, '普通火'), '5101006': (3, 1, '**大火**'), '5101007': (4, 1, '**高级武器**（原重武器）'), '5101008': (4, 0, '普通武器（原轻武器）'),
       '5101009': (5, 0, '回血（原大回血）'), '5101010': (5, 0, '回血（原小回血）'), '5101011': (2, 0, '普通冰（原小回血）'), '5101012': (3, 0, '普通火（原特殊回血）'),
       '5101013': (3, 0, '普通火（原升级·冰火）'), '5101014': (4, 0, '普通武器（原升级·武器）'), '5101015': (4, 0, '普通武器（原升级·回血）'), '5101016': (4, 0, '普通武器（原升级·回血）')}


def sq_new(phase):
    if phase == 1: atk, adv, rec, ml, wl = '8', '24', '7', '1', '100'
    else: atk, adv, rec, ml, wl = '4|8|12', '12|24|36', '6|12|18', '3', '100|100|100'
    res = {}
    for sid, (t, v, nm) in MAP.items():
        d = dict(SquareType=str(t), MaxLevel='1' if t == 0 else ml, WeightLevel='100' if t == 0 else wl, AttackValues='', IgnoreResistance='0',
                 RecoverValues='', HealthMaxValues='', UpgradeTargetTypes='', UpgradeValues='', Variant=str(v))
        if t == 0: d['AttackValues'] = '6'
        elif t in (2, 3, 4): d['AttackValues'] = adv if v == 1 else atk
        elif t == 5: d['RecoverValues'] = rec
        res[sid] = (d, nm)
    return res


FIELDS = ['SquareType', 'MaxLevel', 'WeightLevel', 'AttackValues', 'IgnoreResistance', 'RecoverValues', 'HealthMaxValues', 'UpgradeTargetTypes', 'UpgradeValues', 'Variant']
HPM1 = {int(k): v for k, v in P1['hp_mult'].items()}; HPM2 = {int(k): v for k, v in N5['hp_mult'].items()}
POOL08 = [('165905', 2, 2042), ('55100', 2, 1837), ('11002', 2, 1225), ('11003', 2, 959), ('19003', 1, 694), ('11004', 1, 513), ('55101', 1, 490), ('1002', 1272, 241)]
pool_new = [w for _, _, w in P1a['pool'][:8]]; filler = P1a['pool'][8][2]; POOL_F = P1a['pool'][0][2] / POOL08[0][2]
kill1 = round(P1a['kill_p'] * 10000); kill2 = round(N5a['kill_p'] * 10000)
T1 = P1['T_new']; T2 = N5['T_new']

W('# 异族大富翁 · 一期落表值（NB5a-一期档）｜2026-12-01')
W('')
W('> 用户 12-01：「直接开干」，推荐项全部采用：NB5a、7 档伤害奖保留、死亡和复活保留、⑧ = ×0.8；开发拆两期，**一期不做踩格升级**，二期再加。')
W(f'> 旧值逐行对照配置分支 `feature/monster-monopoly-config-m4@{C}`（只读，没改）。新值来自真引擎模拟（`nb5p1_final.py` → `nb5p1.json`；二期 `nb5_final.py` → `nb5.json`）。行号是该提交 tsv 里的物理行。')
W('> 两期活动（51001 / 51002）共用同一套 16 个格子；Boss 一期 5111001~020、二期 5112001~020；伤害档组一期 5101、二期 5102。')
W('')
W('## 0. 一期模拟结果（落表后应该看到的）')
W('')
W('|指标|×0.8 现状|一期档|')
W('|---|---|---|')
L = json.load(open('light.json', encoding='utf-8')); X = {r['key']: r for r in L['paths']['x08']}
for k in ['free', 'small', 'midgen', 'midopt', 'big', 'whale']:
    r = P1a['paths'][k]; x = X[k]
    W(f"|{x['name']}|" + (f"${x['value_usd']:,.0f}" if x['roi'] is None else f"{x['roi']:.2f}×") + "|" + (f"${r['value_usd']:,.0f}" if r['roi'] is None else f"{r['roi']:.2f}×") + f"（{r['vs_x08'] * 100:+.1f}%）|")
SC = json.load(open('schemes.json', encoding='utf-8'))['x08_pace']
W(f"|每 800 骰击杀 / 复活|{SC['kills805']:.0f} / {SC['recov805']:.0f}|{P1a['kills_per_ext'] * 800:.0f} / {P1a['recov_per_ext'] * 800:.0f}|")
def lvr(bl, lv): xs = [b['Rolls'] for b in bl[9:30] if b['Idx'] % 3 == lv - 1]; return sum(xs) / len(xs)
W(f"|一阶 / 二阶 / 三阶 Boss 击杀所需投骰（常驻循环）|{lvr(N5['old_boss'], 1):.1f} / {lvr(N5['old_boss'], 2):.1f} / {lvr(N5['old_boss'], 3):.1f}|{lvr(P1a['boss'], 1):.1f} / {lvr(P1a['boss'], 2):.1f} / {lvr(P1a['boss'], 3):.1f}|")
W(f"|7 档中位到达外部骰|{' / '.join(map(str, P1['x08_reach']))}|{' / '.join(map(str, P1a['reach']))}|")
W('')
W(f"- **一期格子固定 1 级**，数值取 NB5 的 Lv2（普通攻击 8、高级 24、回血 7）：这样一期的伤害水平接近二期的平均等级，二期加升级时 Boss 血量和门槛只需小调。回血用 7（不是 12），因为没有升级时 12 会让死亡减半（模拟：回血 12 时每 800 骰只死 14 次）。")
W(f"- **Boss 血量分阶**（一阶 ×{HPM1[1]} / 二阶 ×{HPM1[2]} / 三阶 ×{HPM1[3]}）：不升级时格子伤害固定，三阶 Boss 血多会卡；分阶后三阶只比一阶多花约 {(lvr(P1a['boss'], 3) / lvr(P1a['boss'], 1) - 1) * 100:.0f}% 投骰（旧结构多 46%），是缓升而不是卡死。")
W(f"- **复活**每 800 骰 {P1a['recov_per_ext'] * 800:.0f} 次，比 ×0.8 现状（{SC['recov805']:.0f}）略少，玩家死得少一点；想完全对齐可以把回血 7 → 6（模拟里死亡会到 30 左右）。")
W(f"- **投骰池只挪 30%**（×0.8 档权重 × 0.7），击杀信物 18.73% → {kill1 / 100:.2f}%。挪一半（同二期）时免费 +2.8%、小额 +2.4%，超出 ±2%，因为一期击杀的价值更靠前。")
W('- 模拟里复活奖励按方案删掉了；配置这边一期先不删（见第 4 节），价值多约 0.5%，仍在 ±2% 内。')
W('')
W('## 1. 落表前提（不改代码会读表失败）')
W('')
W('- `MonsterMonopolyConfigReader.cs:256-271` `ValidateBoard`：现在写死 1/1/2/2/2/3/1/4 构成、重 / 轻武器各 1、大 / 小回血、四个升级格组合。一期构成（起点 1、冰 4、火 4、武器 5、回血 2）会被拒。')
W('- `MonsterMonopolyConfigReader.cs:140-164` `Square()`：Variant 现在只对武器 / 回血有意义。一期约定 **Variant=1 = 高级格**（冰 / 火 / 武器都用），回血 Variant=0。')
W('- 客户端 `UIActvMonsterMonopoly.cs:508` `TileSpriteIndex`、`UIActvMonsterMonopoly.Visuals.cs:103`：冰 / 火 Variant=1 要显示高级格皮（美需 M41）。')
W('- 以上都是开发分支 `f49deb2f004` 的行号。')
W('')
W('## 2. 格子 `ActvMonsterMonopolySquare`（16 行，只列有变化的字段）')
W('')
W('|表|行 ID|字段|旧值|新值|说明|')
W('|---|---|---|---|---|---|')
new1 = sq_new(1)
for sid, (d, nm) in new1.items():
    ln, old = SQ[sid]
    for f in FIELDS:
        if (old.get(f, '') or '') != d[f]: row('Square', sid, f, old.get(f, '') or '（空）', d[f] or '（空）', nm)
W('')
W('## 3. Boss `ActvMonsterMonopolyMonster`（两期 40 行）')
W('')
W('**所有 40 行统一改**：')
W('')
W('|表|行 ID|字段|旧值|新值|说明|')
W('|---|---|---|---|---|---|')
W("|Monster|5111001~5111020、5112001~5112020|SkillIDs|5101\\|5102\\|5103|**5101**|只留重击；删回血（5102）、封格（5103）|")
W("|Monster|同上|SkillWeights|500\\|300\\|200|**1000**||")
W("|Monster|同上|SkillCD|6|**12**|重击期望伤害和原来一样|")
W("|Monster|同上|ResistanceIDs|（各行不同）|**（空）**|删属性抗性；读表允许空（`MonsterMonopolyConfigReader.cs:201` 是遍历）|")
W('')
W(f'**血量（Health）**：一阶 ×{HPM1[1]}、二阶 ×{HPM1[2]}、三阶 ×{HPM1[3]}，四舍五入：')
W('')
W('|表|行 ID|字段|旧值|新值|说明|')
W('|---|---|---|---|---|---|')
for mid in sorted(MO):
    ln, m = MO[mid]; lv = int(m['Level']); new = int(round(int(m['Health']) * HPM1[lv]))
    row('Monster', mid, 'Health', m['Health'], new, f'{lv} 阶')
W('')
W('## 4. 奖励 `Reward`')
W('')
W('|表|行 ID|字段|旧值|新值|说明|')
W('|---|---|---|---|---|---|')
for i, ((iid, q, w08), nw) in enumerate(zip(POOL08, pool_new), 1):
    rid = f'{51000000 + i}'; ln, r = RW[rid]
    row('Reward', rid, 'DropPara（权重）', r['DropPara'], nw, f'攻击奖励池 5100001：{iid} ×{r["MinNum"]}，= ×0.8 档 {w08} × {POOL_F:.1f}')
W(f"|Reward|**51000070（新增）**|RewardID / ItemID / MinNum / DropType / DropPara|—|**5100001 / 1202 / 5 / 2 / {filler}**|代币 ×5 补位，权重合计回到 10000；落表前四分支查重|")
stage_rows = ['51000009', '51000010', '51000011', '51000012', '51000013', '51000014', '51000015', '51000016', '51000018', '51000020', '51000022']
for rid in stage_rows:
    ln, r = RW[rid]; row('Reward', rid, 'MinNum', r['MinNum'], int(int(r['MinNum']) * 0.8), '阶段奖励代币 ×0.8')
for rid in ['51000027', '51000032', '51000037']:
    ln, r = RW[rid]; row('Reward', rid, 'DropPara（万分比）', r['DropPara'], kill1, f'击杀奖励信物 52003：{int(r["DropPara"]) / 100:.2f}% → {kill1 / 100:.2f}%（投骰池让出的价值并到这里）')
for rid in ['51000038', '51000039', '51000040']:
    ln, r = RW[rid]; row('Reward', rid, 'MinNum', r['MinNum'], int(int(r['MinNum']) * 0.8), '复活奖励代币 ×0.8（一期先保留，见下）')
W("|Recover|5101 / 5102 / 5103|—|—|**一期不删**|复活奖励按方案应删，但读表要求 `RecoverDropGroupID > 0` 且至少一行（`MonsterMonopolyConfigReader.cs:123-125`），要先改代码；不删时价值多约 0.5%，仍在 ±2% 内。代码放开后把 Cfg.RecoverDropGroupID 改 0 即可|")
W('')
W('## 5. 伤害档（5 → 7 档；门槛按一期伤害重定）')
W('')
W('|表|行 ID|字段|旧值|新值|说明|')
W('|---|---|---|---|---|---|')
tier_rows = [('5101', 0), ('5102', 1), ('5103', 2), ('5104', 3), ('5105', 5)]
for oid, ti in tier_rows:
    ln, r = OR[oid]; row('OtherReward', oid, 'NeedDamage', r['NeedDamage'], T1[ti], f'一期第 {ti + 1} 档')
for oid, ti in [('5106', 0), ('5107', 1), ('5108', 2), ('5109', 3), ('5110', 5)]:
    ln, r = OR[oid]; row('OtherReward', oid, 'NeedDamage', r['NeedDamage'], T1[ti], f'二期第 {ti + 1} 档')
W(f"|OtherReward|**5111（新增）**|ID / Group / NeedDamage / RewardID|—|**5111 / 5101 / {T1[4]} / 5100056**|一期第 5 档|")
W(f"|OtherReward|**5112（新增）**|同上|—|**5112 / 5101 / {T1[6]} / 5100057**|一期第 7 档|")
W(f"|OtherReward|**5113（新增）**|同上|—|**5113 / 5102 / {T1[4]} / 5100066**|二期第 5 档|")
W(f"|OtherReward|**5114（新增）**|同上|—|**5114 / 5102 / {T1[6]} / 5100067**|二期第 7 档|")
for rid, new, note in [('51000041', 3, '第 1 档信物'), ('51000042', 5, '第 2 档信物'), ('51000043', 3, '第 3 档信物'), ('51000045', 8, '第 4 档信物'),
                       ('51000049', 3, '二期第 1 档'), ('51000050', 5, '二期第 2 档'), ('51000051', 3, '二期第 3 档'), ('51000053', 8, '二期第 4 档')]:
    ln, r = RW[rid]; row('Reward', rid, 'MinNum', r['MinNum'], new, note + '（×0.8）')
for rid, oldrid, newrid in [('51000047', '5100055', '5100056'), ('51000055', '5100065', '5100066')]:
    ln, r = RW[rid]; row('Reward', rid, 'RewardID / MinNum', f"{r['RewardID']} / {r['MinNum']}", f"{newrid} / 5", '6 信物挪到第 5 档并 ×0.8')
for rid in ['51000048', '51000056']:
    ln, r = RW[rid]; row('Reward', rid, 'MinNum', r['MinNum'], 2, '第 6 档只给 2 张卡')
W("|Reward|**51000066（新增）**|RewardID / ItemID / MinNum / DropType / DropPara|—|**5100056 / 180097 / 2 / 1 / 10000**|一期第 5 档卡|")
W("|Reward|**51000067（新增）**|同上|—|**5100057 / 52003 / 8 / 1 / 10000**|一期第 7 档信物（10 × 0.8）|")
W("|Reward|**51000068（新增）**|同上|—|**5100066 / 180098 / 2 / 1 / 10000**|二期第 5 档卡|")
W("|Reward|**51000069（新增）**|同上|—|**5100067 / 52003 / 8 / 1 / 10000**|二期第 7 档信物|")
W('')
W('## 6. 不动的')
W('')
W('- `ActvMonsterMonopolyCfg` 51001 / 51002：SquareIDs 用的还是这 16 个 ID，不用改。`MagicIDs` 读表要求非空（`MonsterMonopolyConfigReader.cs:115`），保留；棋盘上已经没有魔法骰格，不会触发。')
W('- `ActvMonsterMonopolySkill` 5102 / 5103、`ActvMonsterMonopolyResistance` 5101~5103、`ActvMonsterMonopolyMagic`：不再被引用，可以留着。')
W('- 击杀返骰（Reward 51000024~026、028~031、033~036）、阶段奖第 4 段指定骰（51000017 / 019 / 021 / 023）、存钱罐、集市、礼包：不动。')
W('- 新增 ID（51000066~070、OtherReward 5111~5114）落表前在 dev / dev_festival / df / qa 四条分支查重。')
W('')
W('## 7. 二期增量（加踩格升级时再落）')
W('')
W('|表|行 ID|字段|一期值|二期值|说明|')
W('|---|---|---|---|---|---|')
W("|Square|攻击格 15 行（除起点）|MaxLevel / WeightLevel|1 / 100|**3 / 100\\|100\\|100**||")
W("|Square|普通攻击格（Variant 0）|AttackValues|8|**4\\|8\\|12**||")
W("|Square|高级格 5101004 / 006 / 007（Variant 1）|AttackValues|24|**12\\|24\\|36**||")
W("|Square|回血 5101009 / 010|RecoverValues|7|**6\\|12\\|18**|回血格也升级|")
W("|ActvMonsterMonopolyCfg|51001 / 51002|**LevelUpHits（新列）**|—|**3\\|3**|同类格子共用计数，每级踩满 3 次升 1 级，上限 3，打完三阶 Boss 开新盘清零；要配代码第 3~5 项|")
W(f"|Monster|40 行|Health|一期分阶值|**原值 × {HPM2[1]}**（三阶统一）|升级让三阶时格子更强，不用再分阶|")
W(f"|OtherReward|5101~5105、5111、5112（及二期 5106~5110、5113、5114）|NeedDamage|{' / '.join(map(str, T1))}|**{' / '.join(map(str, T2))}**||")
W(f"|Reward|51000027 / 032 / 037|DropPara|{kill1}|**{kill2}**|击杀信物 {kill2 / 100:.2f}%|")
W(f"|Reward|51000001~008 / 51000070|DropPara（权重）|{' / '.join(map(str, pool_new))} / {filler}|**{' / '.join(str(w) for _, _, w in N5a['pool'][:8])} / {N5a['pool'][8][2]}**|攻击奖励池再挪一半到击杀信物（×0.8 档 × 0.5）|")
W('')
W(f"二期模拟（NB5a）：六条路径 vs ×0.8 在 {min(N5a['paths'][k]['vs_x08'] for k in N5a['paths']) * 100:+.1f}% ~ {max(N5a['paths'][k]['vs_x08'] for k in N5a['paths']) * 100:+.1f}%，每 800 骰击杀 / 复活 {N5a['kills_per_ext'] * 800:.0f} / {N5a['recov_per_ext'] * 800:.0f}。详见 [钓鱼式数值表_20261201.md](钓鱼式数值表_20261201.md)「新棋盘结构」第零节。")
W('')
W('## 复现')
W('')
W('```')
W('python -X utf8 nb5p1_final.py   # 一期档：门槛重定 + 击杀信物回补 + 曲线 / 六条路径 → nb5p1.json')
W('python -X utf8 luobiao.py       # 读 m4@4d8e811054d 旧值 + nb5p1.json / nb5.json → 本文')
W('```')
open('一期落表值_20261201.md', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('ok', len(out))
