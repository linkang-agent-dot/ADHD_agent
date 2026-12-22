# -*- coding: utf-8 -*-
"""圣诞收藏册美术落库（只在本人 WT）：图+meta（抄黑五同位件 meta 换 guid/spriteID）→ x3_dk_register 注册 Display/Path →
永冬王座家具（复用黑五王座网格，新贴图/材质/prefab）→ 铭牌 334（x3_nameplate_register + NameplateDeco.cs 6 张表）。
用法: python land_assets.py <WT根>
"""
import io, os, re, sys, shutil, subprocess, uuid, json
from pathlib import Path
from PIL import Image

WT = Path(sys.argv[1]); C = WT / "client" / "Assets"
top = subprocess.check_output(["git", "-C", str(WT), "rev-parse", "--show-toplevel"], text=True).strip()
assert Path(top) == WT, top
HERE = Path(__file__).parent; OUT = HERE / "out"
REG = r"C:\ADHD_agent\KB\方法论\tools\x3_dk_register.py"
NPREG = r"C:\ADHD_agent\KB\方法论\tools\x3_nameplate_register.py"
PY = [sys.executable, "-X", "utf8"]

def new_meta(tpl_meta: Path, dst_meta: Path):
    if dst_meta.exists():
        return
    t = tpl_meta.read_text(encoding="utf-8")
    t = re.sub(r"^guid: [0-9a-f]{32}", "guid: " + uuid.uuid4().hex, t, count=1, flags=re.M)
    t = re.sub(r"spriteID: [0-9a-f]{32}", lambda m: "spriteID: " + uuid.uuid4().hex, t)
    dst_meta.write_text(t, encoding="utf-8", newline="")

def guid_of(meta: Path):
    return re.search(r"^guid: ([0-9a-f]{32})", meta.read_text(encoding="utf-8"), re.M).group(1)

def path_keys(ns):
    p = C / "Res/Config/DisplayKey" / f"Path_{ns}.asset"
    lines = p.read_text(encoding="utf-8").split("\n")
    vi = next(i for i, l in enumerate(lines) if l.strip() == "values:")
    return [l.strip()[2:] for l in lines[:vi] if l.strip().startswith("- DK_")]

def register(ns, objdir, items):
    """items: [(DK, 已落仓文件路径)]；锚 = 现有 key（忽略大小写）中排序前驱，同批按序链式。"""
    keys = path_keys(ns)
    items = sorted(items, key=lambda x: x[0].lower())
    args = PY + [REG, "--repo", str(WT), "--ns", ns, "--objdir", objdir]
    placed = []
    for dk, f in items:
        if dk in keys:
            continue
        pool = [k for k in keys + placed if k.lower() < dk.lower()]
        anc = max(pool, key=str.lower)
        args += ["--add", f"{dk}={f}", "--anchor", f"{dk}={anc}"]; placed.append(dk)
    if not placed:
        print(ns, "已注册，跳过"); return
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8")
    print(r.stdout[-1500:]); assert r.returncode == 0, r.stderr[-2000:]

# ---------- 1. CardCollectionV2 ----------
CC = C / "Res/UI/Spirits/CardCollectionV2"
tpl = {}
for g in range(1, 7):
    for i in range(1, 10):
        tpl[f"img_card_v2_xmas_c{g}_{i}"] = f"img_card_v2_festival_c{g}_{i}"
for n in ["feast", "workshop", "fireside", "market", "winter", "hunt"]:
    tpl[f"img_card_v2_theme_xmas_{n}"] = "img_card_v2_theme_festival_feast"
for t in range(1, 5):
    tpl[f"img_card_v2_pack_xmas_t{t}"] = f"img_card_v2_pack_festival_t{t}"
for a, b in [("star_coin", "star_coin"), ("emblem", "emblem"), ("header", "header"), ("cover", "cover")]:
    tpl[f"img_card_v2_xmas_{a}"] = f"img_card_v2_festival_{b}"
items = []
for name, src in tpl.items():
    dst = CC / f"{name}.png"
    shutil.copyfile(OUT / f"{name}.png", dst)
    new_meta(CC / f"{src}.png.meta", CC / f"{name}.png.meta")
    items.append(("DK_" + name, str(dst)))
register("CardCollectionV2", "Assets/Res/UI/Spirits/CardCollectionV2", items)

# ---------- 2. 铭牌道具图标 ----------
II = C / "Res/UI/Spirits/ItemIcons/New"
shutil.copyfile(OUT / "icon_global_festivaltitle_xmas.png", II / "icon_global_festivaltitle_xmas.png")
new_meta(II / "icon_global_festivaltitle_connoisseur.png.meta", II / "icon_global_festivaltitle_xmas.png.meta")
register("Item", "Assets/Res/UI/Spirits/ItemIcons/New", [("DK_icon_global_festivaltitle_xmas", str(II / "icon_global_festivaltitle_xmas.png"))])

# ---------- 3. 家具：永冬王座 ----------
FI = C / "Res/UI/Spirits/Furniture"
shutil.copyfile(HERE / "furniture/icon_jiaju_frost_throne.png", FI / "icon_jiaju_frost_throne.png")
new_meta(FI / "icon_jiaju_golden_throne.png.meta", FI / "icon_jiaju_frost_throne.png.meta")
register("FurnitureIcon", "Assets/Res/UI/Spirits/Furniture", [("DK_icon_jiaju_frost_throne", str(FI / "icon_jiaju_frost_throne.png"))])

R = C / "Res/Furniture"; SRC = R / "Furniture_GoldenThrone"; DST = R / "Furniture_FrostThrone"
(DST / "Texture").mkdir(parents=True, exist_ok=True); (DST / "Material").mkdir(parents=True, exist_ok=True)
new_meta(R / "Furniture_GoldenThrone.meta", R / "Furniture_FrostThrone.meta")
new_meta(SRC / "Texture.meta", DST / "Texture.meta"); new_meta(SRC / "Material.meta", DST / "Material.meta")
tex = DST / "Texture/Xmas_FrostThrone_Diffuse_LOW.tga"
sys.path.insert(0, str(HERE / "furniture")); from recolor_throne import recolor
tmp = HERE / "furniture/_frost_tex.png"; recolor(SRC / "Texture/P2_GoldenThrone_Diffuse_LOW.tga", tmp)
Image.open(tmp).save(tex, format="TGA", compression=None)
new_meta(SRC / "Texture/P2_GoldenThrone_Diffuse_LOW.tga.meta", Path(str(tex) + ".meta"))
tex_guid = guid_of(Path(str(tex) + ".meta"))
mat = DST / "Material/Mat_Furniture_FrostThrone.mat"
m = (SRC / "Material/Mat_Furniture_GoldenThrone.mat").read_text(encoding="utf-8")
old_tex_guid = guid_of(SRC / "Texture/P2_GoldenThrone_Diffuse_LOW.tga.meta")
assert m.count(old_tex_guid) >= 1
m = m.replace(old_tex_guid, tex_guid).replace("Mat_Furniture_GoldenThrone", "Mat_Furniture_FrostThrone")
mat.write_text(m, encoding="utf-8", newline="")
new_meta(SRC / "Material/Mat_Furniture_GoldenThrone.mat.meta", Path(str(mat) + ".meta"))
mat_guid = guid_of(Path(str(mat) + ".meta")); old_mat_guid = guid_of(SRC / "Material/Mat_Furniture_GoldenThrone.mat.meta")
PF = R / "Prefabs/ActvFurniture"
p = (PF / "Furniture_GoldenThrone.prefab").read_text(encoding="utf-8")
assert p.count(old_mat_guid) >= 1
p = p.replace(old_mat_guid, mat_guid).replace("Furniture_GoldenThrone", "Furniture_FrostThrone").replace("GoldenThrone_Model", "FrostThrone_Model")
(PF / "Furniture_FrostThrone.prefab").write_text(p, encoding="utf-8", newline="")
new_meta(PF / "Furniture_GoldenThrone.prefab.meta", PF / "Furniture_FrostThrone.prefab.meta")
register("Furniture", "Assets/Res/Furniture/Prefabs/ActvFurniture", [("DK_Furniture_FrostThrone", str(PF / "Furniture_FrostThrone.prefab"))])

# ---------- 4. 铭牌 334 ----------
r = subprocess.run(PY + [NPREG, str(WT), str(HERE / "nameplate/build"), "--label", "圣诞收藏册", "--anchor", "333", "--meta-tpl", "330"],
                   capture_output=True, text=True, encoding="utf-8")
print(r.stdout[-1500:]); assert r.returncode == 0, r.stderr[-2000:]
M = json.load(open(HERE / "nameplate/build/nameplate_metrics.json", encoding="utf-8"))["334"]
deco = C / "Scripts/UI/Player/NameplateDeco.cs"; s = io.open(deco, encoding="utf-8", newline="").read(); NL = "\r\n" if "\r\n" in s else "\n"
if "{ 334," not in s:
    mb, ex, of = M["map_border"], M["expand"], M["offset"]
    note = "            // 圣诞收藏册「圣夜鉴藏家」334（11-30，由 330 黑金鉴藏家 EDIT 换皮同版型）："
    adds = {  # 330 行 → 334 行
        "{ 330, 1.47f },": note + "倍率/地图本体/图标适配沿用 330（同版型）\n            { 334, 1.47f },",
        "{ 330, new Vector4(5f, 8f, 17f, 9f) },": "            { 334, new Vector4(5f, 8f, 17f, 9f) },",
        "{ 330, new Vector4(40f, 68f, 64f, 24f) },": note + "x3_nameplate_build.py 量出，与 meta spriteBorder 同一次产出\n            { 334, new Vector4(%gf, %gf, %gf, %gf) }," % tuple(mb),
        "{ 330, new Vector2(0.8f, 0.8f) },": "            { 334, new Vector2(%gf, %gf) }," % tuple(of),
        "{ 330, new Vector2(17.1f, 24f) },": "            { 334, new Vector2(%gf, %gf) }," % tuple(ex),
        "{ 330, new Vector3(0.916f, 0.456f, 0.502f) },": "            { 334, new Vector3(0.916f, 0.456f, 0.502f) },",
    }
    for k, v in adds.items():
        assert s.count(k) == 1, k
        s = s.replace(k, k + NL + v.replace("\n", NL))
    io.open(deco, "w", encoding="utf-8", newline="").write(s)
print("LANDED")
