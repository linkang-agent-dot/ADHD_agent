"""26圣诞极光圣夜馆：门/柱/墙 Skin16 + 地板/墙纸 15 共 5 个 prefab DK 双写（Display_FurnitureSkin + Path_FurnitureSkin），
邀请函图标进 AtlasItmeIcons_P9（照黑五 icon_global_bf_invitation 的 3 段写法，每个命中点后都插）。
改自 黑五黑金门头_20261019/脚本/register_furniture_dk.py（原脚本门与地板同号、图集只认单命中）。
用法: python register_furniture_dk_xmas26.py <client根>
"""
import io, os, re, sys
C = sys.argv[1]; Assets = os.path.join(C, 'Assets')
items = [
    ('Furniture_Column_Skin16', 'Assets/Res/Furniture/Prefabs/Door/Skin16/Furniture_Column_Skin16.prefab', 'Furniture_Column_Skin15'),
    ('Furniture_Door_Skin16', 'Assets/Res/Furniture/Prefabs/Door/Skin16/Furniture_Door_Skin16.prefab', 'Furniture_Door_Skin15'),
    ('Furniture_Wall_Skin16', 'Assets/Res/Furniture/Prefabs/Door/Skin16/Furniture_Wall_Skin16.prefab', 'Furniture_Wall_Skin15'),
    ('FurnitureFloor_15', 'Assets/Res/Furniture/Prefabs/Floor/FurnitureFloor_15.prefab', 'FurnitureFloor_14'),
    ('Wallpaper_15', 'Assets/Res/Furniture/Prefabs/Wallpaper/Wallpaper_15.prefab', 'Wallpaper_14'),
]
def rd(p):
    raw = io.open(p, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in raw else '\n'; return raw.split(nl), nl
def wr(p, L, nl): io.open(p, 'w', encoding='utf-8', newline='').write(nl.join(L))
def guid(rel): return re.search(r'guid: (\w+)', io.open(os.path.join(C, rel + '.meta'), encoding='utf-8').read()).group(1)

dp = os.path.join(Assets, 'Editor/Config/DisplayKey/Display_FurnitureSkin.asset'); L, nl = rd(dp)
for k, rel, _ in items: assert not any(l.strip() == f'- key: {k}' for l in L), ('已存在', k)
i = next(j for j, l in enumerate(L) if l.strip() == '- key: Wallpaper_14')
while i + 1 < len(L) and not L[i + 1].startswith('  - key:') and L[i + 1].startswith('    '): i += 1
block = []
for k, rel, _ in items:
    block += [f'  - key: {k}', '    type: FurnitureSkin', '    desc: ', f'    guid: {guid(rel)}', '    exportCode: 0']
L[i + 1:i + 1] = block; wr(dp, L, nl)

pp = os.path.join(Assets, 'Res/Config/DisplayKey/Path_FurnitureSkin.asset'); L, nl = rd(pp)
for k, rel, a in items:
    dk, da = 'DK_' + k, 'DK_' + a
    assert not any(l.strip() in (f'- {dk}', f'- key: {dk}') for l in L), ('已存在', dk)
    ki = [j for j, l in enumerate(L) if l.strip() == f'- {da}']; assert len(ki) == 1, (da, ki)
    L.insert(ki[0] + 1, L[ki[0]].replace(da, dk))
    vi = [j for j, l in enumerate(L) if l.strip() == f'- key: {da}']; assert len(vi) == 1, (da, vi)
    assert L[vi[0] + 1].strip().startswith('objPath:')
    L[vi[0] + 2:vi[0] + 2] = [L[vi[0]].replace(da, dk), L[vi[0] + 1].split('objPath:')[0] + 'objPath: ' + rel]
keys = [l.strip()[2:] for l in L if re.match(r'^    - DK_', l)]
vals = [l.strip()[7:] for l in L if re.match(r'^    - key: DK_', l)]
assert keys == vals, '下标错位'
wr(pp, L, nl); print('FurnitureSkin DK ok, Path keys==values', len(keys))

ap = os.path.join(Assets, 'Res/UI/Spirits/ItemIcons/AtlasItmeIcons_P9.spriteatlas'); L, nl = rd(ap)
sp, anc = 'icon_global_xmas26_invitation', 'icon_global_bf_invitation'
g_new = guid(f'Assets/Res/UI/Spirits/ItemIcons/New/{sp}.png'); g_anc = guid(f'Assets/Res/UI/Spirits/ItemIcons/New/{anc}.png')
assert not any(g_new in l or l.strip() == f'- {sp}' for l in L), '图集已有'
n = 0
for j in range(len(L) - 1, -1, -1):
    l = L[j]
    if g_anc in l or l.strip() == f'- {anc}':
        L.insert(j + 1, l.replace(g_anc, g_new).replace(anc, sp)); n += 1
assert n == 4, n
wr(ap, L, nl); print('atlas ok', sp, g_new, 'inserted', n)
