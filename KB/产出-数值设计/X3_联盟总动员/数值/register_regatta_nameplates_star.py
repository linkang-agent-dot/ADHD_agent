# -*- coding: utf-8 -*-
"""公会远航赛铭牌 126「远航之星」落库（复制自 register_regatta_nameplates.py，锚点由 207 改为 125；2026-10-19）。
原说明：公会远航赛铭牌 120~125 落库 + DK 注册（手写；x3_dk_register.py 会把文件改名成 DK 去前缀，不合 NP_<id>_<v>.png 惯例）。
用法：python register_regatta_nameplates.py <worktree根> <build_regatta_nameplates.py 的输出目录>
做什么（幂等：已存在的 meta 不覆盖 guid，只改 spriteBorder；条目已在就跳过）：
1. 拷 NP_<id>_{self,other,map}.png 到 client/Assets/Res/UI/Chat/Sprite/Nameplate/，meta 抄 NP_207_* 换 guid/spriteID、写 spriteBorder
   （self=量出的 border；other=self 左右互换；map=量出的 map border）
2. Display_MiscIcons：np_<id> / np_<id>_other / np_<id>_map，exportCode: 1（代码拼 DK 名取图，必须进 DisplayKeyConfig 常量才在有效集里）
3. Path_MiscIcons：keys 段 + values 段在 DK_np_207_other 之后同位插入（按名字序：id, id_map, id_other）
4. DisplayKeyConfig.cs：DK_np_207_other 常量后追加 18 个 const
5. NameplateAtlas.spriteatlas：三块登记
"""
import io
import json
import os
import re
import shutil
import sys
import uuid

WT, SRC = sys.argv[1], sys.argv[2]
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
            t, _ = rd(os.path.join(NPDIR, f'NP_125_{v}.png.meta'))
            t = re.sub(r'^guid: \w+', 'guid: ' + uuid.uuid4().hex, t, count=1, flags=re.M)
            t = re.sub(r'spriteID: \w+', 'spriteID: ' + uuid.uuid4().hex, t, count=1)
        x, y, z, w = borders[v]
        t = re.sub(r'spriteBorder: \{[^}]*\}', f'spriteBorder: {{x: {x}, y: {y}, z: {z}, w: {w}}}', t, count=1)
        wr(meta, t)
        guids[(tid, v)] = re.search(r'^guid: (\w+)', t, re.M).group(1)

# Display_MiscIcons：np_207_map 条目后插入
d, nl = rd(DISP)
if 'key: np_126' not in d:
    blk = []
    for tid in IDS:
        cn = M[tid]['name']
        for v, suf, _ in [('self', '', 0), ('other', '_other', 0), ('map', '_map', 0)]:
            desc = f'铭牌-公会远航赛·{cn}' + {'self': '', 'other': '-他人', 'map': '（大地图）'}[v]
            blk += [f'  - key: np_{tid}{suf}', '    type: MiscIcons', f'    desc: {esc(desc)}',
                    f'    guid: {guids[(tid, v)]}', '    exportCode: 1']
    lines = d.split(nl)
    i = lines.index('  - key: np_125_map')
    j = i + 1
    while j < len(lines) and not lines[j].startswith('  - key:'):
        j += 1
    lines[j:j] = blk
    wr(DISP, nl.join(lines))

# Path_MiscIcons：两段同位
d, nl = rd(PATH)
if 'DK_np_126' not in d:
    lines = d.split(nl)
    k = lines.index('    - DK_np_125_other')
    keys = [f'    - DK_np_{tid}{suf}' for tid in IDS for _, suf, _ in VARS]
    lines[k + 1:k + 1] = keys
    vk = lines.index('    - key: DK_np_125_other')
    vals = []
    for tid in IDS:
        for _, suf, pat in VARS:
            vals += [f'    - key: DK_np_{tid}{suf}', f'      objPath: {OBJ}/{pat.format(tid)}.png']
    lines[vk + 2:vk + 2] = vals
    wr(PATH, nl.join(lines))

# DisplayKeyConfig.cs
d, nl = rd(CONST)
if 'DK_np_126 ' not in d:
    lines = d.split(nl)
    k = next(i for i, l in enumerate(lines) if 'public const string DK_np_125_other ' in l)
    ind = lines[k][:len(lines[k]) - len(lines[k].lstrip())]
    lines[k + 1:k + 1] = [f'{ind}public const string DK_np_{tid}{suf} = "DK_np_{tid}{suf}";' for tid in IDS for _, suf, _ in VARS]
    wr(CONST, nl.join(lines))

# NameplateAtlas：三块（锚 = NP_207_self 那三行）
d, nl = rd(ATLAS)
g207 = re.search(r'^guid: (\w+)', rd(os.path.join(NPDIR, 'NP_125_other.png.meta'))[0], re.M).group(1)  # 锚=125 最后一条(other)
lines = d.split(nl)
new = [guids[(tid, v)] for tid in IDS for v, _, _ in VARS]
names = [pat.format(tid) for tid in IDS for _, _, pat in VARS]
if not any(new[0] in l for l in lines):
    a1 = lines.index(f'    - {g207}: 21300000')
    lines[a1 + 1:a1 + 1] = [f'    - {g}: 21300000' for g in new]
    a2 = lines.index(f'  - {{fileID: 21300000, guid: {g207}, type: 3}}')
    lines[a2 + 1:a2 + 1] = [f'  - {{fileID: 21300000, guid: {g}, type: 3}}' for g in new]
    a3 = lines.index('  - NP_125_other')
    lines[a3 + 1:a3 + 1] = [f'  - {n}' for n in names]
    wr(ATLAS, nl.join(lines))
print('ok', len(IDS), 'sets ->', NPDIR)
