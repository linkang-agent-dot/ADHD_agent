# UIActvCrafting.prefab: 在 Root/Animation/FeatureEntries 下克隆 SetEntry(根+Icon) 为 BtnPlayCG
import re, random, io
P = r"C:\x3p-wt-hwnr\client\Assets\Res\UI\Prefab\Activity\UIActvCrafting.prefab"
raw = io.open(P, encoding="utf-8", newline="").read()
assert "m_Name: BtnPlayCG" not in raw
docs = re.split(r'(?m)^(?=--- !u!)', raw)
byid = {}
for i, d in enumerate(docs):
    m = re.match(r'--- !u!(\d+) &(-?\d+)', d)
    if m:
        byid[m.group(2)] = i
used = set(byid)

def newid():
    while True:
        n = str(random.randint(10**17, 9 * 10**18))
        if n not in used:
            used.add(n); return n

SET_GO, SET_TR = "5504192001341393045", "1573649853385578666"
ICON_GO = "3953110565466219506"
FE_TR = "3845467442142473925"
PLAY_GUID = "03e7b2885f3061949b5e6fb4b2c4068d"

def comps(go):
    return re.findall(r'component: \{fileID: (-?\d+)\}', docs[byid[go]])

icon_comps = comps(ICON_GO)
icon_tr = [c for c in icon_comps if docs[byid[c]].startswith("--- !u!224")][0]
old = [SET_GO] + comps(SET_GO) + [ICON_GO] + icon_comps
idmap = {o: newid() for o in old}

def remap(d):
    for o, n in idmap.items():
        d = re.sub(r'(?<![\d-])' + re.escape(o) + r'(?!\d)', n, d)
    return d

new_docs = [remap(docs[byid[o]]) for o in old]
NT, NI = idmap[SET_TR], idmap[icon_tr]
for k, d in enumerate(new_docs):
    if d.startswith("--- !u!1 &" + idmap[SET_GO]):
        d = d.replace("m_Name: SetEntry", "m_Name: BtnPlayCG").replace("m_IsActive: 1", "m_IsActive: 0")
    elif d.startswith("--- !u!224 &" + NT):
        d = re.sub(r'(m_Children:\n)(  - \{fileID: -?\d+\}\n)+', r'\1  - {fileID: ' + NI + '}\n', d)
        d = d.replace("m_AnchoredPosition: {x: 110, y: 160}", "m_AnchoredPosition: {x: 110, y: -30}")
        d = d.replace("m_SizeDelta: {x: 173, y: 188}", "m_SizeDelta: {x: 150, y: 150}")
    elif d.startswith("--- !u!224 &" + NI):
        d = d.replace("m_AnchoredPosition: {x: 0, y: 23}", "m_AnchoredPosition: {x: 0, y: 0}")
        d = d.replace("m_SizeDelta: {x: 202, y: 202}", "m_SizeDelta: {x: 130, y: 130}")
    elif "m_Sprite: {fileID: 21300000, guid: 2210e4fe78be4288ab6dce4c999b4e3b" in d:
        d = d.replace("guid: 2210e4fe78be4288ab6dce4c999b4e3b", "guid: " + PLAY_GUID)
    new_docs[k] = d
# 断言：新 Icon 的父指向新根；新根的父仍是 FeatureEntries
assert "m_Father: {fileID: " + NT + "}" in [d for d in new_docs if d.startswith("--- !u!224 &" + NI)][0]
assert "m_Father: {fileID: " + FE_TR + "}" in [d for d in new_docs if d.startswith("--- !u!224 &" + NT)][0]
# FeatureEntries 子列表追加
fe = docs[byid[FE_TR]]
fe2 = re.sub(r'(m_Children:\n(?:  - \{fileID: -?\d+\}\n)+)', lambda m: m.group(1) + "  - {fileID: " + NT + "}\n", fe, count=1)
assert fe2 != fe
docs[byid[FE_TR]] = fe2
# 插在 SetEntry 根文档之后
pos = byid[SET_GO]
out = docs[:pos + 1] + new_docs + docs[pos + 1:]
txt = "".join(out)
if not txt.endswith("\n"):
    txt += "\n"
io.open(P, "w", encoding="utf-8", newline="").write(txt)
print("ok new root", idmap[SET_GO], "tr", NT, "icon", idmap[ICON_GO])
