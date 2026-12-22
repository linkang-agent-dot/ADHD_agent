import os, re, io
ST = r"D:\tmp_whale\stage\client"
PD = os.path.join(ST, r"Assets\Res\Unit\WorldMap\Ship\JuneSuit2025\Prefab")
M = {"All": "JuneSuit2025All", "L1": "JuneSuit2025L1", "L2": "JuneSuit2025L2"}
disp = os.path.join(ST, r"Assets\Editor\Config\DisplayKey\Display_Model.asset")
path = os.path.join(ST, r"Assets\Res\Config\DisplayKey\Path_Model.asset")
D = io.open(disp, encoding="utf-8", newline="").read()
P = io.open(path, encoding="utf-8", newline="").read()
for k, orig in M.items():
    g_new = re.search(r"^guid: (\w+)", open(os.path.join(PD, "Ship_JuneSuit2025_%s.prefab.meta" % k), encoding="utf-8").read(), re.M).group(1)
    g_old = re.search(r"^guid: (\w+)", open(os.path.join(PD, orig + ".prefab.meta"), encoding="utf-8").read(), re.M).group(1)
    assert D.count(g_new) == 1; D = D.replace(g_new, g_old)
    D = D.replace("  - key: Ship_JuneSuit2025_%s\n    type: Model\n    desc: \n" % k,
                  "  - key: Ship_JuneSuit2025_%s\n    type: Model\n    desc: 船只套装-深海节2025鲸鱼船 %s（P2 JuneSkin2025）\n" % (k, {"All": "合体", "L1": "基础船体", "L2": "高级船体"}[k]))
    a = "Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab/Ship_JuneSuit2025_%s.prefab" % k
    assert P.count(a) == 1; P = P.replace(a, "Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab/%s.prefab" % orig)
    for ext in (".prefab", ".prefab.meta"): os.remove(os.path.join(PD, "Ship_JuneSuit2025_%s%s" % (k, ext)))
    print(k, g_new[:8], "->", g_old[:8])
io.open(disp, "w", encoding="utf-8", newline="").write(D)
io.open(path, "w", encoding="utf-8", newline="").write(P)
# 图标 Display desc 补上
di = os.path.join(ST, r"Assets\Editor\Config\DisplayKey\Display_Item.asset")
T = io.open(di, encoding="utf-8", newline="").read()
for k, d in {"skin1": "基础船体", "skin2": "高级船体", "wing": "翅膀", "cannon": "炮台", "effect": "特效", "suit": "合体"}.items():
    s = "  - key: icon_ship_suit_whale2025_%s\n    type: Item\n    desc: \n" % k
    assert T.count(s) == 1, k
    T = T.replace(s, s.replace("desc: \n", "desc: 船只套装-深海节2025鲸鱼船 %s图标\n" % d))
io.open(di, "w", encoding="utf-8", newline="").write(T)
os.remove(os.path.join(ST, r"Assets\Res\UI\Spirits\ItemIcons\NewExtra\_tpl_icon_city_suit_tech2025_skin1.png.meta"))
print("ok")
