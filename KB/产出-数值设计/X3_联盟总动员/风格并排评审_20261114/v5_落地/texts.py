import sys, re
sys.path.insert(0, r"C:\ADHD_agent\KB\方法论\tools"); sys.stdout.reconfigure(encoding="utf-8")
from x3_prefab_yaml_edit import Prefab, GUIDS
W = r"D:\X3Worktrees\regatta-native-ui-df-20261116\client\Assets\Res\UI\Prefab\ActvGuildRegatta\\"
for n in sys.argv[1:]:
    P = Prefab(W + n + ".prefab", backup=False); P._index()
    print("==", n)
    for rt in P.tr:
        go = P.tr[rt][0]
        for c in P.comps(go):
            if P.kind(c) != "114": continue
            b = P.block(c)
            if GUIDS["TFWText"] in b:
                col = re.search(r"m_Color: (\{[^}]*\})", b).group(1); fs = re.search(r"m_FontSize: (\d+)", b)
                ol = "OL" if P.comp_by_guid(go, GUIDS["BetterOutline"]) else ""
                print(f"  T {P.path(rt)}  {col}  {fs.group(1) if fs else ''} {ol}")
            elif "m_Sprite:" in b:
                print(f"  I {P.path(rt)}  {P.sprite_of(c)}  type={P.getf(c,'m_Type')} col={P.getf(c,'m_Color')}")
