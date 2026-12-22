# -*- coding: utf-8 -*-
"""Export a Unity UI prefab's node tree (parent chain, RectTransform, layout components) to inspection.json.
Usage: python -I export_prefab_layout.py <prefab> <out.json> <ref1;ref2> <target1;target2>"""
import sys, re, json
prefab, out, refs, targets = sys.argv[1:5]
txt = open(prefab, encoding='utf-8').read()
docs = re.split(r'^--- !u!(\d+) &(\d+).*$', txt, flags=re.M)
objs = {}
for i in range(1, len(docs), 3):
    objs[docs[i+1]] = (int(docs[i]), docs[i+2])
def f(body, key):
    m = re.search(r'^\s*' + key + r':\s*(.*)$', body, re.M); return m.group(1).strip() if m else None
go_name, go_comps, rt_of_go, rt_parent, rt_go = {}, {}, {}, {}, {}
for fid, (cls, body) in objs.items():
    if cls == 1:
        go_name[fid] = f(body, 'm_Name'); go_comps[fid] = re.findall(r'component: \{fileID: (\d+)\}', body)
for fid, (cls, body) in objs.items():
    if cls == 224:
        mg = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        if not mg or 'm_Father' not in body: continue
        g = mg.group(1)
        rt_go[fid] = g; rt_of_go[g] = fid
        rt_parent[fid] = re.search(r'm_Father: \{fileID: (\d+)\}', body).group(1)
def chain(rt):
    c = []
    while rt in rt_go:
        c.append(go_name.get(rt_go[rt]) or '?'); rt = rt_parent[rt]
    return list(reversed(c))
LAYOUT = {'HorizontalLayoutGroup','VerticalLayoutGroup','GridLayoutGroup','ContentSizeFitter','LayoutElement','Mask','RectMask2D','AspectRatioFitter'}
def comp_kind(body):
    m = re.search(r'm_EditorClassIdentifier:.*', body)
    sc = re.search(r'm_Script: \{fileID: (\d+), guid: ([0-9a-f]+)', body)
    keys = set(re.findall(r'^\s{2}(m_\w+):', body, re.M))
    if 'm_ChildControlWidth' in keys: return 'HorizontalOrVerticalLayoutGroup'
    if 'm_CellSize' in keys: return 'GridLayoutGroup'
    if 'm_HorizontalFit' in keys: return 'ContentSizeFitter'
    if 'm_FontData' in keys or 'm_Text' in keys: return 'Text'
    if 'm_Sprite' in keys: return 'Image'
    if 'm_OnClick' in keys: return 'Button'
    if 'm_ShowMaskGraphic' in keys: return 'Mask'
    return 'MonoBehaviour:' + (sc.group(2)[:8] if sc else '?')
nodes = []
for rt, g in rt_go.items():
    body = objs[rt][1]
    lay = {k: f(body, k) for k in ['m_AnchorMin','m_AnchorMax','m_AnchoredPosition','m_SizeDelta','m_Pivot','m_LocalScale']}
    lay['components'] = []
    owner = 'parent RectTransform anchors'
    for c in go_comps.get(g, []):
        if c in objs and objs[c][0] == 114:
            k = comp_kind(objs[c][1]); lay['components'].append(k)
            if 'Layout' in k: owner = 'self ' + k
    pr = rt_parent.get(rt)
    if pr in rt_go:
        for c in go_comps.get(rt_go[pr], []):
            if c in objs and objs[c][0] == 114 and 'Layout' in comp_kind(objs[c][1]): owner = 'parent ' + go_name[rt_go[pr]] + ' ' + comp_kind(objs[c][1])
    nodes.append({'path': '/'.join(chain(rt)), 'parent_chain': chain(rt)[:-1] or ['(prefab asset root)'], 'layout_owner': owner, 'layout': lay,
                  'binding_review': 'bound by name in Auto_UICombinationPack/PackWidget (mGo*/mText* lookups) when node name matches; otherwise decorative'})
json.dump({'references': refs.split(';'), 'targets': targets.split(';'), 'source_prefab': prefab, 'nodes': nodes}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(nodes), 'nodes')
