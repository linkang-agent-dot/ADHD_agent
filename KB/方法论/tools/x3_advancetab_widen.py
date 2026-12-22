# -*- coding: utf-8 -*-
"""x3_advancetab_widen.py — 把「传说/至尊」两档页签 AdvanceTab 加宽到 420（同福箱 1ba1f65 配方）。
用法: python -X utf8 x3_advancetab_widen.py <prefab路径> <AdvanceTab 节点路径后缀，如 MainContent/AdvanceTab>
改：整组 sizeDelta→420x73；Base/Advance 两半 LayoutElement preferredWidth→210；两半底图+Select 图→Sliced/关 PreserveAspect/PPU×4；Lock 不动。
改完在 Unity 里实排各语种品质名验证单行（见 KB GUI 知识「同款控件散落多个 prefab」）。"""
import sys; sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
from x3_prefab_yaml_edit import Prefab, GUIDS
path = sys.argv[1]; node = sys.argv[2]
P = Prefab(path, backup=False)
rt = P.find_rt(node)
P.setf(rt, 'm_SizeDelta', P.V(420, 73))
n_img = n_le = 0
for half in P.children(rt):
    hname = P.name(P.go_of(half))
    if hname not in ('Base', 'Advance'):
        continue
    targets = [half] + [c for c in P.children(half) if P.name(P.go_of(c)) == 'Select']
    for r in targets:
        for c in P.comps(P.go_of(r)):
            b = P.block(c)
            if P.kind(c) != '114':
                continue
            if GUIDS['LayoutElement'] in b and r == half:
                P.setf(c, 'm_PreferredWidth', 210); n_le += 1
            elif 'm_Sprite:' in b:
                P.setf(c, 'm_Type', 1); P.setf(c, 'm_PreserveAspect', 0); P.setf(c, 'm_PixelsPerUnitMultiplier', 4); n_img += 1
assert n_le == 2 and n_img == 4, (n_le, n_img)
P.check(); P.save()
print('widened', n_le, 'LayoutElements,', n_img, 'Images')
