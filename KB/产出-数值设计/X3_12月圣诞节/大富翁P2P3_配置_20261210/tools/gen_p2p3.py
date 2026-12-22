# -*- coding: utf-8 -*-
"""26圣诞 普通大富翁 P2/P3 克隆生成器（append-only）。
源 = 圣诞 P1 一套（df 现状）：10072152 航海之路 / 10072153 通行证 / 10072156 集市 / 10072157 拼图 / 10072158 航海累充。
共享不克隆（照黑五四期先例）：ChainPack 5113、存钱罐包 5826555~57、DailyReward 98222341、RuleTips、跑马灯 300122、
  BP 任务 ActvScoreTask 9322~9329、BP/累充/拼图普通档 Reward、每日豪礼 10072159（挂 GroupSchedule + EmbeddedTask）。
×0.5 口径 = KB 航海挖孔_ROI下调方案_20261126 §一（只缩数量；入场返还/战令/累充/卡不动）；P2/P3 共用一套缩后的岛组+事件组+宝箱道具。
用法：python gen_p2p3.py --wt <worktree> --taken taken.json [--apply]
"""
import argparse, csv, io, json, re, sys, os
from collections import OrderedDict
sys.stdout.reconfigure(encoding='utf-8')
csv.field_size_limit(10**9)
ap = argparse.ArgumentParser(); ap.add_argument('--wt', required=True); ap.add_argument('--taken', required=True)
ap.add_argument('--apply', action='store_true'); ap.add_argument('--manifest', default='manifest_p2p3.json')
A = ap.parse_args()
TSV = os.path.join(A.wt, 'gdconfig', 'tsv')
TAKEN = json.load(open(A.taken, encoding='utf-8'))['taken']

# ---------------------------------------------------------------- table io
class Table:
    def __init__(self, file):
        self.file = file; self.sheet = file.split('__')[-1]
        self.path = os.path.join(TSV, file + '.tsv')
        self.raw = open(self.path, 'rb').read()
        text = self.raw.decode('utf-8')
        assert '\r' not in text, file
        logical = list(csv.reader(io.StringIO(text), delimiter='\t'))
        hdr = []
        for r in logical:
            if r and r[0].strip().isdigit() and len(hdr) >= 5: break
            hdr.append(r)
        self.h = hdr; self.cols = hdr[-1]; self.refs = hdr[2]; self.cn = hdr[-2]; self.exp = hdr[0]
        # physical rows (only simple single-line rows are cloned; asserted at clone time)
        self.lines = text.split('\n')
        self.byid = OrderedDict()
        for ln in self.lines:
            f = ln.split('\t')
            if f[0].isdigit(): self.byid.setdefault(f[0], f)
        self.added = []
    def ci(self, name): return self.cols.index(name)
    def rows_where(self, col, val):
        j = self.ci(col) if isinstance(col, str) else col
        return [r for r in self.byid.values() if len(r) > j and r[j] == str(val)]
    def ids_taken(self, col=0):
        s = set(TAKEN.get(self.file, {}).get(str(col), {}).keys())
        j = col
        s |= {r[j] for r in self.byid.values() if len(r) > j and r[j]}
        s |= {r[j] for r in self.added if len(r) > j and r[j]}
        return s
    def add(self, row):
        assert row[0] not in self.byid and row[0] not in {r[0] for r in self.added}, (self.file, row[0])
        assert row[0] not in set(TAKEN.get(self.file, {}).get('0', {}).keys()), ('taken on other branch', self.file, row[0])
        for v in row: assert '\t' not in v and '\n' not in v and '"' not in v, (self.file, row[0], v)
        self.added.append(row); return row
TABS = {}
def T(file):
    if file not in TABS: TABS[file] = Table(file)
    return TABS[file]
class Alloc:
    """顺序分配：起点 = max(本分支+全远端近期分支已占) + 1，且断言整段空闲。"""
    def __init__(self, file, col, start=None, floor=None):
        t = T(file); self.t = t; self.col = col
        taken = {int(x) for x in t.ids_taken(col) if x.isdigit()}
        self.taken = taken
        self.cur = (start if start is not None else max(x for x in taken if floor is None or x < floor) + 1) - 1
    def __call__(self):
        self.cur += 1
        while self.cur in self.taken: self.cur += 1
        return str(self.cur)

# ---------------------------------------------------------------- text
TEXTP = os.path.join(TSV, 'i18n', 'Text__Text.tsv')
TRAW = open(TEXTP, 'rb').read(); TTXT = TRAW.decode('utf-8')
TROWS = {}  # key -> list of fields (single physical line only)
for ln in TTXT.split('\n'):
    f = ln.split('\t')
    for k in f[0].split('|'):
        k = k.strip()
        if k.startswith('TXT_') and k not in TROWS: TROWS[k] = f
TADD = OrderedDict()
HERO_FORMS = ('赛米拉', 'Samira', 'Semira', '세밀라', '賽米拉', 'Самира', 'Саміра', 'サミラ', 'ซามิรา')
def strip_hero(s):
    # 「…-赛米拉」/「… - Samira」去掉末尾英雄名；只在末段确为赛米拉各语种写法时才去
    if not s: return s
    m = re.match(r'^(.*?)\s*-\s*([^-]+)$', s)
    if m and m.group(2).strip() in HERO_FORMS: return m.group(1)
    return s
def copy_text(sheet, field, src_id, new_id, transform=None):
    k0 = f'TXT_{sheet}_{field}_{src_id}'; k1 = f'TXT_{sheet}_{field}_{new_id}'
    if k0 not in TROWS: return None
    assert k1 not in TROWS and k1 not in TADD, k1
    f = list(TROWS[k0]); assert not any('"' in x for x in f), k0
    f[0] = k1
    if transform:
        for j in range(3, 19): f[j] = transform(f[j])
    TADD[k1] = f; return k1
def copy_row_texts(t, src_id, new_id, transform=None):
    """源行所有存在的自动 key（TXT_{表}_{字段}_{ID}）原样复制给新行；transform 只作用于 Name 字段。"""
    out = []
    for j, c in enumerate(t.cols):
        if not c or j == 0: continue
        if f'TXT_{t.sheet}_{c}_{src_id}' in TROWS:
            out.append(copy_text(t.sheet, c, src_id, new_id, transform if c == 'Name' else None))
    return out

# ---------------------------------------------------------------- source constants
SRC_AO = dict(V='10072152', BP='10072153', EX='10072156', PZ='10072157', LC='10072158')
DAILY = '10072159'
PERIODS = [  # 12-10 用户定：每期卡和集市皮都要换，不能用近期黑五用过的（97/99、5304701/5304003 已弃用）
    dict(tag='P2', date='12-17至12-23', card='90', card_item='180090', card_name='月下定心（纪念卡）', stage_card_rw='62402',
         skin='5300601', skin_name='笑迎春·茉莉', puzzle_img='DK_img_Activity_anniv_voyage_puzzle_bg_frost',
         voy_bg='DK_img_Activity_voyage_anniversary_bg_frost', card_note='纪念卡占位=周年凌霜卡90', recycle=''),
    dict(tag='P3', date='12-24至12-30', card='87', card_item='180087', card_name='周年私誓（纪念卡）', stage_card_rw='62422',
         skin='5302301', skin_name='尼罗王后·克利欧佩特拉', puzzle_img='DK_img_Activity_anniv_voyage_puzzle_bg_liuliu',
         voy_bg='DK_img_Activity_voyage_anniversary_bg_liuliu', card_note='纪念卡占位=周年柳柳卡87', recycle='1057,2100|1058,2100'),
]
P1_CARD_ITEM = '9820049'; P1_CARD = '1085'

AO = T('ActvOnline__ActvOnline'); VOY = T('ActvVoyage__ActvVoyage'); OR = T('ActvVoyage__ActvVoyageOtherReward')
ISL = T('ActvVoyage__ActvVoyageIsland'); EVT = T('ActvVoyage__ActvVoyageEvent'); ITEM = T('Item__Item')
RW = T('Reward__Reward'); BPS = T('ActvBattlePassScore__BattlePassScore'); BPR = T('ActvBattlePassScore__BattlePassScoreReward')
PACK = T('Pack__Pack'); EXC = T('ActvExchange__ActvExchange'); PZ = T('ActvPuzzle__ActvPuzzle'); PZR = T('ActvPuzzle__ActvPuzzleReward')
TASK = T('ActvTask__ActvTask'); GS = T('ActvOnline__ActvGroupSchedule'); EMB = T('ActvOnline__ActvEmbeddedTask'); ACH = T('Pack__AchievePack')

# ---------------------------------------------------------------- allocators（起点取全分支已占最大值+1，个别表按语义号段）
# 起点 = 本号段内全分支（df/dev/qa/master + 11-15 后活跃的 160+ 远端分支）已占最大值之后；Alloc 仍逐号跳过已占
a_ao = Alloc(AO.file, 0, start=10072401)          # 10072162~167 挖孔、10072201~208/10072301 已被别的分支占
a_voy = Alloc(VOY.file, 0, start=8523)
a_or = Alloc(OR.file, 0, start=1441); a_org = Alloc(OR.file, 2, start=138)
a_item = Alloc(ITEM.file, 0, start=9820071)
a_rwrow = Alloc(RW.file, 0, start=98605313); a_rwgrp = Alloc(RW.file, 1, start=98222528)
a_bps = Alloc(BPS.file, 0, start=9227); a_bpg = Alloc(BPR.file, 1, start=9326)
a_pack = Alloc(PACK.file, 0, start=5826619)
a_excrow = Alloc(EXC.file, 0, start=9812671); a_excc = Alloc(EXC.file, 1, start=103814)
a_pz = Alloc(PZ.file, 0, start=1870); a_pzrow = Alloc(PZR.file, 0, start=1102218); a_pzg = Alloc(PZR.file, 3, start=1223)
a_taskrow = Alloc(TASK.file, 0, start=37930146); a_taskc = Alloc(TASK.file, 2, start=3745925)
a_gs = Alloc(GS.file, 0, start=12312); a_emb = Alloc(EMB.file, 0, start=112526); a_ach = Alloc(ACH.file, 0, start=157)
a_islg = Alloc(ISL.file, 1, start=13); a_evg = Alloc(EVT.file, 1, start=287)

M = OrderedDict(); LOG = []   # manifest
def log(period, table, new, src, what): LOG.append(dict(period=period, table=table, new=new, src=src, what=what))

def clone_reward(src_grp, period, edit=None, note=None):
    rows = RW.rows_where(1, src_grp); assert rows, src_grp
    g = a_rwgrp(); new = []
    for r in rows:
        c = list(r); c[0] = a_rwrow(); c[1] = g
        if note: c[4] = note(c[4])
        new.append(c)
    if edit: edit(new)
    ids = [int(c[0]) for c in new]; assert ids == list(range(ids[0], ids[0] + len(ids))), '行号须连续'
    for c in new: RW.add(c)
    return g

def scale_rows(rows, table_spec):
    """table_spec: list of ((item,cnt,w) -> (item,cnt,w)) with index map item=3,cnt=5,w=8 for Reward"""
    pass

# ================================================================ 共用（P2/P3 一套）：×0.5 的宝箱 + 岛组/事件组
SHARED = 'P2/P3共用'
# --- 宝箱奖池（Reward 2063 → 新组；11-26 方案表「深海宝箱 Reward 2063」行）
TRE_MAP = {('52003', '5', '300'): ('2', '300'), ('52003', '2', '1000'): ('1', '1000'), ('52003', '1', '1500'): ('1', '750'),
           ('1202', '600', '500'): ('300', '500'), ('1202', '250', '1200'): ('125', '1200'), ('1202', '125', '2500'): ('63', '3250'),
           ('11004', '5', '1000'): ('3', '1000'), ('11004', '3', '2000'): ('1', '2000')}
def tre_edit(rows):
    tot = 0
    for c in rows:
        k = (c[3], c[5], c[8]); assert k in TRE_MAP, k
        c[5], c[8] = TRE_MAP[k]; tot += int(c[8])
    assert tot == 10000, tot
tre_grp = clone_reward('2063', SHARED, tre_edit, note=lambda s: s)
log(SHARED, 'Reward', tre_grp, '2063', '深海宝箱奖池×0.5：信物5/2/1→2/1/1(1500权重→750，余750并入1202×63档)；1202 600/250/125→300/125/63；1小时加速5/3→3/1')
src_item = ITEM.byid['1206']; it = list(src_item); it[0] = a_item(); it[ITEM.ci('UseParameter')] = tre_grp
ITEM.add(it); copy_row_texts(ITEM, '1206', it[0]); TRE_ITEM = it[0]
log(SHARED, 'Item', TRE_ITEM, '1206', f'新宝箱道具（同名同图 DK_icon_Monopoly_chest，UseParameter→{tre_grp}）；AUTOUSE 落地即开')

# --- 事件组 279~286 → 新 8 组（×0.5）
EV_SCALE = {
    'diamond': {('1002', '150', '10000'): ('1002', '75', '10000')},
    'metal': {('55101', '4', '200'): ('55101', '2', '200'), ('55101', '2', '800'): ('55101', '1', '800'), ('55100', '4', '2000'): ('55100', '2', '1000'),
              ('55100', '2', '3000'): ('55100', '1', '2000'), ('55100', '1', '4000'): ('55100', '1', '6000')},
    'speed': {('11004', '3', '200'): ('11004', '1', '200'), ('11003', '3', '800'): ('11003', '1', '800'), ('11003', '2', '2000'): ('11003', '1', '2000'),
              ('11003', '1', '3000'): ('11003', '1', '1500'), ('11002', '3', '4000'): ('11002', '2', '5500')},
    'hero': {('19003', '5', '200'): ('19003', '2', '200'), ('19003', '3', '800'): ('19003', '1', '800'), ('165905', '5', '2000'): ('165905', '2', '2000'),
             ('165905', '2', '3000'): ('165905', '1', '3000'), ('165905', '1', '4000'): ('165905', '1', '4000')},
    'treasureA': {('1202', c, w): ('1202', n, w) for c, n, w in [('400', '200', '200'), ('200', '100', '800'), ('85', '43', '2000'), ('55', '28', '3000'), ('30', '15', '4000')]},
    'treasureB': {('1202', c, w): ('1202', n, w) for c, n, w in [('170', '85', '200'), ('85', '43', '800'), ('35', '18', '2000'), ('22', '11', '3000'), ('11', '6', '4000')]},
    'mystery': {('1058', '1', '200'): ('1058', '1', '200'), ('1202', '700', '50'): ('1202', '350', '50'), ('1202', '140', '650'): ('1202', '70', '650'),
                ('1202', '70', '1800'): ('1202', '35', '1800'), ('1202', '15', '2000'): ('1202', '8', '2000')},
    'start': {},
}
EV_KIND = {'279': 'start', '280': 'diamond', '281': 'metal', '282': 'speed', '283': 'hero', '284': 'treasureA', '285': 'treasureB', '286': 'mystery'}
EV_NOTE = {'start': '起始岛（无奖励，不变）', 'diamond': '钻石岛 1002×150→×75', 'metal': '幸运岛·改装 55101 4/2→2/1；55100 4@2000,2@3000,1@4000→2@1000,1@2000,1@6000',
           'speed': '幸运岛·加速 11004 3→1；11003 3/2/1@800/2000/3000→1/1/1@800/2000/1500；11002 3@4000→2@5500',
           'hero': '幸运岛·英雄 19003 5/3→2/1；165905 5/2/1→2/1/1', 'treasureA': '宝藏岛A 1202 400/200/85/55/30→200/100/43/28/15',
           'treasureB': '宝藏岛B 1202 170/85/35/22/11→85/43/18/11/6', 'mystery': '神秘岛 1202 700/140/70/15→350/70/35/8（1058×1 不变）'}
EVG = {}
evrows = []
for og in ['279', '280', '281', '282', '283', '284', '285', '286']:
    ng = a_evg(); EVG[og] = ng; kind = EV_KIND[og]; mp = EV_SCALE[kind]
    for r in EVT.rows_where(1, og):
        c = list(r); suffix = int(r[0]) - int(og) * 1000; assert 0 <= suffix < 1000
        c[0] = str(int(ng) * 1000 + suffix); c[1] = ng
        if mp:
            k = (c[4], c[5], c[6]); assert k in mp, (og, k)
            c[4], c[5], c[6] = mp[k]
        evrows.append(c)
    for lvl in ('', '1'):
        ws = [int(c[6]) for c in evrows if c[1] == ng and c[2] == lvl and c[6]]
        if ws and kind in ('metal', 'speed', 'hero', 'treasureA', 'treasureB'): assert sum(ws) == 10000, (og, lvl, sum(ws))
    log(SHARED, 'ActvVoyageEvent', f'{ng}（行 {ng}0xx/{ng}1xx）', og, EV_NOTE[kind])
for c in evrows: EVT.add(c)
# --- 岛组 12 → 新组
ISLG = a_islg()
for r in ISL.rows_where(1, '12'):
    c = list(r); idx = int(r[2]); c[0] = str(int(ISLG) * 100 + idx); c[1] = ISLG; c[7] = EVG[r[7]]
    ISL.add(c); copy_row_texts(ISL, r[0], c[0])
log(SHARED, 'ActvVoyageIsland', f'组 {ISLG}（{ISLG}01~{ISLG}24）', '组 12（1201~1224）', '24 岛布局/类型/权重/圣诞岛图不变，事件组指向 ×0.5 新组；岛名/介绍 key 复制')

# ---------------------------------------------------------------- 先分配全部新 AO 号（白名单/挂接要互相引用）
for p in PERIODS:
    p['ao'] = {k: a_ao() for k in ['V', 'BP', 'EX', 'PZ', 'LC']}
NEW_PAID_PACKS = []

def note_p(s, tag):
    s = s.replace('P1 艾琳娜', tag).replace('P1 赛米拉', tag).replace('-P1', '-' + tag).replace('P1', tag)
    return s.replace('26圣诞节', '26圣诞')

def card_swap_reward(src_grp, p, extra_note=''):
    def ed(rows):
        n = 0
        for c in rows:
            if c[3] == P1_CARD_ITEM:
                c[3] = p['card_item']; c[4] = note_p(c[4], p['tag']).replace('纪念卡（纪念卡）', p['card_name']); n += 1
            else:
                c[4] = note_p(c[4], p['tag'])
        assert n >= 1, src_grp
    return clone_reward(src_grp, p['tag'], ed)

for p in PERIODS:
    tag = p['tag']; ao = p['ao']
    # ================= 航海之路
    # 阶段奖励 OtherReward 137 → 新组（信物 ×0.5；纪念卡×2 换占位卡，数量不动）
    org = a_org(); STAGE = {'20': '1', '50': '1', '100': '1', '150': '2', '250': '2', '500': '2', '600': '3', '1000': '3', '1800': '5'}
    cache = {}
    for r in OR.rows_where(2, '137'):
        c = list(r); c[0] = a_or(); c[2] = org; c[1] = note_p(r[1], tag)
        src = RW.rows_where(1, r[3])
        if len(src) == 1 and src[0][3] == '52003':
            nt = r[4]; assert src[0][5] in ('2', '3', '4', '5', '6', '10')
            def ed(rows, nt=nt):
                rows[0][5] = STAGE[nt]; rows[0][4] = f'26圣诞-大富翁{tag}-阶段奖信物×0.5'
            c[3] = clone_reward(r[3], tag, ed)
            log(tag, 'Reward', c[3], r[3], f'阶段奖 NeedTime={nt}：52003 ×{src[0][5]}→×{STAGE[nt]}')
        elif len(src) == 1 and src[0][3] == P1_CARD_ITEM:
            sr = RW.rows_where(1, p['stage_card_rw'])
            assert len(sr) == 1 and sr[0][3] == p['card_item'] and sr[0][5] == src[0][5], (p['stage_card_rw'], sr)
            c[3] = p['stage_card_rw']  # 直接复用卡对应的现成阶段卡包（不改该行）
        else:
            raise AssertionError(('unexpected stage reward', r))
        OR.add(c)
    log(tag, 'ActvVoyageOtherReward', f'组 {org}（13 行）', '组 137', f'阶段奖：信物 2,2,3,3,4,5,5,6,10→1,1,1,2,2,2,3,3,5；卡 4 档×2 改指现成卡包 {p["stage_card_rw"]}（{p["card_item"]}×2）')
    v = list(VOY.byid['8522']); vid = a_voy(); v[0] = vid; v[1] = f'圣诞航海之路-{tag}（克隆8522；×0.5；{p["card_note"]}）'
    v[VOY.ci('IslandGroup')] = ISLG; v[VOY.ci('TreasureItemID')] = TRE_ITEM; v[VOY.ci('OtherReward')] = org
    v[VOY.ci('MemorialCardPreviewID')] = p['card']
    VOY.add(v); p['voy'] = vid
    log(tag, 'ActvVoyage', vid, '8522', f'岛组12→{ISLG}、宝箱1206→{TRE_ITEM}、阶段奖137→{org}、纪念卡预览1085→{p["card"]}；存钱罐包5826555~57共用')
    # 成就礼包 AchievePack 155 + 6 包
    src_ach = ACH.byid['155']; newpacks = []
    for sp in src_ach[ACH.ci('PackList')].split('|'):
        pr = list(PACK.byid[sp]); npid = a_pack(); pr[0] = npid; pr[2] = note_p(pr[2], tag)
        pr[PACK.ci('Name')] = strip_hero(pr[PACK.ci('Name')])
        srcg = pr[PACK.ci('Content')]
        if any(x[3] == P1_CARD_ITEM for x in RW.rows_where(1, srcg)):
            pr[PACK.ci('Content')] = card_swap_reward(srcg, p)
            log(tag, 'Reward', pr[PACK.ci('Content')], srcg, f'成就礼包内容：纪念卡 {P1_CARD_ITEM}→{p["card_item"]}，其余不变')
        PACK.add(pr); copy_row_texts(PACK, sp, npid, transform=strip_hero); newpacks.append(npid); NEW_PAID_PACKS.append(npid)
        log(tag, 'Pack', npid, sp, '成就礼包（价格/限购/GuildGift 不变；名称去「-赛米拉」）')
    ac = list(src_ach); ac[0] = a_ach(); ac[ACH.ci('PackList')] = '|'.join(newpacks); ac[ACH.ci('Target')] = vid
    ac[ACH.ci('TriggerParameter')] = ao['V']; ac[ACH.ci('备注')] = f'26圣诞-大富翁{tag}-成就礼包（独立礼包组，克隆155）'
    ACH.add(ac); copy_row_texts(ACH, '155', ac[0])
    log(tag, 'AchievePack', ac[0], '155', f'Target→{vid}，TriggerParameter→{ao["V"]}，PackList→新 6 包')
    # ================= 通行证
    b = list(BPS.byid['9225']); bid = a_bps(); b[0] = bid; b[1] = f'26圣诞-大富翁通行证-{tag}'
    bpk = []
    for sp in b[BPS.ci('Pack')].split('|'):
        pr = list(PACK.byid[sp]); npid = a_pack(); pr[0] = npid; pr[2] = note_p(pr[2], tag)
        pr[PACK.ci('Name')] = strip_hero(pr[PACK.ci('Name')])
        PACK.add(pr); copy_row_texts(PACK, sp, npid, transform=strip_hero); bpk.append(npid); NEW_PAID_PACKS.append(npid)
        log(tag, 'Pack', npid, sp, '通行证礼包（价格不变；名称去「-赛米拉」）')
    b[BPS.ci('Pack')] = '|'.join(bpk)
    bg = a_bpg(); b[BPS.ci('RewardGroup')] = bg
    for r in BPR.rows_where(1, '9324'):
        c = list(r); c[1] = bg; c[0] = str(int(bg) * 100 + int(r[2])); BPR.add(c)
    BPS.add(b); copy_row_texts(BPS, '9225', bid)
    log(tag, 'BattlePassScore', bid, '9225', f'礼包→{"|".join(bpk)}；奖励组9324→{bg}（20 级，Reward 与 P1 共用，不缩）；任务 9322~9329 共用')
    log(tag, 'BattlePassScoreReward', f'组 {bg}（{bg}01~{bg}20）', '组 9324', '逐级照抄')
    # ================= 集市
    ec = a_excc()
    for r in EXC.rows_where(1, '103813'):
        if r[3] == '9820047':  # 圣诞钥匙：福箱 12-15 已结束，P2/P3 不卖（黑五 P2 先例无钥匙格）
            continue
        c = list(r); c[0] = a_excrow(); c[1] = ec
        if c[3] == P1_CARD_ITEM: c[3] = p['card_item']; c[4] = p['card_name']
        elif c[3] == '5301703': c[3] = p['skin']; c[4] = p['skin_name']
        EXC.add(c); copy_row_texts(EXC, r[0], c[0])
    log(tag, 'ActvExchange', f'ContentID {ec}（14 行）', '103813（15 行）', f'纪念卡2格→{p["card_item"]}；皮肤格5301703→{p["skin"]}（占位）；删圣诞钥匙格9812670；价格/限购不变')
    # ================= 拼图
    z = list(PZ.byid['1867']); zid = a_pz(); z[0] = zid; z[PZ.ci('PuzzleImg')] = p['puzzle_img']
    zg = a_pzg(); z[PZ.ci('RewardGroup')] = zg
    fin = None
    for r in PZR.rows_where(3, '1220'):
        c = list(r); c[0] = a_pzrow(); c[3] = zg
        if r[4] == '98222426':
            fin = fin or card_swap_reward('98222426', p); c[4] = fin
        PZR.add(c)
    PZ.add(z); copy_row_texts(PZ, '1867', zid)
    log(tag, 'ActvPuzzle', zid, '1867', f'拼图图→{p["puzzle_img"]}（占位）；奖励组1220→{zg}；任务组115共用')
    log(tag, 'ActvPuzzleReward', f'组 {zg}（11 行）', '组 1220', f'终奖 98222426→{fin}（卡换占位，罗盘10/信物2/钻5000不变）')
    log(tag, 'Reward', fin, '98222426', f'拼图终奖：纪念卡 {P1_CARD_ITEM}→{p["card_item"]}')
    # ================= 航海累充
    tc = a_taskc()
    for r in TASK.rows_where(2, '3745923'):
        c = list(r); c[0] = a_taskrow(); c[2] = tc; c[1] = note_p(r[1], tag)
        assert c[3] == '902' and c[5] == '3745923'; c[5] = tc
        TASK.add(c); copy_row_texts(TASK, r[0], c[0])
    log(tag, 'ActvTask', f'ContentID {tc}（4 行）', '3745923', '902 累充 100/400/1000/2000 → 罗盘 8/25/46/70（Reward 共用，不缩）')
    p['content'] = dict(V=vid, BP=bid, EX=ec, PZ=zid, LC=tc)

# ---------------------------------------------------------------- AO 行
NAMES = dict(V='航海之路', BP='巡航通行证', EX='巡航珍宝集市', PZ='星海拼图', LC='航海累充')
for p in PERIODS:
    tag = p['tag']
    for k in ['V', 'BP', 'EX', 'PZ', 'LC']:
        src = SRC_AO[k]; r = list(AO.byid[src]); r[0] = p['ao'][k]; r[AO.ci('ContentID')] = p['content'][k]
        extra = {'V': p['card_note'] + '；×0.5', 'BP': '随航海之路同窗，iGame单独提单', 'EX': '随航海之路自动开(GroupSchedule)', 'PZ': '随航海之路自动开(GroupSchedule)', 'LC': '随航海之路自动开(GroupSchedule)'}[k]
        r[AO.ci('列1')] = f'26圣诞-{NAMES[k]}{tag}（克隆{src}；{p["date"]}；{extra}）'
        if k == 'V' and p['recycle']:
            assert not r[AO.ci('ItemRecycle')]; r[AO.ci('ItemRecycle')] = p['recycle']
        if k == 'V': r[AO.ci('ActvImg')] = p['voy_bg']
        AO.add(r); copy_row_texts(AO, src, r[0])
        log(tag, 'ActvOnline', r[0], src, f'{NAMES[k]}；ContentID→{p["content"][k]}' + (f'；背景图→{p["voy_bg"]}（占位）' if k == 'V' else '') + ('；ItemRecycle 1057/1058→各1钻（末期普通大富翁，1202 不回收：异族P4集市还要用）' if k == 'V' and p['recycle'] else ''))
    # GroupSchedule：照 P1 12285~12288，集市改回 DurationType 2（跟主活动），P2/P3 不卖钥匙
    for sg in GS.rows_where(2, SRC_AO['V']):
        c = list(sg); c[0] = a_gs(); c[2] = p['ao']['V']; c[3] = f'圣诞航海之路-{tag}'
        child = {SRC_AO['EX']: 'EX', SRC_AO['PZ']: 'PZ', SRC_AO['LC']: 'LC'}.get(sg[4])
        if child: c[4] = p['ao'][child]; c[5] = note_p(sg[5], tag)
        else: assert sg[4] == DAILY
        if child == 'EX': c[7] = '2'; c[8] = ''
        GS.add(c); log(tag, 'ActvGroupSchedule', c[0], sg[0], f'{c[2]} 开 → 自动开 {c[4]}（DurationType={c[7]}）')
    for e in EMB.rows_where(2, SRC_AO['LC']):
        c = list(e); c[0] = a_emb(); c[2] = p['ao']['LC']; assert c[3] == DAILY
        EMB.add(c); log(tag, 'ActvEmbeddedTask', c[0], e[0], f'{c[2]} 内嵌每日豪礼 {DAILY}')

# ---------------------------------------------------------------- 充值积分白名单：新付费包加进同节日的白名单（照黑五：全节日共用一张）
WL = AO.ci('RechargePointPackWhitelist')
base = AO.byid['10072154'][WL].split('|')
for aid in ['10072154', '10072155', '10072158', DAILY]:
    assert AO.byid[aid][WL].split('|') == base, aid
newwl = '|'.join(base + NEW_PAID_PACKS)
for r in AO.added:
    if r[WL]: assert r[WL].split('|') == base; r[WL] = newwl
MODIFIED = OrderedDict()  # 改已有行：只追加白名单
for aid in ['10072154', '10072155', '10072158', DAILY]:
    MODIFIED[aid] = (AO.byid[aid][WL], newwl)

# ---------------------------------------------------------------- write
summary = OrderedDict((t.file, len(t.added)) for t in TABS.values() if t.added)
summary['Text'] = len(TADD); summary['AO白名单追加(已有行)'] = list(MODIFIED)
print(json.dumps({'periods': [{k: p[k] for k in ('tag', 'ao', 'content')} for p in PERIODS], 'tables': summary,
                  'shared': dict(island=ISLG, events=EVG, treasure_item=TRE_ITEM, treasure_reward=tre_grp)}, ensure_ascii=False, indent=1))
json.dump(dict(periods=[{k: p[k] for k in p} for p in PERIODS], log=LOG, tables=summary, new_paid_packs=NEW_PAID_PACKS,
               shared=dict(island=ISLG, events=EVG, treasure_item=TRE_ITEM, treasure_reward=tre_grp), text_keys=list(TADD)),
          open(A.manifest, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if A.apply:
    for t in TABS.values():
        if not t.added and t.file != AO.file: continue
        cur = open(t.path, 'rb').read(); assert cur == t.raw, ('file changed under us', t.file)
        text = t.raw.decode('utf-8')
        if t.file == AO.file:
            lines = text.split('\n')
            for i, ln in enumerate(lines):
                f = ln.split('\t')
                if f[0] in MODIFIED:
                    assert f[WL] == MODIFIED[f[0]][0]; f[WL] = MODIFIED[f[0]][1]; lines[i] = '\t'.join(f)
            text = '\n'.join(lines)
        if not text.endswith('\n'): text += '\n'
        text += ''.join('\t'.join(r) + '\n' for r in t.added)
        open(t.path, 'wb').write(text.encode('utf-8'))
    text = TTXT if TTXT.endswith('\n') else TTXT + '\n'
    text += ''.join('\t'.join(f) + '\n' for f in TADD.values())
    open(TEXTP, 'wb').write(text.encode('utf-8'))
    print('APPLIED')
