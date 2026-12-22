# -*- coding: utf-8 -*-
"""从 prefab YAML 实际导出目标节点（父链/锚点/坐标/尺寸/组件），生成 GUI SOP inspection.json。
用法: python export_inspection.py <WT> <out.json>
只读：只解析 prefab 文本，不写工程。"""
import sys, re, json, os

WT, OUT = sys.argv[1], sys.argv[2]
A = os.path.join(WT, 'client', 'Assets')
PAT = r': \{x: ([-\d.e]+), y: ([-\d.e]+)\}'


def load(p):
    t = open(p, encoding='utf-8').read()
    docs = re.split(r'^--- !u!(\d+) &(\d+)(.*)$', t, flags=re.M)
    objs = {}
    for i in range(1, len(docs), 4):
        objs[docs[i + 1]] = (docs[i], docs[i + 3], docs[i + 2])
    go, tr, comp = {}, {}, {}
    for fid, (cls, b, e) in objs.items():
        if 'stripped' in e:
            continue
        if cls == '1':
            go[fid] = re.search(r'm_Name: (.*)', b).group(1).strip()
            comp[fid] = re.findall(r'component: \{fileID: (\d+)\}', b)
        if cls == '224':
            g = re.search(r'm_GameObject: \{fileID: (\d+)\}', b)
            p = re.search(r'm_Father: \{fileID: (\d+)\}', b)
            if not g or not p:
                continue

            def f(k):
                m = re.search(k + PAT, b)
                return list(m.groups()) if m else None
            tr[fid] = dict(g=g.group(1), p=p.group(1), pos=f('m_AnchoredPosition'), size=f('m_SizeDelta'),
                           amin=f('m_AnchorMin'), amax=f('m_AnchorMax'), pivot=f('m_Pivot'))

    def chain(tf):
        out, cur = [], tr[tf]['p']
        while cur in tr and len(out) < 30:
            out.insert(0, go.get(tr[cur]['g'], '?'))
            cur = tr[cur]['p']
        return out

    def comps(g):
        r = []
        for c in comp.get(g, []):
            cls, b, _ = objs.get(c, ('?', '', ''))
            if cls == '224':
                continue
            s = re.search(r'm_Script: \{fileID: -?\d+, guid: (\w+)', b)
            r.append('MonoBehaviour:' + s.group(1) if s else 'class' + cls)
        return r
    return go, tr, chain, comps


TARGETS = {
    'Res/UI/Prefab/Activity/UIActvCrafting.prefab': ['Animation/OtherReward', 'Middle/Jump', 'Animation/Bottom'],
    'Res/UI/Prefab/Common/ProgressBar/CommonlyBar.prefab': ['CommonlyBar'],
    'Res/UI/Prefab/Activity/UIActvTaskTemplate.prefab': ['Page/List', 'Animation/Top'],
    'Res/UI/Prefab/SlotMachine/UISlotMachine.prefab': ['SlotPanel/Spin', 'SlotPanel/Bet', 'SlotPanel/Cost', 'Root/StageBar',
                                                       'Middle/Jump', 'Animation/OtherReward'],
    'Res/UI/Prefab/SlotMachine/UISlotMachineDaily.prefab': ['DailyPanel/Row0', 'DailyPanel/Close'],
}
BINDING = {
    'OtherReward': 'UIActvCrafting.ShowBoxItemInfos/ShowCraftingInfo 绑 BoxGroup/Item(ItemUnitView UIItemTemplate+Num+Receive+Red)+Slider+txt _num；老虎机 UISlotMachine.Controls 按同路径绑阶段行',
    'Jump': 'UIActvCrafting.OnBtnJumpTrigger 切 Jump/Btn/Img；老虎机 Controls.OnSkipToggle 同路径，GamePlayerPrefs 按角色存',
    'Bottom': '福箱单抽/全开（仅文字无消耗图标）→ 不复用；按钮照 P2：沿用 SlotPanel/Spin+Bet',
    'CommonlyBar': '通用 TFWSlider 进度条（UIHeroLottery/UIGachaTipNew/CoinPusher 同用）；老虎机 Controls 设 value + 子节点 Count',
    'List': 'UIActvTaskTemplate: LoopVerticalScrollRect.Create<ActvTaskTemplate>；老虎机每日改 Create<SlotDailyTaskRow> 绑同名行节点',
    'Top': 'SetActivityBaseInfo 标题/时间/说明/背景',
    'Spin': 'Auto_UISlotMachine mSpin→OnSpin；mSpinText 隐藏，新增 CostIcon/CostNum 由 Controls 绑定',
    'Bet': 'Auto_UISlotMachine mBetButton→OnBet 循环倍率；mBet 显示 ×N；新增 BetLabel「消耗倍数」',
    'Cost': 'Auto_UISlotMachine mCostIcon/mCost「持有/消耗」→ 隐藏；持有在顶部资源栏，消耗上按钮',
    'StageBar': 'UISlotMachine.V5.RefreshV5Stages 手搭格子 → 删除，改福箱 OtherReward',
    'Row0': 'UISlotMachineDaily 手搭行 Row0..5 → 改现役任务模板',
    'Close': 'UISlotMachineDaily 关闭钮 → 现役模板宿主负责',
}

nodes, refs = [], []
for rel, keys in TARGETS.items():
    p = os.path.join(A, rel)
    if not os.path.exists(p):
        continue
    refs.append(p)
    go, tr, chain, comps = load(p)
    for tf, d in tr.items():
        name = go.get(d['g'], '?')
        full = '/'.join(chain(tf) + [name])
        hit = next((k for k in keys if full.endswith('/' + k) or full == k), None)
        if not hit:
            continue
        nodes.append(dict(
            path=p + '::' + full, parent_chain=chain(tf) or ['(prefab root: ' + os.path.basename(p) + ')'],
            layout_owner='Serialized RectTransform（父节点无 LayoutGroup，位置由 Builder+Layout JSON 写死）',
            layout=dict(anchoredPosition=d['pos'], sizeDelta=d['size'], anchorMin=d['amin'], anchorMax=d['amax'],
                        pivot=d['pivot'], components=comps(d['g'])),
            binding_review=BINDING.get(hit.split('/')[-1], '见 targets 代码')))

S = os.path.join(A, 'Scripts', 'UI', 'SlotMachine')
E = os.path.join(A, 'GameMainLogicEditor', 'SlotMachine')
out = dict(
    references=refs + [os.path.join(A, 'Scripts', 'UI', 'Actv', n) for n in ('UIActvCrafting.cs', 'ActvTaskTemplate.cs', 'UIActvTaskTemplate.cs')],
    targets=[os.path.join(S, f) for f in ('UISlotMachine.cs', 'UISlotMachine.V5.cs', 'UISlotMachine.Controls.cs', 'UISlotMachineDaily.cs')]
    + [os.path.join(E, f) for f in ('SlotMachinePrefabBuilder.cs', 'SlotMachineGuiLayout.json')],
    nodes=nodes)
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('nodes', len(nodes), 'refs', len(refs))
for n in nodes:
    print(' ', n['path'].split('::')[1])
