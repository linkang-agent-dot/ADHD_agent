# -*- coding: utf-8 -*-
"""11 月主城皮肤「丰收神殿」客户端接线：照万圣 Homeland_halloween 克隆，岛体 / 倒影两块改用 Unity 内置 Quad。
为什么不用万圣 FBX：万圣两块网格是按南瓜岛轮廓 / 南瓜倒影切的剪影卡，套到神殿贴图上会裁掉约 3%（现役所有岛网格都裁 2~13%，没有能直接借的）。
Quad 摆位见同目录上级 `_quad_transform.json`（数值在万圣岛网格自身局部空间里，即 localPosition (0,-2.45,0) scale 1.1 那个节点）。
用法: python build_homeland_thanksgiving.py [--dry]   （只写 C:\\x3-wt-bf202611 工作区，不提交）
"""
import io, json, os, re, shutil, sys, uuid
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8")
DRY = "--dry" in sys.argv
WT = r"C:\x3-wt-bf202611\client\Assets"
HL = os.path.join(WT, r"Res\Unit\WorldMap\Homeland")
SRC = os.path.join(HL, "Homeland_halloween")
DST = os.path.join(HL, "Homeland_thanksgiving")
ART = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\11月主城皮肤_感恩节_20261016"
ICONS = os.path.join(WT, r"Res\UI\Spirits\ItemIcons")
QUAD = "{fileID: 10210, guid: 0000000000000000e000000000000000, type: 0}"

rd = lambda p: io.open(p, encoding="utf-8", newline="").read()
def wr(p, s):
    if DRY: return
    os.makedirs(os.path.dirname(p), exist_ok=True); io.open(p, "w", encoding="utf-8", newline="").write(s)
def newguid(): return uuid.uuid4().hex
def meta_with_guid(src_meta, g):
    s = rd(src_meta); s2 = re.sub(r"^guid: [0-9a-f]{32}$", "guid: " + g, s, count=1, flags=re.M); assert s2 != s; return s2
def guid_of(meta): return re.search(r"^guid: ([0-9a-f]{32})$", rd(meta), re.M).group(1)
def sub1(s, a, b):
    assert s.count(a) == 1, (a, s.count(a)); return s.replace(a, b)

G = {k: newguid() for k in ("dir", "dir_mat", "dir_tex", "mat", "mat_r", "tex", "tex_r", "prefab", "icon")}
q = json.loads(open(os.path.join(ART, "_quad_transform.json"), "rb").read().decode("utf-8", "replace"))

# 1) 目录 meta（Material / Texture；不建 Fbx）
for name, key in (("", "dir"), ("Material", "dir_mat"), ("Texture", "dir_tex")):
    sm = os.path.join(HL, "Homeland_halloween" + ("" if not name else "\\" + name)) + ".meta"
    dm = os.path.join(HL, "Homeland_thanksgiving" + ("" if not name else "\\" + name)) + ".meta"
    wr(dm, meta_with_guid(sm, G[key]))

# 2) 贴图 + meta
for src_png, dst_png, key, smeta in (("Homeland_thanksgiving.png", "Homeland_thanksgiving.png", "tex", "Homeland_halloween.png.meta"),
                                     ("Homeland_thanksgiving_ripple.png", "Homeland_thanksgiving_ripple.png", "tex_r", "Homeland_halloween_ripple.png.meta")):
    if not DRY:
        os.makedirs(os.path.join(DST, "Texture"), exist_ok=True); shutil.copyfile(os.path.join(ART, src_png), os.path.join(DST, "Texture", dst_png))
    wr(os.path.join(DST, "Texture", dst_png + ".meta"), meta_with_guid(os.path.join(SRC, "Texture", smeta), G[key]))

# 3) 材质：换主贴图 guid + 名字；倒影材质保留 _DistortTex 噪声图
old_tex, old_tex_r = guid_of(os.path.join(SRC, r"Texture\Homeland_halloween.png.meta")), guid_of(os.path.join(SRC, r"Texture\Homeland_halloween_ripple.png.meta"))
m = rd(os.path.join(SRC, r"Material\Homeland_halloween.mat"))
m = sub1(m, "guid: %s" % old_tex, "guid: %s" % G["tex"]); m = sub1(m, "m_Name: Homeland_halloween\n", "m_Name: Homeland_thanksgiving\n")
wr(os.path.join(DST, r"Material\Homeland_thanksgiving.mat"), m)
wr(os.path.join(DST, r"Material\Homeland_thanksgiving.mat.meta"), meta_with_guid(os.path.join(SRC, r"Material\Homeland_halloween.mat.meta"), G["mat"]))
mr = rd(os.path.join(SRC, r"Material\Homeland_halloween_ripple.mat"))
mr = sub1(mr, "guid: %s" % old_tex_r, "guid: %s" % G["tex_r"]); mr = sub1(mr, "m_Name: Homeland_halloween_ripple\n", "m_Name: Homeland_thanksgiving_ripple\n")
assert "7aad8c583ef292e48b06af0d1f2fab97" in mr
wr(os.path.join(DST, r"Material\Homeland_thanksgiving_ripple.mat"), mr)
wr(os.path.join(DST, r"Material\Homeland_thanksgiving_ripple.mat.meta"), meta_with_guid(os.path.join(SRC, r"Material\Homeland_halloween_ripple.mat.meta"), G["mat_r"]))

# 4) prefab：两块网格换内置 Quad，按 _quad_transform.json 摆位（换算进容器空间：pos = (0,-2.45,0) + 1.1*center；scale = 1.1*尺寸）
P = rd(os.path.join(HL, "Homeland_halloween.prefab"))
P = sub1(P, "m_Mesh: {fileID: 2653281479976906126, guid: 985efcf69359b6843991d7738c86bc37, type: 3}", "m_Mesh: " + QUAD)
P = sub1(P, "m_Mesh: {fileID: 1927950438317197007, guid: f71e69edcef4a374aadc6f9e1742f33c, type: 3}", "m_Mesh: " + QUAD)
P = sub1(P, "- {fileID: 2100000, guid: e3b260182c4ebef46ac64cde86e4ca63, type: 2}", "- {fileID: 2100000, guid: %s, type: 2}" % G["mat"])
P = sub1(P, "- {fileID: 2100000, guid: d1209e84906642540b1bc22cd1f4172d, type: 2}", "- {fileID: 2100000, guid: %s, type: 2}" % G["mat_r"])
f = lambda v: ("%.4f" % v).rstrip("0").rstrip(".")
iq, sq = q["island_quad"], q["shadow_quad"]
isl_pos = "{x: %s, y: %s, z: 0}" % (f(1.1 * iq["center_xy"][0]), f(-2.45 + 1.1 * iq["center_xy"][1]))
isl_scl = "{x: %s, y: %s, z: 1}" % (f(1.1 * iq["width"]), f(1.1 * iq["height"]))
shd_pos = "{x: %s, y: %s, z: %s}" % (f(1.1 * sq["center_xy"][0]), f(-2.45 + 1.1 * sq["center_xy"][1]), f(1.1 * 0.03))
shd_scl = "{x: %s, y: %s, z: 1}" % (f(1.1 * sq["width"]), f(1.1 * sq["height"]))
# 岛体节点（m_GameObject 5259326416676818128）/ 倒影节点（1721494658551325898）的 Transform 块
def retransform(P, go, pos, scl):
    m = re.search(r"(m_GameObject: \{fileID: %s\}\n  serializedVersion: 2\n  m_LocalRotation: [^\n]*\n)  m_LocalPosition: [^\n]*\n  m_LocalScale: [^\n]*\n  m_ConstrainProportionsScale: 1\n" % go, P)
    assert m, go
    return P[:m.start()] + m.group(1) + "  m_LocalPosition: %s\n  m_LocalScale: %s\n  m_ConstrainProportionsScale: 0\n" % (pos, scl) + P[m.end():]
P = retransform(P, "5259326416676818128", isl_pos, isl_scl)
P = retransform(P, "1721494658551325898", shd_pos, shd_scl)
P = P.replace("m_Name: Homeland_halloween_ripple\n", "m_Name: Homeland_thanksgiving_shadow\n")
assert P.count("m_Name: Homeland_halloween\n") == 2
P = P.replace("m_Name: Homeland_halloween\n", "m_Name: Homeland_thanksgiving\n")
assert "halloween" not in P.lower()
wr(os.path.join(HL, "Homeland_thanksgiving.prefab"), P)
wr(os.path.join(HL, "Homeland_thanksgiving.prefab.meta"), meta_with_guid(os.path.join(HL, "Homeland_halloween.prefab.meta"), G["prefab"]))

# 5) 图标：照 icon_island_halloween（256×256，主体外接框约 206×219 居中偏上）由岛贴图缩出
ref = Image.open(os.path.join(ICONS, "icon_island_halloween.png")).convert("RGBA"); rb = ref.getbbox()
isl = Image.open(os.path.join(ART, "Homeland_thanksgiving.png")).convert("RGBA"); isl = isl.crop(isl.getbbox())
bw, bh = rb[2] - rb[0], rb[3] - rb[1]; s = min(bw / isl.width, bh / isl.height)
isl = isl.resize((round(isl.width * s), round(isl.height * s)), Image.LANCZOS)
ic = Image.new("RGBA", (256, 256), (0, 0, 0, 0)); ic.alpha_composite(isl, (rb[0] + (bw - isl.width) // 2, rb[1] + (bh - isl.height) // 2))
if not DRY:
    ic.save(os.path.join(ICONS, "icon_island_thanksgiving.png")); ic.save(os.path.join(ART, "icon_island_thanksgiving.png"))
wr(os.path.join(ICONS, "icon_island_thanksgiving.png.meta"), meta_with_guid(os.path.join(ICONS, "icon_island_halloween.png.meta"), G["icon"]))

# 6) 图标进 AtlasItmeIcons 三段（照 icon_global_bf_key：各段末尾追加）
A = os.path.join(ICONS, "AtlasItmeIcons.spriteatlas"); S = rd(A)
assert G["icon"] not in S
S = sub1(S, "  m_MasterAtlas: {fileID: 0}\n", "    - %s: 21300000\n  m_MasterAtlas: {fileID: 0}\n" % G["icon"])
S = sub1(S, "  m_PackedSpriteNamesToIndex:\n", "  - {fileID: 21300000, guid: %s, type: 3}\n  m_PackedSpriteNamesToIndex:\n" % G["icon"])
S = sub1(S, "  m_RenderDataMap: {}\n", "  - icon_island_thanksgiving\n  m_RenderDataMap: {}\n")
n1 = len(re.findall(r"^    - [0-9a-f]{32}: 21300000$", S, re.M)); n2 = len(re.findall(r"^  - \{fileID: 21300000, guid: [0-9a-f]{32}, type: 3\}$", S, re.M))
n3 = len(re.findall(r"^  - \S+$", S.split("m_PackedSpriteNamesToIndex:")[1].split("m_RenderDataMap")[0], re.M))
assert n1 == n2 == n3, (n1, n2, n3)
wr(A, S)

# 7) DK 双注册（锚 = 万圣同族；Display 无前缀，Path 带 DK_，keys/values 同下标）
CFG_D = os.path.join(WT, r"Editor\Config\DisplayKey"); CFG_P = os.path.join(WT, r"Res\Config\DisplayKey")
for ns, dk, obj, anc, g in (("Model", "Homeland_thanksgiving", "Assets/Res/Unit/WorldMap/Homeland/Homeland_thanksgiving.prefab", "Homeland_halloween", G["prefab"]),
                           ("MiscIcons", "icon_hq_thanksgiving", "Assets/Res/UI/Spirits/ItemIcons/icon_island_thanksgiving.png", "icon_hq_halloween", G["icon"])):
    dp, pp = os.path.join(CFG_D, "Display_%s.asset" % ns), os.path.join(CFG_P, "Path_%s.asset" % ns)
    D, Pt = rd(dp), rd(pp)
    assert re.search(r"^  - key: %s$" % dk, D, re.M) is None and "\n    - DK_%s\n" % dk not in Pt
    mm = re.search(r"^  - key: %s\n(?:    .*\n)+" % anc, D, re.M); assert mm
    D = D[:mm.end()] + "  - key: %s\n    type: %s\n    desc: BF Nov 2026 island skin\n    guid: %s\n    exportCode: 0\n" % (dk, ns, g) + D[mm.end():]
    k = "\n    - DK_%s\n" % anc; i = Pt.find(k); assert i >= 0 and Pt.count(k) == 1
    Pt = Pt[:i + len(k)] + "    - DK_%s\n" % dk + Pt[i + len(k):]
    mm = re.search(r"^    - key: DK_%s\n      objPath: .*\n" % anc, Pt, re.M); assert mm
    Pt = Pt[:mm.end()] + "    - key: DK_%s\n      objPath: %s\n" % (dk, obj) + Pt[mm.end():]
    keys = re.findall(r"^    - (DK_\S+)$", Pt.split("    values:")[0], re.M); vals = re.findall(r"^    - key: (DK_\S+)$", Pt, re.M)
    assert keys == vals, ns
    wr(dp, D); wr(pp, Pt)
    print("DK %s/%s guid=%s" % (ns, dk, g))
print(json.dumps({"guids": G, "island": [isl_pos, isl_scl], "shadow": [shd_pos, shd_scl]}, ensure_ascii=False, indent=1))
print("DRY" if DRY else "已写入")
