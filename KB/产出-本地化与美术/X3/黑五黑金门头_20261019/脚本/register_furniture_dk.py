"""门头一套 5 个 prefab DK（门/柱/墙/地板/墙纸）手工双写 Display_FurnitureSkin + Path_FurnitureSkin，
外加一张道具图标进 AtlasItmeIcons（三块）。x3_dk_register.py 只管 png，prefab 走这里。
用法: python register_furniture_dk.py <client根> <N> <锚点N> [atlas_sprite名 atlas锚sprite名]
  例: python register_furniture_dk.py C:/x3-wt-bfdoor/client 14 12 icon_global_bf_invitation icon_global_anniversary_invitation
规则：Display 在锚点组最后一条之后追加；Path 的 keys 段 / values 段各自插在同名锚点 DK 之后（下标同步）；guid 取各 prefab 的 .meta。
"""
import io, os, re, sys

C, N, A = sys.argv[1], sys.argv[2], sys.argv[3]
Assets = os.path.join(C, 'Assets')
items = [  # (Display key, Path objPath, 锚点 key)
    (f'Furniture_Column_Skin{N}', f'Assets/Res/Furniture/Prefabs/Door/Skin{N}/Furniture_Column_Skin{N}.prefab', f'Furniture_Column_Skin{A}'),
    (f'Furniture_Door_Skin{N}', f'Assets/Res/Furniture/Prefabs/Door/Skin{N}/Furniture_Door_Skin{N}.prefab', f'Furniture_Door_Skin{A}'),
    (f'Furniture_Wall_Skin{N}', f'Assets/Res/Furniture/Prefabs/Door/Skin{N}/Furniture_Wall_Skin{N}.prefab', f'Furniture_Wall_Skin{A}'),
    (f'FurnitureFloor_{N}', f'Assets/Res/Furniture/Prefabs/Floor/FurnitureFloor_{N}.prefab', f'FurnitureFloor_{A}'),
    (f'Wallpaper_{N}', f'Assets/Res/Furniture/Prefabs/Wallpaper/Wallpaper_{N}.prefab', f'Wallpaper_{A}'),
]
def rd(p):
    raw = io.open(p, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in raw else '\n'; return raw.split(nl), nl
def wr(p, L, nl): io.open(p, 'w', encoding='utf-8', newline='').write(nl.join(L))
def guid(rel): return re.search(r'guid: (\w+)', io.open(os.path.join(C, rel + '.meta'), encoding='utf-8').read()).group(1)

# Display：锚点组最后一个条目（Wallpaper_A）之后整体追加
dp = os.path.join(Assets, 'Editor/Config/DisplayKey/Display_FurnitureSkin.asset'); L, nl = rd(dp)
for k, rel, _ in items: assert not any(l.strip() == f'- key: {k}' for l in L), ('已存在', k)
i = next(j for j, l in enumerate(L) if l.strip() == f'- key: {items[-1][2]}')
while i + 1 < len(L) and not L[i + 1].startswith('  - key:') and L[i + 1].startswith('    '): i += 1
block = []
for k, rel, _ in items:
    block += [f'  - key: {k}', '    type: FurnitureSkin', '    desc: ', f'    guid: {guid(rel)}', '    exportCode: 0']
L[i + 1:i + 1] = block; wr(dp, L, nl)

# Path：keys 段 `    - DK_x` 与 values 段 `    - key: DK_x` + `      objPath:` 各插在同名锚点之后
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
wr(pp, L, nl)
print('FurnitureSkin DK ok, Path keys==values', len(keys))

# 图集
if len(sys.argv) > 5:
    sp, anc = sys.argv[4], sys.argv[5]
    ap = os.path.join(Assets, 'Res/UI/Spirits/ItemIcons/AtlasItmeIcons.spriteatlas'); L, nl = rd(ap)
    g_new = guid(f'Assets/Res/UI/Spirits/ItemIcons/{sp}.png'); g_anc = guid(f'Assets/Res/UI/Spirits/ItemIcons/{anc}.png')
    assert not any(g_new in l or l.strip() == f'- {sp}' for l in L), '图集已有'
    for pat, mk in [(lambda l: l.strip() == f'- {g_anc}: 21300000', lambda l: l.replace(g_anc, g_new)),
                    (lambda l: f'guid: {g_anc}' in l and 'fileID: 21300000' in l, lambda l: l.replace(g_anc, g_new)),
                    (lambda l: l.strip() == f'- {anc}', lambda l: l.replace(anc, sp))]:
        hit = [j for j, l in enumerate(L) if pat(l)]; assert len(hit) == 1, hit
        L.insert(hit[0] + 1, mk(L[hit[0]]))
    wr(ap, L, nl); print('atlas ok', sp, g_new)
