"""Dump a Unity prefab subtree (RectTransform layout + components) by node name. usage: prefab_tree.py <prefab> <nodeName> [json_out]"""
import json
import re
import sys

path, target = sys.argv[1], sys.argv[2]
text = open(path, encoding="utf-8").read()
docs = re.split(r"\n--- !u!", text)
names, comps, trs = {}, {}, {}
for d in docs:
    m = re.match(r"(\d+) &(\d+)", d)
    if not m:
        continue
    cls, fid = m.groups()
    if cls == "1":
        n = re.search(r"m_Name: (.*)", d)
        names[fid] = n.group(1).strip() if n else "?"
    g = re.search(r"m_GameObject: \{fileID: (\d+)\}", d)
    if not g:
        continue
    if cls in ("224", "4"):
        f = re.search(r"m_Father: \{fileID: (\d+)\}", d)
        ch = []
        if "m_Children:" in d:
            ch = re.findall(r"- \{fileID: (\d+)\}", d.split("m_Children:")[1].split("m_Father")[0])
        trs[fid] = (g.group(1), f.group(1) if f else "0", ch, d)
    else:
        script = re.search(r"m_Script: \{fileID: (-?\d+), guid: (\w+)", d)
        comps.setdefault(g.group(1), []).append(cls + (":" + script.group(2)[:8] if script else ""))


def vec(d, key):
    m = re.search(key + r": \{x: ([^,]+), y: ([^}]+)\}", d)
    return [float(m.group(1)), float(m.group(2))] if m else None


def node(k):
    g, f, ch, d = trs[k]
    return {
        "name": names.get(g, "?"),
        "anchorMin": vec(d, "m_AnchorMin"), "anchorMax": vec(d, "m_AnchorMax"),
        "pos": vec(d, "m_AnchoredPosition"), "size": vec(d, "m_SizeDelta"), "pivot": vec(d, "m_Pivot"),
        "active": "m_IsActive: 0" not in (re.search(r"--- !u!1 &" + g + r"[\s\S]*?(?=\n--- |\Z)", text) or [""])[0] if False else None,
        "components": comps.get(g, []),
        "children": [node(c) for c in ch if c in trs],
    }


def chain(k):
    out = []
    while k in trs:
        g, f, _, _ = trs[k]
        out.append(names.get(g, "?"))
        k = f
    return "/".join(reversed(out))


hits = [k for k, v in trs.items() if names.get(v[0]) == target]
result = [{"path": chain(k), "tree": node(k)} for k in hits]


def show(n, ind=0):
    print("  " * ind + f"{n['name']} aMin={n['anchorMin']} aMax={n['anchorMax']} pos={n['pos']} size={n['size']} comps={len(n['components'])}")
    for c in n["children"]:
        show(c, ind + 1)


for r in result:
    print("PATH", r["path"])
    show(r["tree"])
if len(sys.argv) > 3:
    json.dump(result, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
