"""导出现役参考节点（ItemObtain 礼包区箭头 / 价格按钮 / 酒馆特供页签）的父链与 RectTransform，写 inspection.json。
本任务只出效果图，不改 prefab；targets = 本轮要交付的效果图与评审页。"""
from pathlib import Path
import json, re

ROOT = Path(__file__).resolve().parent
CLIENT = Path(r'C:\x3-project\client\Assets')
PREFABS = {
    'UIIOPackContent': CLIENT / 'Res/UI/Prefab/ItemObtain/UIIOPackContent.prefab',
    'UIWeekSpecialPack': CLIENT / 'Res/UI/Prefab/Recharge/UIWeekSpecialPack.prefab',
}
WANT = {'UIIOPackContent': ['Arrow', 'Left', 'Right', 'UIBtnPurchase', 'Discount', 'Name', 'Limit'],
        'UIWeekSpecialPack': ['TabParent', 'Tab', 'LoopList', 'Content']}

def parse(p):
    docs = {}
    for d in re.split(r'\n--- ', p.read_text(encoding='utf-8')):
        m = re.match(r'!u!(\d+) &(-?\d+)', d)
        if m:
            docs[m.group(2)] = (m.group(1), d)
    return docs

def nodes_of(name, p):
    docs = parse(p)
    go_name, go_rt, rt_parent, rt_go = {}, {}, {}, {}
    for fid, (t, d) in docs.items():
        if t == '1':
            go_name[fid] = re.search(r'm_Name: (.*)', d).group(1).strip()
        if t in ('224', '4'):
            g = re.search(r'm_GameObject: \{fileID: (-?\d+)\}', d)
            f = re.search(r'm_Father: \{fileID: (-?\d+)\}', d)
            if g:
                go_rt[g.group(1)] = fid; rt_go[fid] = g.group(1)
            rt_parent[fid] = f.group(1) if f else '0'
    out = []
    for gid, n in go_name.items():
        if not any(n == w or n.startswith(w) for w in WANT[name]):
            continue
        rt = go_rt.get(gid)
        if not rt:
            continue
        chain, cur = [], rt_parent.get(rt, '0')
        while cur not in ('0', None) and cur in rt_go:
            chain.append(go_name.get(rt_go[cur], '?')); cur = rt_parent.get(cur, '0')
        d = docs[rt][1]
        lay = {k: (re.search(rf'{k}: (\{{[^}}]*\}})', d).group(1) if re.search(rf'{k}: (\{{[^}}]*\}})', d) else None)
               for k in ('m_AnchorMin', 'm_AnchorMax', 'm_AnchoredPosition', 'm_SizeDelta', 'm_Pivot')}
        comps = [docs[c][0] for c in re.findall(r'component: \{fileID: (-?\d+)\}', docs[gid][1]) if c in docs]
        sprite = None
        for c in re.findall(r'component: \{fileID: (-?\d+)\}', docs[gid][1]):
            if c in docs:
                s = re.search(r'm_Sprite: \{fileID: -?\d+, guid: ([0-9a-f]{32})', docs[c][1])
                if s: sprite = s.group(1)
        out.append(dict(path=f'{name}/' + '/'.join(reversed(chain)) + ('/' if chain else '') + n,
                        parent_chain=list(reversed(chain)),
                        layout_owner=(chain[0] if chain else name) + '（父节点 RectTransform；未见 LayoutGroup 时以 anchor 定位）',
                        layout=dict(lay, component_class_ids=comps, sprite_guid=sprite),
                        binding_review=f'代码绑定见 Scripts/UI/Gen/Auto_UIItemObtain.GiftPack.cs / UIIOPackContent.cs（Arrow、Arrow/Left、Arrow/Right、UIBtnPurchase、Discount）' if name == 'UIIOPackContent'
                        else 'UIWeekSpecialPack.cs：mTabGroupControllerTabParent.AddAnyButtonClickEvent(OnClickTab)，三档 tab 每日/每周/每月'))
    return out

nodes = []
for k, p in PREFABS.items():
    nodes += nodes_of(k, p)
targets = [str(ROOT / 'build_layout.py'), str(ROOT / 'build_review_v2.py'),
           str(ROOT / '多倍券专区v2_分类与切档_效果图待确认_单文件.html')]
insp = dict(references=[str(p) for p in PREFABS.values()] + [
    str(CLIENT / 'Scripts/UI/ItemObtain/UIIOPackContent.cs'), str(CLIENT / 'Scripts/UI/Common/UIItemObtain.cs'),
    str(CLIENT / 'Scripts/UI/Recharge/UIWeekSpecialPack.cs'),
    r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\双倍礼包专页_20261109\candidates\03_引导弹窗_仅原生关闭键\03_引导弹窗_仅原生关闭键.png'],
    targets=targets, nodes=nodes,
    note='本任务只交效果图与评审 HTML，不改 prefab/代码；节点导出用于让效果图里的箭头/价格按钮/页签对齐现役结构。')
(ROOT / 'inspection.json').write_text(json.dumps(insp, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(nodes), 'nodes'); [print(n['path']) for n in nodes]
