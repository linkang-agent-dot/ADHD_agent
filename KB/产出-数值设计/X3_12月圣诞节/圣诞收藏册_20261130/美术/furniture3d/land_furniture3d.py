# -*- coding: utf-8 -*-
"""永冬雪橇王座落库（不依赖 Unity 的部分）：FBX/贴图/材质 + meta（抄黑金古王座同类 meta，换 guid，FBX 去 externalObjects）+ 家具图标 DK。
Prefab（Furniture_FrostSleighThrone.prefab）要 Unity 导入 FBX 后才有网格 fileID，留到 Unity 统一做（README 列）。
用法: python land_furniture3d.py <WT根>"""
import re, sys, uuid, shutil, subprocess
from pathlib import Path
from PIL import Image
WT = Path(sys.argv[1]); H = Path(__file__).parent; B = H / "build"
assert Path(subprocess.check_output(["git", "-C", str(WT), "rev-parse", "--show-toplevel"], text=True).strip()) == WT
R = WT / "client/Assets/Res/Furniture"; SRC = R / "Furniture_GoldenThrone"; DST = R / "Furniture_FrostSleighThrone"
def meta(tpl, dst, strip_ext=False):
    if Path(dst).exists(): return
    t = Path(tpl).read_text(encoding="utf-8")
    t = re.sub(r"^guid: [0-9a-f]{32}", "guid: " + uuid.uuid4().hex, t, count=1, flags=re.M)
    if strip_ext:
        t = re.sub(r"  externalObjects:\n(  - first:\n(?:      .*\n)+    second: .*\n)+", "  externalObjects: {}\n", t)
    Path(dst).write_text(t, encoding="utf-8", newline="")
def guid(p): return re.search(r"^guid: ([0-9a-f]{32})", Path(str(p) + ".meta").read_text(encoding="utf-8"), re.M).group(1)
for d in ["Fbx", "Texture", "Material"]: (DST / d).mkdir(parents=True, exist_ok=True); meta(SRC / f"{d}.meta", DST / f"{d}.meta")
meta(str(SRC) + ".meta", str(DST) + ".meta")
fbx = DST / "Fbx/FrostSleighThrone.fbx"; shutil.copyfile(B / "FrostSleighThrone.fbx", fbx)
meta(SRC / "Fbx/GoldenThrone.fbx.meta", str(fbx) + ".meta", strip_ext=True)
tga = DST / "Texture/Xmas_SleighThrone_Diffuse.tga"
Image.open(B / "Xmas_SleighThrone_Diffuse.tga").convert("RGBA").resize((1024, 1024)).save(tga, format="TGA", compression=None)
meta(SRC / "Texture/P2_GoldenThrone_Diffuse_LOW.tga.meta", str(tga) + ".meta")
old_tex = guid(SRC / "Texture/P2_GoldenThrone_Diffuse_LOW.tga")
m = (SRC / "Material/Mat_Furniture_GoldenThrone.mat").read_text(encoding="utf-8")
m = m.replace(old_tex, guid(tga)).replace("Mat_Furniture_GoldenThrone", "Mat_Furniture_FrostSleighThrone")
mat = DST / "Material/Mat_Furniture_FrostSleighThrone.mat"; mat.write_text(m, encoding="utf-8", newline="")
meta(SRC / "Material/Mat_Furniture_GoldenThrone.mat.meta", str(mat) + ".meta")
# 图标
FI = WT / "client/Assets/Res/UI/Spirits/Furniture"; ic = FI / "icon_jiaju_frost_sleigh_throne.png"
shutil.copyfile(H / "icon_jiaju_frost_sleigh_throne.png", ic); meta(FI / "icon_jiaju_golden_throne.png.meta", str(ic) + ".meta")
r = subprocess.run([sys.executable, "-X", "utf8", r"C:\ADHD_agent\KB\方法论\tools\x3_dk_register.py", "--repo", str(WT), "--ns", "FurnitureIcon",
                    "--objdir", "Assets/Res/UI/Spirits/Furniture", "--add", f"DK_icon_jiaju_frost_sleigh_throne={ic}",
                    "--anchor", "DK_icon_jiaju_frost_sleigh_throne=DK_icon_jiaju_frost_throne"], capture_output=True, text=True, encoding="utf-8")
assert r.returncode == 0, r.stderr[-1500:]; print([l for l in r.stdout.splitlines() if "Path 插入" in l or "校验" in l])
print("LANDED", guid(fbx), guid(tga), guid(mat))
