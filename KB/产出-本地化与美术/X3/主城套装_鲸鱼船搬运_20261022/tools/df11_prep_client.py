# 准备假 client 根：落源 png、放模板 meta、放船版 prefab(+meta)，算 Path 锚点
import subprocess, os, shutil, re
REPO = r"C:\x3-project"; ST = r"D:\tmp_whale\stage"; SHIP = "76821224313"; DF = "origin/dev_festival_11"
P2 = r"E:\P2\client\client\Assets\P2\Res\Map\CityBuildingNew\JuneSkin2025\Common\Texture"
ICON = {"skin1": "151102124JuneSkin2025Lv1.png", "skin2": "151102125JuneSkin2025Lv2.png", "wing": "151102121.png",
        "cannon": "151102122.png", "effect": "151102123.png", "suit": "151102126JuneSkin2025Effect.png"}
src = r"D:\tmp_whale\src_icons"; os.makedirs(src, exist_ok=True)
for k, f in ICON.items():
    shutil.copyfile(os.path.join(P2, f), os.path.join(src, "icon_ship_suit_whale2025_%s.png" % k))
def blob(ref, p):
    return subprocess.run(["git", "-C", REPO, "cat-file", "blob", "%s:%s" % (ref, p)], capture_output=True, check=True).stdout
nd = os.path.join(ST, r"client\Assets\Res\UI\Spirits\ItemIcons\NewExtra"); os.makedirs(nd, exist_ok=True)
open(os.path.join(nd, "_tpl_icon_city_suit_tech2025_skin1.png.meta"), "wb").write(
    blob(DF, "client/Assets/Res/UI/Spirits/ItemIcons/NewExtra/icon_city_suit_tech2025_skin1.png.meta"))
pd = "client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab"
os.makedirs(os.path.join(ST, pd.replace("/", os.sep)), exist_ok=True)
for n in ("JuneSuit2025L1", "JuneSuit2025L2", "JuneSuit2025All"):
    for ext in (".prefab", ".prefab.meta"):
        open(os.path.join(ST, pd.replace("/", os.sep), n + ext), "wb").write(blob(SHIP, "%s/%s%s" % (pd, n, ext)))
# 锚点：Path keys 段里比新 key（忽略大小写）小的最大既有 key
def anchors(pathfile, newkeys):
    L = open(os.path.join(ST, pathfile), encoding="utf-8").read().split("\n")
    vi = next(i for i, l in enumerate(L) if l.strip() == "values:")
    keys = [l.strip()[2:] for l in L[:vi] if l.strip().startswith("- DK_")]
    out = {}
    for nk in sorted(newkeys, key=str.lower):
        pos = [k for k in keys if k.lower() < nk.lower()]
        # 取在列表中位置最靠后的、且小于新 key 的那个（列表本身近似有序）
        idx = max(i for i, k in enumerate(keys) if k.lower() < nk.lower() and (i + 1 == len(keys) or keys[i + 1].lower() > nk.lower() or True))
        # 精确：找第一个 > nk 的位置，锚=它前一个
        j = next((i for i, k in enumerate(keys) if k.lower() > nk.lower()), len(keys))
        anc = keys[j - 1]
        out[nk] = anc; keys.insert(j, nk)
        print(pathfile.split("\\")[-1], nk, "-> after", anc, "| next:", keys[j + 1] if j + 1 < len(keys) else None)
    return out
ai = anchors(r"client\Assets\Res\Config\DisplayKey\Path_Item.asset", ["DK_icon_ship_suit_whale2025_" + k for k in ICON])
am = anchors(r"client\Assets\Res\Config\DisplayKey\Path_Model.asset", ["DK_Ship_JuneSuit2025_L1", "DK_Ship_JuneSuit2025_L2", "DK_Ship_JuneSuit2025_All"])
open(r"D:\tmp_whale\anchors.txt", "w").write("\n".join("%s=%s" % kv for kv in list(ai.items()) + list(am.items())))
