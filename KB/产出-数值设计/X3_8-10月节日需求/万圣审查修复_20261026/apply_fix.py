# -*- coding: utf-8 -*-
"""万圣配置审查（x3-config-review 20261026_1508）用户点名要修的一批，一个脚本改完。
用法：python apply_fix.py <worktree 根>     （master / dev_festival 各跑一次；每处先断言原值，对不上就停）
条目编号 = 10-26 给用户的清单编号。
"""
import io, os, re, sys

ROOT = sys.argv[1].rstrip('/\\') + '/gdconfig/tsv/'
_files = {}


def lines(t):
    if t not in _files:
        raw = io.open(ROOT + t + '.tsv', 'rb').read()
        nl = b'\r\n' if b'\r\n' in raw[:20000] else b'\n'
        _files[t] = [raw.decode('utf-8').split(nl.decode()), nl.decode()]
    return _files[t][0]


def save():
    for t, (L, nl) in _files.items():
        io.open(ROOT + t + '.tsv', 'wb').write(nl.join(L).encode('utf-8'))


def header(t, first='ID'):
    for l in lines(t)[:120]:   # 表头块里有跨行引号单元格，表头行可能在很后面
        f = l.split('\t')
        if f[0] == first:
            return {n: i for i, n in enumerate(f) if n}
    raise SystemExit('%s 找不到表头' % t)


def row_idx(t, rid):
    hits = [i for i, l in enumerate(lines(t)) if l.split('\t')[0] == rid]
    assert len(hits) == 1, (t, rid, len(hits))
    return hits[0]


def setf(t, rid, col, old, new, first='ID'):
    h = header(t, first) if isinstance(col, str) else None
    c = h[col] if h else col
    L = lines(t); i = row_idx(t, rid); f = L[i].split('\t')
    while len(f) <= c: f.append('')
    if f[c] == new:
        return  # 已改过（重跑幂等）
    assert f[c] == old, '%s %s %s 原值「%s」≠预期「%s」' % (t, rid, col, f[c], old)
    f[c] = new; L[i] = '\t'.join(f)


def clone(t, src, new_id, changes, first='ID', after=None):
    L = lines(t)
    if any(l.split('\t')[0] == new_id for l in L):
        return
    h = header(t, first); f = L[row_idx(t, src)].split('\t')
    f[0] = new_id
    for k, v in changes.items():
        while len(f) <= h[k]: f.append('')
        f[h[k]] = v
    pos = row_idx(t, after or src) + 1
    L.insert(pos, '\t'.join(f))


# ---------- Text 合并键操作 ----------
TX = 'i18n/Text__Text'


def text_row(key):
    L = lines(TX)
    hits = [i for i, l in enumerate(L) if key in l.split('\t')[0].split('|')]
    assert len(hits) == 1, (key, len(hits))
    return hits[0]


def text_move_key(key, to_key):
    """把 key 从原行摘下，挂到 to_key 所在行（复用那行已有的 16 语翻译）。"""
    L = lines(TX)
    dst = text_row(to_key)
    try:
        src = text_row(key)
    except AssertionError:
        src = None
    if src == dst:
        return
    if src is not None:
        f = L[src].split('\t')
        ks = [k for k in f[0].split('|') if k != key]
        if f[2]: f[2] = '|'.join(k for k in f[2].split('|') if k != key)
        if ks:
            f[0] = '|'.join(ks); L[src] = '\t'.join(f)
        else:
            del L[src]
            dst = text_row(to_key)
    f = L[dst].split('\t'); f[0] = f[0] + '|' + key; L[dst] = '\t'.join(f)


def text_replace(key, pairs):
    """pairs: {语言列号: (旧片段, 新片段)}，每个旧片段必须恰好出现 1 次。"""
    L = lines(TX); i = text_row(key); f = L[i].split('\t')
    for c, (old, new) in pairs.items():
        if new in f[c] and old not in f[c]:
            continue
        assert f[c].count(old) == 1, (key, c, old, f[c][:80])
        f[c] = f[c].replace(old, new)
    L[i] = '\t'.join(f)


def text_add(key, values):
    L = lines(TX)
    if any(key in l.split('\t')[0].split('|') for l in L):
        return
    tpl = L[text_row('TXT_Pack_Tag_130013')].split('\t')
    f = [key, 'AI', ''] + [values] * 16 + tpl[19:]
    L.insert(len(L) - 1 if L and L[-1] == '' else len(L), '\t'.join(f))   # 保持文件末尾换行


# ========== #3 许愿池段3 奖池：万圣夜钥匙 → 庆典弹珠（钥匙 $0.25 / 弹珠 $0.50 ⇒ 数量减半） ==========
WP = 'ActvWishingPool__ActvWishingPoolReward'
for rid, kn, mn in (('10801', '25', '13'), ('10802', '20', '10'), ('10803', '16', '8'), ('10804', '14', '7'), ('10805', '12', '6')):
    setf(WP, rid, 'ItemID', '1234', '1214')
    setf(WP, rid, '备注', '万圣夜钥匙', '庆典弹珠')
    setf(WP, rid, 'ItemNum', kn, mn)
AO = 'ActvOnline__ActvOnline'
setf(AO, '105016', 'TopResource', '1234', '1214')
# ========== #29 总累充期2 顶部展示：钥匙已回收 ⇒ 清空 ==========
setf(AO, '100660', 'TopResource', '1234', '')
# ========== #22 并行累充换图标：罗盘累充 P1~P4 icon_1 → icon_2（和万圣累充/弹珠段累充区分） ==========
for a in ('100646', '100647', '100648', '100649'):
    setf(AO, a, 'ActvIcon', 'DK_img_Activity_halloween_icon_1', 'DK_img_Activity_halloween_icon_2')

# #4 露娜拼图：10-26 用户否决改配置（「后台开5天不就好了」）⇒ 不改 GroupSchedule，时长在 iGame 后台定
# #4 改定（用户 10-26）：拼图任务「累计登录5天」改「登录4天」（组115 四期共用；P3 只有 4 天，P4 也随之变易）。描述是 累计登录{0}天，不用动文案
setf('ActvPuzzle__ActvPuzzleTask', '11504', 'Count', '5', '4')

# 弹弹乐回收（用户 10-26「按我们的回收逻辑改一版」）：弹珠 1214 是付费抽奖券(=钥匙类, 单价 $0.5=250 钻) → 钻×100(R2022, 补偿<单价)；
# 弹珠币 1215(≈3 钻, 周年回收 2,600 万个)/高级券 1218(≈15 钻, 85 万个)是产出型兑换币 → 惯例少补, 保持阅历；超级弹珠 1217 周年零剩余, 不动
setf(AO, '101042', 'ItemRecycle', '1214,2071|1215,2072|1217,2073|1218,2074', '1214,2022|1215,2072|1217,2073|1218,2074')

# ========== #9 限时抢购 B 全服限量（A 实测每服每场最多卖 3 份，限量 8~12 从没卖完） ==========
FP = 'ActvFlashSale__ActvFlashSalePack'
# 新限量 = A 场同位礼包「单服单场最多卖出」，最少 2（211155/211161 最多 3，其余 1~2）。价格档：105=$4.99 111=$19.99 116=$49.99 115=$99.99
for rid, old, new in (('820905', '12', '3'), ('820906', '8', '2'), ('820907', '10', '2'), ('820908', '10', '2'),
                      ('820909', '10', '2'), ('820910', '8', '2'), ('820911', '8', '3'), ('820912', '10', '2')):
    setf(FP, rid, 5, old, new, first='Id')

# ========== #7 庆典弹珠获取途径 → 万圣自建锚点 130096~130100 ==========
IO = 'ItemObtain__ItemObtain'
setf(IO, '100563', 'Value', '13045|13046|13047|13048|13049', '130096|130097|130098|130099|130100')
setf(IO, '100563', '备注', '26周年庆-庆典弹珠-锚点快捷购买(独立锚点包13045-13049)', '庆典弹珠-锚点快捷购买(10-26 改指万圣锚点130096-130100)')

# #7 连带：万圣弹珠锚点 130096~130100 是万圣节日包，进 9 份万圣累充白名单（否则从获取途径买了不算累充）
for a in ('100614', '100650', '100651', '100660', '100661', '100646', '100647', '100648', '100649'):
    L = lines(AO); i = row_idx(AO, a); f = L[i].split('	'); c = header(AO)['RechargePointPackWhitelist']
    wl = [x for x in f[c].split('|')]
    for pid in ('130096', '130097', '130098', '130099', '130100'):
        if pid not in wl: wl.append(pid)
    f[c] = '|'.join(wl); L[i] = '	'.join(f)

# ========== 新获取途径（#16 #19 #20 #33） ==========
NEW = {  # id: (备注, Value, Icon, 名字复用的 Text key)
    '101132': ('26万圣-阿迪娜弹弹乐(信物/头像框/月蚀猎装)', '101042', 'DK_img_Activity_marble_icon', 'TXT_ActvOnline_ActvName_101042'),
    '101133': ('26万圣-节日总累充(私密皮)', '100660|100661', 'DK_img_Activity_halloween_icon_3', 'TXT_ActvOnline_ActvName_100660'),
    '101134': ('26万圣-万圣福箱(血月伪装)', '101041', 'DK_img_Activity_hw_box_nightrose_icon', 'TXT_ActvOnline_ActvName_101041'),
    '101135': ('26万圣-哈妮阶梯礼包', '106109', 'DK_icon_hq_halloween', 'TXT_ActvOnline_ActvName_106109'),
    '101136': ('26万圣-露娜阶梯礼包', '106110', 'DK_icon_hq_halloween', 'TXT_ActvOnline_ActvName_106110'),
    '101137': ('26万圣-万圣航海之路(航海罗盘)', '102811|102812|102813|102814', 'DK_img_Activity_icon_Monopoly_halloween', 'TXT_ActvOnline_ActvName_102811'),
}
prev = '100589'
for nid, (memo, val, icon, namekey) in NEW.items():
    clone(IO, '100589', nid, {'备注': memo, 'Sort': '537', 'Value': val, 'ObtainIcon': icon}, after=prev)
    prev = nid
    text_move_key('TXT_ItemObtain_ObtainName_' + nid, namekey)
    text_move_key('TXT_ItemObtain_ObtainDesc_' + nid, 'TXT_ItemObtain_ObtainDesc_100589')
# ObtainName 列的中文要和复用的翻译一致
for nid, cn in (('101132', '万圣阿迪娜弹弹乐'), ('101133', '万圣挚礼'), ('101134', '万圣福箱'),
                ('101135', '万圣魔女典藏'), ('101136', '亡灵花祭典藏'), ('101137', '航海之路')):
    L = lines(IO); i = row_idx(IO, nid); f = L[i].split('\t'); f[header(IO)['ObtainName']] = cn; L[i] = '\t'.join(f)

IT = 'Item__Item'
GEN = 'TXT_ItemObtain_ObtainDesc_100589'   # 「通过活动获取」16 语
# #16 万能互动信物：周年福箱 → 弹弹乐高级店
setf(IT, '1230', 'ObtainID', '100557', '101132')
setf(IT, '1230', 'ObtainTips', '周年福箱兑换商店获取', '通过活动获取'); text_move_key('TXT_Item_ObtainTips_1230', GEN)
# #33 航海罗盘：加万圣大富翁
setf(IT, '1057', 'ObtainID', '776|100128|100129', '776|101137|100128|100129')
# #19 六款新皮 + #20 阿迪娜头像框
for iid, oid, tips in (('5302203', '101132', '暂无获取渠道'), ('5302212', '101132', '通过万圣珍宝集市购买'),
                       ('5302205', '101133', '暂无获取渠道'), ('5304204', '101133', '暂无获取渠道'),
                       ('5304202', '101134', '暂无获取渠道'), ('5303601', '101135', '暂无获取渠道'),
                       ('5304503', '101136', '通过购买礼包获取')):
    setf(IT, iid, 'ObtainID', '', oid)
    if tips != '通过购买礼包获取':
        setf(IT, iid, 'ObtainTips', tips, '通过活动获取'); text_move_key('TXT_Item_ObtainTips_' + iid, GEN)

# ========== #20 阿迪娜至尊头像框进弹弹乐高级店（夜玫瑰同款在集市 1000 勋章；1 勋章≈1.6 券 ⇒ 1600 券，限购 1） ==========
SH = 'Shop__ShopItemCfg'
clone(SH, '1722011', '1722016', {'ItemID': '5302212', 'Price': '1600'}, after='1722015')  # 克隆源限购 1/1
L = lines(SH); i = row_idx(SH, '1722016'); f = L[i].split('\t')
f[2] = '万圣弹弹乐-阿迪娜月蚀猎装主题头像框(夜玫瑰同款集市1000勋章×1.6券)'; L[i] = '\t'.join(f)   # 第3列=备注（无英文表头）

# ========== #17 礼包中文名对齐翻译（翻译早就是「高级/至尊通行证」「航海珍宝罐」，只是源中文残留） ==========
PK = 'Pack__Pack'
for pid in ('130101', '130103', '130105', '130107'):
    setf(PK, pid, 'Name', '周年巡游高级通行证-W1-W2 凌霜', '高级通行证')
for pid in ('130102', '130104', '130106', '130108'):
    setf(PK, pid, 'Name', '周年巡游至尊通行证-W1-W2 凌霜', '至尊通行证')
for pid in ('280002', '280004', '280005'):
    setf(PK, pid, 'Name', '马戏珍宝罐', '航海珍宝罐')

# ========== #27 角标 key 补齐（值=Pack.Tag 原文，百分比各语言相同） ==========
for pid in ('211172', '207130', '13039', '13042', '13043', '13044', '920116', '920117'):
    L = lines(PK); f = L[row_idx(PK, pid)].split('\t'); tag = f[header(PK)['Tag']]
    assert re.match(r'^\d+%$', tag), (pid, tag)
    text_add('TXT_Pack_Tag_' + pid, tag)

# ========== #13 大富翁通用规则：马戏「魔术宝箱」→ 通用「航海宝箱」（取道具 1206 的 16 语译名） ==========
text_replace('TXT_RuleTips_Content_15018', {
    3: ('魔术宝箱', '航海宝箱'), 4: ('the Magic Chest', "the Voyager's Chest"), 5: ('al Cofre Mágico', 'al Cofre del Viajero'),
    6: ('le Coffre Magique', 'le Coffre du Voyageur'), 7: ('Peti Ajaib', 'Peti Pelayaran'), 8: ('die Zaubertruhe', 'die Reisetruhe'),
    9: ('마술 보물상자', '항해 보물상자'), 10: ('魔術寶箱', '航海寶箱'), 11: ('до Волшебного сундука', 'до Сундука плавания'),
    12: ('Чарівної скрині', 'Скрині плавання'), 13: ('マジック宝箱', '航海の宝箱'), 14: ('il Forziere Magico', 'lo Scrigno del Viaggiatore'),
    15: ('do Magicznej Skrzyni', 'do Skrzyni Odkrywcy'), 16: ('ao Baú Mágico', 'ao Baú do Navegante'),
    17: ("Sihirli Sandık'a", "Denizci Sandığı'na"), 18: ('หีบมายากล', 'หีบสมบัตินักเดินเรือ')})
# ========== #14 预购规则：第三档 14 天 → 12 天（链 860 第三档 288h） ==========
text_replace('TXT_RuleTips_Content_15035', {c: ('14', '12') for c in range(3, 19)})

save()
print('OK', ROOT)
