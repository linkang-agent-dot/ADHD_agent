"""26圣诞拜访礼包（门头=极光圣夜馆 Skin16 / 地板墙纸 15）配置：照黑五 105609 整套克隆（源 = 工作区当前 tsv，即 df tip）。
拜访奖励按用户 12-16 选 A：先发航海罗盘 1057 占位（打飞艇冰晶炮弹 9820091 进 df 后另提小 MR 换）。
用法: python xmas26_door_cfg.py <worktree根>
"""
import io, os, sys
WT = sys.argv[1]; T = os.path.join(WT, 'gdconfig', 'tsv')
NAME, INV, YUE, SRCDESC = '极光圣夜馆', '圣诞邀请函', '圣诞之约', '圣诞活动获取'
AO, VP, GRP, PACK, RULE, TC = '105610', '5611', '11', '211174', '16090', '1520'
OB_INV, OB_BOOK = '101147', '101146'
FS_DOOR, FS_FLOOR, FS_WP = '1001016', '2001021', '3001017'
IT_INV, IT_DOOR, IT_FLOOR, IT_WP = '1283', '152039', '152040', '152041'
RG_STAGE, RG_VISIT, COMPASS = '10561101', '10561102', '1057'

def load(t):
    raw = io.open(os.path.join(T, t + '.tsv'), encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in raw else '\n'
    return raw.split(nl), nl
def save(t, L, nl): io.open(os.path.join(T, t + '.tsv'), 'w', encoding='utf-8', newline='').write(nl.join(L))
def ids(L): return [l.split('\t')[0] for l in L]
def row(L, k):
    i = [j for j, l in enumerate(L) if l.split('\t')[0] == str(k)]; assert len(i) == 1, (k, i); return i[0]
def insert_sorted(L, c):
    new = int(c[0]); assert str(new) not in ids(L), ('ID 已占用', new)
    best = max((i for i, l in enumerate(L) if l.split('\t')[0].isdigit() and int(l.split('\t')[0]) < new), key=lambda i: int(L[i].split('\t')[0]))
    L.insert(best + 1, '\t'.join(c))
def clone(t, pairs):
    L, nl = load(t)
    for old, new, ch in pairs:
        c = L[row(L, old)].split('\t'); c[0] = str(new)
        for k, v in ch.items(): c[k] = v
        insert_sorted(L, c)
    save(t, L, nl); print('ok', t, [p[1] for p in pairs])

# 1 家具皮肤（0 基列：1 名 3 图标 8/9/10 门柱墙 11 地板/墙纸 14 图鉴TC 15 来源 18 礼包）
common = {1: NAME, 14: TC, 15: SRCDESC, 18: PACK}
clone('FurnitureSkin__FurnitureSkin', [
    ('1001015', FS_DOOR, {**common, 3: 'DK_icon_jiaju_xmas26_3', 8: 'DK_Furniture_Door_Skin16', 9: 'DK_Furniture_Column_Skin16', 10: 'DK_Furniture_Wall_Skin16'}),
    ('2001020', FS_FLOOR, {**common, 3: 'DK_icon_jiaju_xmas26_1', 11: 'DK_FurnitureFloor_15'}),
    ('3001016', FS_WP, {**common, 3: 'DK_icon_jiaju_xmas26_2', 11: 'DK_Wallpaper_15'})])
# 2 图鉴展示时间：与拜访活动 iGame 窗口一致 12-17 起 14 天
clone('TimeCycle__TimeCycle', [('1519', TC, {1: f'活动-26圣诞节-门头装扮展示({NAME})-2026/12/17 UTC 0点开，持续14天', 5: '2026-12-17 00:00:00', 7: '13d23h59m59s'})])
# 3 获取途径（6 列图标用圣诞活动图标）
clone('ItemObtain__ItemObtain', [
    ('100593', OB_INV, {1: f'26圣诞-拜访礼包({INV})', 5: AO, 6: 'DK_img_Activity_ice_Christmas_icon_4', 7: NAME}),
    ('101119', OB_BOOK, {1: '装潢图鉴-26圣诞-拜访礼包', 5: AO, 6: 'DK_img_Activity_ice_Christmas_icon_4', 7: NAME})])
# 4 道具
clone('Item__Item', [
    ('1244', IT_INV, {1: INV, 3: f'持有邀请函拜访拥有【{NAME}】装扮的酒馆，可获得额外奖励！', 10: OB_INV, 20: 'DK_icon_global_xmas26_invitation'})]
    + [(o, n, {1: f'{NAME}（{part}）', 2: '节庆-26圣诞节', 3: f'使用后可获得{part}：{NAME}', 8: skin, 10: OB_BOOK, 20: icon})
       for o, n, part, skin, icon in [('152036', IT_DOOR, '横梁', FS_DOOR, 'DK_icon_jiaju_xmas26_3'),
                                      ('152037', IT_FLOOR, '地板', FS_FLOOR, 'DK_icon_jiaju_xmas26_1'),
                                      ('152038', IT_WP, '墙纸', FS_WP, 'DK_icon_jiaju_xmas26_2')]])
# 5 礼包
clone('Pack__Pack', [('211173', PACK, {2: f'26圣诞节-拜访门头礼包99.99({NAME})', 11: VP, 13: PACK,
                                       25: 'DK_icon_jiaju_xmas26_3', 27: 'DK_icon_jiaju_xmas26_3', 35: NAME,
                                       36: f'<color=#FFE9C2>入手{NAME}横梁、地板与墙纸，焕新你的节日酒馆！</color>'})])
# 6 奖励：礼包 5 行（照 211173 组 16151082~86）+ 拜访奖励两组（罗盘 1057 占位，照 10560901/02 写法）
L, nl = load('Reward__Reward')
for g in (PACK, RG_STAGE, RG_VISIT): assert not any(l.split('\t')[1:2] == [g] for l in L), ('group exists', g)
src = [L[row(L, r)].split('\t') for r in range(16151082, 16151087)]
assert all(c[1] == '211173' for c in src), [c[1] for c in src]
swap = {'152036': (IT_DOOR, f'{NAME}（横梁）'), '152037': (IT_FLOOR, f'{NAME}（地板）'), '152038': (IT_WP, f'{NAME}（墙纸）')}
for n, c in enumerate(src, 1):
    c = list(c); o = c[0]; rid = '161512%02d' % n
    c = [rid if (k != 1 and v == o) else v for k, v in enumerate(c)]; c[0] = rid; c[1] = PACK
    if c[3] in swap: c[3], c[4] = swap[c[3]]
    c = [v.replace('26黑五节', '26圣诞节') for v in c]
    insert_sorted(L, c)
for rid, num in ((RG_STAGE, '5'), (RG_VISIT, '1')):
    c = L[row(L, '10560901')].split('\t'); o = c[0]
    c = [rid if v == o else v for v in c]; c[3] = COMPASS; c[4] = '航海罗盘'; c[5] = num; c[11] = '26圣诞节-拜访奖励'
    insert_sorted(L, c)
save('Reward__Reward', L, nl); print('ok Reward')
# 7 拜访礼包 + 阶段奖励
clone('ActvVisitPack__ActvVisitPack', [('5610', VP, {1: f'26圣诞节-拜访({NAME})', 2: PACK, 3: GRP, 4: IT_INV, 6: RG_VISIT,
    7: f'活动期间，每天可领取一份<color=#5C9729>{INV}</color>。拜访拥有<color=#5C9729>{NAME}</color>装扮的酒馆，可获得额外奖励！',
    8: 'DK_img_Activity_xmas26_visit_pack'})])
L, nl = load('ActvVisitPack__ActvVisitPackReward')
for rid, need in [('161', '10'), ('162', '20'), ('163', '30'), ('164', '50')]:
    insert_sorted(L, [rid, GRP, '333', need, '1', RG_STAGE])
save('ActvVisitPack__ActvVisitPackReward', L, nl); print('ok VisitPackReward 161-164')
# 8 规则
L, nl = load('RuleTips__RuleTips'); c = L[row(L, '16086')].split('\t')
c = [v.replace('黑五之约', YUE).replace('黑五邀请函', INV).replace('黑金名品大厦', NAME) for v in c]; c[0] = RULE
assert not any('黑五' in v or '黑金' in v for v in c), c; insert_sorted(L, c); save('RuleTips__RuleTips', L, nl); print('ok RuleTips', RULE)
# 9 活动（TC=0 走 iGame；挂圣诞狂欢组 10024）
L, nl = load('ActvOnline__ActvOnline'); c = L[row(L, '105609')].split('\t')
assert c[4] == '5610' and c[13] == '16086', (c[4], c[13])
c[0] = AO; c[1] = f'26圣诞节-拜访礼包(门头={NAME};奖励=航海罗盘1057占位;iGame控时)'; c[2] = YUE; c[4] = VP; c[13] = RULE
c[21] = 'DK_icon_global_xmas26_invitation'; c[22] = 'DK_img_Activity_xmas26_visit_bg'; c[33] = COMPASS; c[38] = '10024'
insert_sorted(L, c); save('ActvOnline__ActvOnline', L, nl); print('ok ActvOnline', AO)
