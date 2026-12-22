# -*- coding: utf-8 -*-
"""X3 铭牌通用落库 + DK 注册（手写；x3_dk_register.py 会把文件改名成 DK 去前缀，不合 NP_<id>_<v>.png 惯例）。
（2026-10-16 由 KB/产出-数值设计/X3_联盟总动员/数值/register_regatta_nameplates.py 泛化）

用法：python x3_nameplate_register.py <worktree根> <x3_nameplate_build.py 的输出目录> --label 万圣福箱榜 --anchor 208 [--meta-tpl 108]
  --label    Display desc 前缀：「铭牌-<label>·<name>」
  --anchor   目标分支上现有最后一套铭牌 ID（新条目插在它的块后面；先 grep 目标分支确认）
  --meta-tpl 抄哪套现役件的 meta（默认 108），只换 guid/spriteID/spriteBorder
做什么（幂等：已存在的 meta 不覆盖 guid，只改 spriteBorder；条目已在就跳过）：
1. 拷 NP_<id>_{self,other,map}.png 到 client/Assets/Res/UI/Chat/Sprite/Nameplate/，写 meta
   （self=量出的 border；other=self 左右互换；map=量出的 map border）
2. Display_MiscIcons：np_<id> / np_<id>_other / np_<id>_map，exportCode: 1（代码拼 DK 名取图，必须进 DisplayKeyConfig 常量才在有效集里）
3. Path_MiscIcons：keys 段 + values 段在 DK_np_<anchor>_other 之后同位插入（按名字序：id, id_map, id_other）
4. DisplayKeyConfig.cs：DK_np_<anchor>_other 常量后追加
5. NameplateAtlas.spriteatlas：三块登记（锚 = NP_<anchor>_self）
NameplateDeco.cs 三张表不在这里改（要手写注释），数值看 nameplate_metrics.json。
"""
import argparse
import io
import json
import os
import re
import shutil
import sys
import uuid

ap = argparse.ArgumentParser()
ap.add_argument('wt'); ap.add_argument('src')
ap.add_argument('--label', required=True); ap.add_argument('--anchor', required=True)
ap.add_argument('--meta-tpl', default='108')
A = ap.parse_args()
WT, SRC, AN = A.wt, A.src, A.anchor
C = os.path.join(WT, 'client')
NPDIR = os.path.join(C, 'Assets/Res/UI/Chat/Sprite/Nameplate')
OBJ = 'Assets/Res/UI/Chat/Sprite/Nameplate'
DISP = os.path.join(C, 'Assets/Editor/Config/DisplayKey/Display_MiscIcons.asset')
PATH = os.path.join(C, 'Assets/Res/Config/DisplayKey/Path_MiscIcons.asset')
CONST = os.path.join(C, 'Assets/Scripts/Config/DisplayKeyConfig.cs')
ATLAS = os.path.join(NPDIR, 'NameplateAtlas.spriteatlas')
M = json.load(io.open(os.path.join(SRC, 'nameplate_metrics.json'), encoding='utf-8'))
IDS = sorted(M, key=int)
VARS = [('self', '', 'NP_{}_self'), ('map', '_map', 'NP_{}_map'), ('other', '_other', 'NP_{}_other')]  # Path 段按名字序


def rd(p):
    d = io.open(p, encoding='utf-8', newline='').read()
    return d, ('\r\n' if '\r\n' in d else '\n')


def wr(p, s):
    io.open(p, 'w', encoding='utf-8', newline='').write(s)


def esc(s):  # Unity YAML 的 desc 用 \uXXXX 转义
    return '"' + ''.join(ch if ord(ch) < 128 else '\\u%04X' % ord(ch) for ch in s) + '"'


guids = {}
for tid in IDS:
    m = M[tid]
    sb = m['self_border']
    borders = {'self': sb, 'other': [sb[2], sb[1], sb[0], sb[3]], 'map': m['map_border']}
    for v, _, pat in VARS:
        name = pat.format(tid)
        png, meta = os.path.join(NPDIR, name + '.png'), os.path.join(NPDIR, name + '.png.meta')
        shutil.copyfile(os.path.join(SRC, name + '.png'), png)
        if os.path.exists(meta):
            t, _ = rd(meta)
        else:
            t, _ = rd(os.path.join(NPDIR, f'NP_{A.meta_tpl}_{v}.png.meta'))
            t = re.sub(r'^guid: \w+', 'guid: ' + uuid.uuid4().hex, t, count=1, flags=re.M)
            t = re.sub(r'spriteID: \w+', 'spriteID: ' + uuid.uuid4().hex, t, count=1)
        x, y, z, w = borders[v]
        t = re.sub(r'spriteBorder: \{[^}]*\}', f'spriteBorder: {{x: {x}, y: {y}, z: {z}, w: {w}}}', t, count=1)
        wr(meta, t)
        guids[(tid, v)] = re.search(r'^guid: (\w+)', t, re.M).group(1)

# Display_MiscIcons：np_<anchor>_map 条目后插入
d, nl = rd(DISP)
if f'key: np_{IDS[0]}' not in d:
    blk = []
    for tid in IDS:
        cn = M[tid]['name']
        for v, suf, _ in [('self', '', 0), ('other', '_other', 0), ('map', '_map', 0)]:
            desc = f'铭牌-{A.label}·{cn}' + {'self': '', 'other': '-他人', 'map': '（大地图）'}[v]
            blk += [f'  - key: np_{tid}{suf}', '    type: MiscIcons', f'    desc: {esc(desc)}',
                    f'    guid: {guids[(tid, v)]}', '    exportCode: 1']
    lines = d.split(nl)
    i = lines.index(f'  - key: np_{AN}_map')
    j = i + 1
    while j < len(lines) and not lines[j].startswith('  - key:'):
        j += 1
    lines[j:j] = blk
    wr(DISP, nl.join(lines))

# Path_MiscIcons：两段同位
d, nl = rd(PATH)
if f'DK_np_{IDS[0]}' not in d:
    lines = d.split(nl)
    k = lines.index(f'    - DK_np_{AN}_other')
    keys = [f'    - DK_np_{tid}{suf}' for tid in IDS for _, suf, _ in VARS]
    lines[k + 1:k + 1] = keys
    vk = lines.index(f'    - key: DK_np_{AN}_other')
    vals = []
    for tid in IDS:
        for _, suf, pat in VARS:
            vals += [f'    - key: DK_np_{tid}{suf}', f'      objPath: {OBJ}/{pat.format(tid)}.png']
    lines[vk + 2:vk + 2] = vals
    wr(PATH, nl.join(lines))

# DisplayKeyConfig.cs
d, nl = rd(CONST)
if f'DK_np_{IDS[0]} ' not in d:
    lines = d.split(nl)
    k = next(i for i, l in enumerate(lines) if f'public const string DK_np_{AN}_other ' in l)
    ind = lines[k][:len(lines[k]) - len(lines[k].lstrip())]
    lines[k + 1:k + 1] = [f'{ind}public const string DK_np_{tid}{suf} = "DK_np_{tid}{suf}";' for tid in IDS for _, suf, _ in VARS]
    wr(CONST, nl.join(lines))

# NameplateAtlas：三块（锚 = NP_<anchor>_self 那三行）
d, nl = rd(ATLAS)
ganc = re.search(r'^guid: (\w+)', rd(os.path.join(NPDIR, f'NP_{AN}_self.png.meta'))[0], re.M).group(1)
lines = d.split(nl)
new = [guids[(tid, v)] for tid in IDS for v, _, _ in VARS]
names = [pat.format(tid) for tid in IDS for _, _, pat in VARS]
if not any(new[0] in l for l in lines):
    a1 = lines.index(f'    - {ganc}: 21300000')
    lines[a1 + 1:a1 + 1] = [f'    - {g}: 21300000' for g in new]
    a2 = lines.index(f'  - {{fileID: 21300000, guid: {ganc}, type: 3}}')
    lines[a2 + 1:a2 + 1] = [f'  - {{fileID: 21300000, guid: {g}, type: 3}}' for g in new]
    a3 = lines.index(f'  - NP_{AN}_self')
    lines[a3 + 1:a3 + 1] = [f'  - {n}' for n in names]
    wr(ATLAS, nl.join(lines))
print('ok', len(IDS), 'sets ->', NPDIR)
