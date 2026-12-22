# -*- coding: utf-8 -*-
"""把 6 张圣诞铭牌道具图标登记进 AtlasItmeIcons_P10（packables / RenderDataKeys / PackedSprites / NamesToIndex 四块各追加）。
NewExtra 属 AtlasItmeIcons 分页族 scope，pre-commit 第 14 道 atlas-paging 闸要求新图必须在某页。P10 现 12 张 256 图，余量足。
用法：python atlas_p10_add.py <worktree根>
"""
import glob, io, os, re, sys

WT = sys.argv[1]
p = os.path.join(WT, 'client/Assets/Res/UI/Spirits/ItemIcons/AtlasItmeIcons_P10.spriteatlas')
t = io.open(p, encoding='utf-8', newline='').read()
assert '\r\n' not in t
items = []
for f in sorted(glob.glob(os.path.join(WT, 'client/Assets/Res/UI/Spirits/ItemIcons/NewExtra/icon_global_xmastitle_*.png'))):
    g = re.search(r'(?m)^guid: (\w+)', io.open(f + '.meta', encoding='utf-8').read()).group(1)
    assert g not in t
    items.append((os.path.splitext(os.path.basename(f))[0], g))
assert len(items) == 6, items
L = t.split('\n')
def ins(anchor, new):
    assert L.count(anchor) == 1, anchor
    i = L.index(anchor)
    L[i:i] = new
ins('    bindAsDefault: 0', [f'    - {{fileID: 21300000, guid: {g}, type: 3}}' for _, g in items])
ins('  m_MasterAtlas: {fileID: 0}', [f'    - {g}: 21300000' for _, g in items])
ins('  m_PackedSpriteNamesToIndex:', [f'  - {{fileID: 21300000, guid: {g}, type: 3}}' for _, g in items])
ins('  m_RenderDataMap: {}', [f'  - {n}' for n, _ in items])
io.open(p, 'w', encoding='utf-8', newline='').write('\n'.join(L))
print('ok', items)
