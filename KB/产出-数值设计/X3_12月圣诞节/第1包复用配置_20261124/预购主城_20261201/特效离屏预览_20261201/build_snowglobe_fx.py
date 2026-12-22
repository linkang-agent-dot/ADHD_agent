# -*- coding: utf-8 -*-
"""以 df 上带特效 v1 的 Homeland_thanksgiving.prefab（65e38451d15）为底，重建 Homeland_snowglobe.prefab：
材质引用换成水晶球自己的岛体/倒影材质，落叶 AutumnLeaf → 圣诞雪花 Fx_XMTrail_Flake（2x2 图集随机帧、白色），
火盆暖光/火星挪到两盏灯笼，神像光晕挪到球心。prefab 自身 guid（.meta）不变。
投影关系（12-01 PreviewScene 离屏验证，俯角 0° 时丰收神殿火盆暖光正落火盆碗里）：屏幕像素 = Quad 平面像素，z 不偏移；岛体 Quad 中心 (0.0007, 1.3366)，尺寸 5.4734×5.4769 对应 512px。"""
import re, sys
SRC, DST = sys.argv[1], sys.argv[2]
t = open(SRC, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in t else '\n'

# 1) guid：岛体/倒影材质、落叶材质
G = {'1d97d02ba86d462db5684cd2b5db8134': '1602f3c9baea40c286120e89ab8811e8',   # 岛体材质
     '775980994a3740509e0582ed052422a1': 'bd79a72ae50e4ee3a8916b8851c53563',   # 倒影材质
     'efe8598a73d97a84f83d3ab775edbbed': 'a170941d9bfce464f8b1f253ff42db95'}   # AutumnLeaf → Fx_XMTrail_Flake
for o, n in G.items():
    assert o in t, o
    t = t.replace(o, n)

docs = t.split(nl + '--- ')
def head(d): m = re.match(r'(?:--- )?!u!(\d+) &(-?\d+)', d); return (m.group(1), m.group(2)) if m else (None, None)
go_name = {}
for d in docs:
    k, fid = head(d)
    if k == '1':
        go_name[fid] = re.search(r'm_Name: (.*)', d).group(1)

# 2) 挂点：(新名, 目标像素 x, 屏幕像素 y, z) —— z 沿用原节点
X0, Y0, SX, SY = 0.0007, 1.3366, 5.4734, 5.4769
def local(px, py_screen, z):
    qy = py_screen  # 12-01 离屏验证：游戏镜头正对岛体面片，z 不产生屏幕偏移
    return X0 + (px / 512 - 0.5) * SX, Y0 + (0.5 - qy / 512) * SY

# 原节点按 x 区分左右两组火盆
plan = {}
seen = {}
for d in docs:
    k, fid = head(d)
    if k != '4':
        continue
    g = re.search(r'm_GameObject: \{fileID: (-?\d+)\}', d).group(1); name = go_name.get(g)
    p = re.search(r'm_LocalPosition: \{x: ([-\d.e]+), y: ([-\d.e]+), z: ([-\d.e]+)\}', d)
    x, y, z = map(float, p.groups())
    if name in ('BrazierSparks', 'BrazierGlow'):
        side = 'L' if x < -1 else 'R'
        plan[fid] = (name, side, x, y, z)
    elif name == 'StatueHalo':
        plan[fid] = (name, 'C', x, y, z)

LANTERN = {'L': (127, 305), 'R': (240, 330)}   # 灯笼光点（512 贴图像素）
GLOBE = (256, 150)                               # 水晶球中心
SPARK_UP = 0.0724                                # 原火星比暖光高 0.0724，保持相对关系
out = []
for d in docs:
    k, fid = head(d)
    if fid in plan:
        name, side, x, y, z = plan[fid]
        if name == 'StatueHalo':
            nx, ny = local(GLOBE[0], GLOBE[1], z)
        else:
            px, py = LANTERN[side]
            gz = z  # 用本节点自己的 z
            nx, ny = local(px, py, gz)
            if name == 'BrazierSparks':
                ny += SPARK_UP
        d = re.sub(r'm_LocalPosition: \{x: [-\d.e]+, y: [-\d.e]+, z: ([-\d.e]+)\}',
                   lambda m: 'm_LocalPosition: {x: %.5f, y: %.5f, z: %s}' % (nx, ny, m.group(1)), d, count=1)
    out.append(d)
docs = out

# 3) 雪花粒子：找 FallingLeaves 的 ParticleSystem
fl_go = [fid for fid, n in go_name.items() if n == 'FallingLeaves']; assert len(fl_go) == 1
out = []
for d in docs:
    k, fid = head(d)
    if k == '198' and re.search(r'm_GameObject: \{fileID: %s\}' % fl_go[0], d):
        d = d.replace('minColor: {r: 0.95, g: 0.5, b: 0.12, a: 1}', 'minColor: {r: 0.82, g: 0.9, b: 1, a: 0.9}', 1)
        d = d.replace('maxColor: {r: 1, g: 0.82, b: 0.3, a: 1}', 'maxColor: {r: 1, g: 1, b: 1, a: 1}', 1)
        i = d.index('  UVModule:')
        j = d.index('    startFrame:', i)
        blk = d[i:j]
        blk = blk.replace('    enabled: 0', '    enabled: 1', 1)
        blk = re.sub(r'(    frameOverTime:\s*\n\s*serializedVersion: 2\s*\n\s*)minMaxState: 1(\s*\n\s*)scalar: 0.9999(\s*\n\s*)minScalar: 0.9999',
                     r'\1minMaxState: 3\2scalar: 0.9999\3minScalar: 0', blk, count=1)
        assert 'minMaxState: 3' in blk and 'enabled: 1' in blk, 'uv edit failed'
        rest = d[j:]
        rest = re.sub(r'tilesX: 1', 'tilesX: 2', rest, count=1)
        rest = re.sub(r'tilesY: 1', 'tilesY: 2', rest, count=1)
        d = d[:i] + blk + rest
    out.append(d)
docs = out
t = (nl + '--- ').join(docs)

# 4) 改名
for o, n in (('Homeland_thanksgiving', 'Homeland_snowglobe'), ('FallingLeaves', 'FallingSnow'), ('StatueHalo', 'GlobeHalo'),
             ('BrazierSparks', 'LanternSparks'), ('BrazierGlow', 'LanternGlow'), ('Fx_Harvest', 'Fx_Snowglobe')):
    t = t.replace('m_Name: ' + o, 'm_Name: ' + n)
assert 'thanksgiving' not in t.lower(), 'leftover thanksgiving'
open(DST, 'w', encoding='utf-8', newline='').write(t)
print('ok', {fid: (v[0], v[1]) for fid, v in plan.items()})
