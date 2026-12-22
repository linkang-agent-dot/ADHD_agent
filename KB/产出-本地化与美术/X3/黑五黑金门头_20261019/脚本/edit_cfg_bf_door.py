"""黑五拜访门头礼包（黑金名品大厦 / Skin14）配置：照万圣拜访门头礼包终版（origin/dev_festival）整套克隆到目标工作区 tsv。
用法: python edit_cfg_bf_door.py <worktree根>
源行一律从 origin/dev_festival 取（11 月分支没有万圣终版），新行插到目标文件里「id 比它小的最大那行」之后。
ID 已在 dev/df/df11/qa/master/黑五分支 六个分支查过全空（10-19）。
依赖（MR 里写明）：黑五钥匙 1242、活动组 168 只在 feature/blackfriday-202611，需先进 dev_festival_11。
"""
import io, os, re, subprocess, sys

WT = sys.argv[1]; T = os.path.join(WT, 'gdconfig', 'tsv')
SRC = 'origin/dev_festival'
NAME = '黑金名品大厦'; INV = '黑五邀请函'; YUE = '黑五之约'; SRCDESC = '黑五活动获取'

def src_rows(t):
    s = subprocess.run(['git', '-C', WT, 'show', f'{SRC}:gdconfig/tsv/{t}.tsv'], capture_output=True).stdout.decode('utf-8')
    return {l.rstrip('\r').split('\t')[0]: l.rstrip('\r').split('\t') for l in s.split('\n') if l}
def load(t):
    raw = io.open(os.path.join(T, t + '.tsv'), encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in raw else '\n'
    return raw.split(nl), nl
def save(t, L, nl): io.open(os.path.join(T, t + '.tsv'), 'w', encoding='utf-8', newline='').write(nl.join(L))
def ids(L): return [l.split('\t')[0] for l in L]
def insert_sorted(L, row):
    new = int(row[0]); assert str(new) not in ids(L), ('ID 已占用', new)
    best = max((i for i, l in enumerate(L) if l.split('\t')[0].isdigit() and int(l.split('\t')[0]) < new), key=lambda i: int(L[i].split('\t')[0]))
    L.insert(best + 1, '\t'.join(row))
def clone(t, pairs):
    S = src_rows(t); L, nl = load(t)
    for old, new, ch in pairs:
        c = list(S[str(old)]); c[0] = str(new)
        for k, v in ch.items(): c[k] = v
        insert_sorted(L, c)
    save(t, L, nl); print('ok', t, [p[1] for p in pairs])

# 1 家具皮肤
common = {1: NAME, 14: '1519', 15: SRCDESC, 17: '510', 18: '211173'}
clone('FurnitureSkin__FurnitureSkin', [
    (1001014, 1001015, {**common, 3: 'DK_icon_jiaju_bf26_3', 8: 'DK_Furniture_Door_Skin14', 9: 'DK_Furniture_Column_Skin14', 10: 'DK_Furniture_Wall_Skin14'}),
    (2001019, 2001020, {**common, 3: 'DK_icon_jiaju_bf26_1', 11: 'DK_FurnitureFloor_14'}),
    (3001015, 3001016, {**common, 3: 'DK_icon_jiaju_bf26_2', 11: 'DK_Wallpaper_14'})])
# 2 图鉴展示时间：排期 3765 = 段3 11-20 上线，7 天
clone('TimeCycle__TimeCycle', [(1518, 1519, {1: f'活动-26黑五节-门头装扮展示({NAME})-2026/11/20 UTC 0点开，持续7天', 5: '2026-11-20 00:00:00', 7: '6d23h59m59s'})])
# 3 获取途径
clone('ItemObtain__ItemObtain', [
    (100590, 100593, {1: f'26黑五-拜访礼包({INV})', 5: '105609', 7: NAME}),
    (101118, 101119, {1: '装潢图鉴-26黑五-拜访礼包', 5: '105609', 7: NAME})])
# 4 道具
clone('Item__Item', [
    (1240, 1244, {1: INV, 3: f'持有邀请函拜访拥有【{NAME}】装扮的酒馆，可获得额外奖励！', 10: '100593', 20: 'DK_icon_global_bf_invitation'})]
    + [(o, n, {1: f'{NAME}（{part}）', 2: '节庆-26黑五节', 3: f'使用后可获得{part}：{NAME}', 8: skin, 10: '101119', 20: icon})
       for o, n, part, skin, icon in [(152033, 152036, '横梁', '1001015', 'DK_icon_jiaju_bf26_3'),
                                      (152034, 152037, '地板', '2001020', 'DK_icon_jiaju_bf26_1'),
                                      (152035, 152038, '墙纸', '3001016', 'DK_icon_jiaju_bf26_2')]])
# 5 礼包
clone('Pack__Pack', [(211172, 211173, {2: f'26黑五节-拜访门头礼包99.99({NAME})', 11: '5610', 13: '211173',
                                       25: 'DK_icon_jiaju_bf26_3', 27: 'DK_icon_jiaju_bf26_3', 35: NAME,
                                       36: f'<color=#FFE9C2>入手{NAME}横梁、地板与墙纸，焕新你的庆典酒馆！</color>'})])
# 6 奖励：礼包 5 行 + 拜访奖励 2 组（黑五钥匙 1242）
S = src_rows('Reward__Reward'); L, nl = load('Reward__Reward')
plan = [(16151065, 16151082, '211173', '152036', f'{NAME}（横梁）'), (16151066, 16151083, '211173', '152037', f'{NAME}（地板）'),
        (16151067, 16151084, '211173', '152038', f'{NAME}（墙纸）'), (16151068, 16151085, '211173', None, None),
        (16151069, 16151086, '211173', None, None), (16151080, 16151087, '2097', '1242', '黑五钥匙'), (16151081, 16151088, '2098', '1242', '黑五钥匙')]
for old, new, grp, item, desc in plan:
    c = list(S[str(old)]); o = c[0]; c[0] = str(new); c[1] = grp
    if item: c[3] = item; c[4] = desc
    c = [str(new) if (k > 1 and v == o) else v.replace('26万圣节', '26黑五节') for k, v in enumerate(c)]
    insert_sorted(L, c)
save('Reward__Reward', L, nl); print('ok Reward', [p[1] for p in plan])
# 7 拜访礼包 + 阶段奖励（组 9 → 10）
clone('ActvVisitPack__ActvVisitPack', [(5609, 5610, {1: f'26黑五节-拜访({NAME})', 2: '211173', 3: '10', 4: '1244', 6: '2098',
                                                     8: 'DK_img_Activity_bf_visit_pack'})])
L, nl = load('ActvVisitPack__ActvVisitPack'); i = ids(L).index('5610'); c = L[i].split('\t')
c[7] = c[7].replace('万圣邀请函', INV).replace('南瓜糖果屋', NAME); assert INV in c[7] and NAME in c[7]; L[i] = '\t'.join(c); save('ActvVisitPack__ActvVisitPack', L, nl)
SR = src_rows('ActvVisitPack__ActvVisitPackReward'); L, nl = load('ActvVisitPack__ActvVisitPackReward')
for o, n in [(153, 157), (154, 158), (155, 159), (156, 160)]:
    c = list(SR[str(o)]); assert c[1] == '9' and c[5] == '2095'; c[0] = str(n); c[1] = '10'; c[5] = '2097'; insert_sorted(L, c)
save('ActvVisitPack__ActvVisitPackReward', L, nl); print('ok VisitPackReward 157-160')
# 8 规则说明
SRT = src_rows('RuleTips__RuleTips'); L, nl = load('RuleTips__RuleTips')
c = [v.replace('万圣之约', YUE).replace('万圣邀请函', INV).replace('南瓜糖果屋', NAME) for v in SRT['16072']]; c[0] = '16086'
assert not any('万圣' in v or '南瓜' in v for v in c), c; insert_sorted(L, c); save('RuleTips__RuleTips', L, nl); print('ok RuleTips 16086')
# 9 拜访活动（时间走 iGame 部署，TC=0；挂黑五活动组 168）
SA = src_rows('ActvOnline__ActvOnline'); c = list(SA['105608'])
assert c[33] == '1234|1057' and c[38] == '149' and c[13] == '16072', (c[13], c[33], c[38])
c[0] = '105609'; c[1] = f'26黑五节-拜访礼包(门头={NAME})'; c[2] = YUE; c[4] = '5610'; c[13] = '16086'
c[21] = 'DK_icon_global_bf_invitation'; c[22] = 'DK_img_Activity_bf_visit_bg'; c[33] = '1242|1057'; c[38] = '168'
L, nl = load('ActvOnline__ActvOnline'); insert_sorted(L, c); save('ActvOnline__ActvOnline', L, nl); print('ok ActvOnline 105609')
