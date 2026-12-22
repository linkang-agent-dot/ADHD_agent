# 轻量版：只建远航赛+少数目录的 GUID 表，逐个 prefab 列「节点路径 → 远航赛切图」，内存很小
import re, sys, glob, os, json
sys.stdout.reconfigure(encoding="utf-8")
UI = r"C:\x3-project\client\Assets\Res\UI\Spirits\ActvGuildRegatta"
gmap = {}
for meta in glob.glob(UI + r"\*.png.meta"):
    g = re.search(r"guid: (\w+)", open(meta, encoding="utf-8").read()).group(1)
    gmap[g] = os.path.basename(meta)[:-5]
W = r"D:\X3Worktrees\regatta-native-ui-df-20261116\client\Assets\Res\UI\Prefab\ActvGuildRegatta"
out = {}
for pf in sorted(glob.glob(W + r"\*.prefab")):
    t = open(pf, encoding="utf-8").read()
    docs = t.split("--- !u!")
    name, father, rt_go, go_rt = {}, {}, {}, {}
    for d in docs:
        h = re.match(r"(\d+) &(\d+)", d)
        if not h: continue
        cls, fid = h.groups()
        if cls == "1":
            n = re.search(r"m_Name: (.*)", d); name[fid] = n.group(1).strip() if n else "?"
        elif cls == "224":
            g1 = re.search(r"m_GameObject: \{fileID: (\d+)", d); f1 = re.search(r"m_Father: \{fileID: (\d+)", d)
            if not (g1 and f1): continue
            go, f = g1.group(1), f1.group(1)
            rt_go[fid] = go; go_rt[go] = fid; father[fid] = f
    def path(go):
        p = []; rt = go_rt.get(go)
        while rt and rt != "0":
            p.append(name.get(rt_go[rt], "?")); rt = father.get(rt)
        return "/".join(reversed(p))
    rows = []
    for d in docs:
        m = re.search(r"m_Sprite: \{fileID: \d+, guid: (\w+)", d)
        if m and m.group(1) in gmap:
            g2 = re.search(r"m_GameObject: \{fileID: (\d+)", d)
            if not g2: continue
            go = g2.group(1)
            rows.append((path(go), gmap[m.group(1)]))
    out[os.path.basename(pf)] = rows
    print(f"== {os.path.basename(pf)}  远航赛切图节点 {len(rows)}")
    for p, s in rows: print(f"  {p}\t{s}")
json.dump(out, open("regatta_sprite_nodes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
