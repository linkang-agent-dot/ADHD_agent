# -*- coding: utf-8 -*-
"""导出钓鱼改版涉及的 Unity UI prefab 节点树 → inspection.json（GUI SOP inspect 阶段）。
每个节点：path / parent_chain / layout_owner（父或自身 LayoutGroup，否则父 RectTransform 锚点）/ layout（RectTransform + 组件）/
binding_review（到 Auto_<UI>.cs 与 UI 逻辑 .cs 里按完整路径或节点名查找绑定，查不到写明「未绑定：装饰/由父节点整体显隐」）。
用法: python -X utf8 export_inspection.py <worktree> <out.json>
"""
import sys, re, json, os

WT, OUT = sys.argv[1], sys.argv[2]
PREFAB_DIR = os.path.join(WT, 'client/Assets/Res/UI/Prefab')
SCRIPTS = os.path.join(WT, 'client/Assets/Scripts')
# prefab → (自动绑定文件, 逻辑文件[], 关注的子树前缀[]；空=全树)
PREFABS = {
    'FishingGame/UIActivityFishGame.prefab': ('UI/Gen/Auto_UIActivityFishGame.cs',
        ['UI/Actv/FishingGame/UIActivityFishGame.cs', 'UI/Actv/FishingGame/UIActivityFishGame.ActivityLayout.cs', 'UI/Actv/FishingGame/UIActivityFishGame.MultiplierLayout.cs'],
        ['SafeArea/Content', 'SafeArea/Content3', 'SafeArea/Anima/BG/Bubble']),
    'FishingGame/UiFishingResult.prefab': ('UI/Gen/Auto_UiFishingResult.cs', ['UI/Actv/FishingGame/UiFishingResult.cs'], []),
    'FishingGame/UIFishingShop.prefab': ('UI/Gen/Auto_UIFishingShop.cs', ['UI/Actv/FishingGame/UIFishingShop.cs'], []),
    'FishingGame/UiFishingAtlas.prefab': ('UI/Gen/Auto_UiFishingAtlas.cs', ['UI/Actv/FishingGame/UiFishingAtlas.cs'], []),
    'FishingGame/UiFishWeightRank.prefab': ('UI/Gen/Auto_UiFishWeightRank.cs', ['UI/Actv/FishingGame/UiFishWeightRank.cs'], []),
    'Recharge/UICombinationPack.prefab': ('UI/Gen/Auto_UICombinationPack.cs', ['UI/Recharge/UICombinationPack.cs'], []),
    'Activity/UIActvMainPanel.prefab': ('UI/Gen/Auto_UIActvMainPanel.cs', ['UI/Actv/UIActvMainPanel.cs'], ['Panel/TitleList', 'Panel/Pages', 'Panel/TableMask']),
}

def read(p):
    try:
        return open(p, encoding='utf-8', errors='replace').read()
    except FileNotFoundError:
        return ''

def parse(prefab_path):
    txt = read(prefab_path)
    docs = re.split(r'^--- !u!(\d+) &(\d+).*$', txt, flags=re.M)
    objs = {}
    for i in range(1, len(docs), 3):
        objs[docs[i + 1]] = (int(docs[i]), docs[i + 2])
    return objs

def f(body, key):
    m = re.search(r'^\s*' + key + r':\s*(.*)$', body, re.M)
    return m.group(1).strip() if m else None

def comp_kind(body):
    keys = set(re.findall(r'^\s{2}(m_\w+):', body, re.M))
    if 'm_ChildControlWidth' in keys: return 'HorizontalOrVerticalLayoutGroup'
    if 'm_CellSize' in keys: return 'GridLayoutGroup'
    if 'm_HorizontalFit' in keys: return 'ContentSizeFitter'
    if 'm_IgnoreLayout' in keys: return 'LayoutElement'
    if 'm_FontData' in keys or 'm_Text' in keys: return 'Text'
    if 'm_Sprite' in keys: return 'Image'
    if 'm_OnClick' in keys: return 'Button'
    if 'm_ShowMaskGraphic' in keys: return 'Mask'
    sc = re.search(r'm_Script: \{fileID: (\d+), guid: ([0-9a-f]+)', body)
    return 'MonoBehaviour:' + (sc.group(2)[:8] if sc else '?')

all_nodes, refs = [], []
for rel, (auto_rel, logic_rels, prefixes) in PREFABS.items():
    pp = os.path.join(PREFAB_DIR, rel)
    objs = parse(pp)
    if not objs:
        print('MISSING prefab', rel); continue
    refs.append(pp.replace('\\', '/'))
    auto_src = read(os.path.join(SCRIPTS, auto_rel))
    logic_src = ''.join(read(os.path.join(SCRIPTS, r)) for r in logic_rels)
    go_name, go_comps, go_active, rt_go, rt_parent = {}, {}, {}, {}, {}
    for fid, (cls, body) in objs.items():
        if cls == 1:
            go_name[fid] = f(body, 'm_Name'); go_comps[fid] = re.findall(r'component: \{fileID: (\d+)\}', body)
            go_active[fid] = f(body, 'm_IsActive')
    for fid, (cls, body) in objs.items():
        if cls == 224:
            mg = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
            mf = re.search(r'm_Father: \{fileID: (\d+)\}', body)
            if not mg or not mf: continue
            rt_go[fid] = mg.group(1); rt_parent[fid] = mf.group(1)
    def chain(rt):
        c = []
        while rt in rt_go:
            c.append(go_name.get(rt_go[rt]) or '?'); rt = rt_parent[rt]
        return list(reversed(c))
    for rt, g in rt_go.items():
        ch = chain(rt)
        rel_path = '/'.join(ch[1:])  # 去掉 prefab 根名，与代码 Find 路径一致
        if prefixes and not any(rel_path == p or rel_path.startswith(p + '/') for p in prefixes):
            continue
        body = objs[rt][1]
        lay = {k: f(body, k) for k in ['m_AnchorMin', 'm_AnchorMax', 'm_AnchoredPosition', 'm_SizeDelta', 'm_Pivot', 'm_LocalScale']}
        lay['m_IsActive'] = go_active.get(g)
        lay['components'] = [comp_kind(objs[c][1]) for c in go_comps.get(g, []) if c in objs and objs[c][0] == 114]
        owner = 'parent RectTransform anchors'
        if any('Layout' in k for k in lay['components']): owner = 'self ' + ','.join(k for k in lay['components'] if 'Layout' in k)
        pr = rt_parent.get(rt)
        if pr in rt_go:
            pk = [comp_kind(objs[c][1]) for c in go_comps.get(rt_go[pr], []) if c in objs and objs[c][0] == 114]
            if any(('LayoutGroup' in k) for k in pk): owner = 'parent ' + (go_name.get(rt_go[pr]) or '?') + ' ' + ','.join(k for k in pk if 'LayoutGroup' in k)
        name = ch[-1]
        hits = []
        if rel_path and rel_path in auto_src: hits.append(f'{auto_rel} 按完整路径 "{rel_path}" 查找')
        elif name and re.search(r'"[^"]*\b' + re.escape(name) + r'"', auto_src): hits.append(f'{auto_rel} 路径字符串含 "{name}"')
        if name and re.search(r'"[^"]*' + re.escape(name) + r'[^"]*"', logic_src): hits.append(f'{"/".join(logic_rels)} 运行时 Find/BindPath 含 "{name}"')
        all_nodes.append({'prefab': rel, 'path': rel_path or '(root)', 'parent_chain': ch[:-1] or ['(prefab asset root)'], 'layout_owner': owner,
                          'layout': lay, 'binding_review': '；'.join(hits) if hits else '未在 Auto/逻辑代码里按名查找：装饰节点或由父节点整体显隐'})

TARGETS = [os.path.join(WT, p).replace('\\', '/') for p in [
    'client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.cs',
    'client/Assets/Scripts/UI/Actv/FishingGame/FishingGameNavigation.cs',
    'client/Assets/Scripts/UI/Actv/FishingGame/UiFishingResult.cs',
    'client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.FishingGame.cs',
    'client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.FishingGame.RedPoint.cs',
    'client/Assets/Scripts/UI/Actv/FishingGame/FishingGameDirectTabs.cs',
    'client/Assets/Scripts/UI/Actv/FishingGame/FishingGameText.cs',
    'client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.ActivityLayout.cs',
    'client/Assets/Scripts/UI/Actv/UIActvMainPanel.cs',
    'client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.cs',
    'client/Assets/Res/UI/Prefab/FishingGame/UIActivityFishGame.prefab',
    'client/Assets/Res/UI/Prefab/FishingGame/UiFishingResult.prefab',
]]
json.dump({'references': refs, 'targets': TARGETS, 'nodes': all_nodes}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
from collections import Counter
print(len(all_nodes), 'nodes', Counter(n['prefab'] for n in all_nodes))
print('bound', sum(1 for n in all_nodes if not n['binding_review'].startswith('未')))

# ---- 人工核对补充（读代码确认，非猜测）----
d = json.load(open(OUT, encoding='utf-8'))
NOTES = {
    'SafeArea/Content/BtnPkg': ('runtime code UIActivityFishGame.ActivityLayout.cs FitShortcutRows (L85-104): y = BtnBook.y - max(192, 第一行文字高+144)',),
    'SafeArea/Content/BtnGift': ('runtime code UIActivityFishGame.ActivityLayout.cs FitShortcutRows (L85-104): y = BtnBook.y - max(192, 第一行文字高+144)',),
    'SafeArea/Content/BtnPiggyBank': ('runtime code UIActivityFishGame.ActivityLayout.cs FitShortcutRows: y = 第二行 y - max(192, 第二行文字高+144)',),
    'SafeArea/Content/BtnBook': ('prefab anchors 右上 (-216,-292)；作为第一行基准被 FitShortcutRows 读取',),
    'SafeArea/Content/BtnRank': ('prefab anchors 右上 (-72,-292)；FitShortcutRows 读其 Text 高度',),
}
for n in d['nodes']:
    if n['prefab'].endswith('UIActivityFishGame.prefab'):
        if n['path'] in NOTES:
            n['layout_owner'] = NOTES[n['path']][0]
        if n['path'].startswith('SafeArea/Content3/ChoosePop'):
            n['binding_review'] = 'UIActivityFishGame.cs ShowMultipliers 运行时 Find($"ChoosePop{q}")，只显示 ChoosePop3，子项按序号绑定倍数'
            if n['path'].count('/') == 2:
                n['layout_owner'] = 'self GridLayoutGroup；UIActivityFishGame.MultiplierLayout.cs FitMultiplierPanel 按可见项数改 constraintCount/sizeDelta'
json.dump(d, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('notes applied')
