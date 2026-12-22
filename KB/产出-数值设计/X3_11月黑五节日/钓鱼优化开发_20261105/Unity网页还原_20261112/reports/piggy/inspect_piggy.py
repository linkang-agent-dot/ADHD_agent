from pathlib import Path
from datetime import datetime, timezone
import json, re

root = Path('E:/x3p-wt-fishing-web-restore-20261112')
prefab = root / 'client/Assets/Res/UI/Prefab/Activity/UIMonopolyPigBanck.prefab'
blocks = {int(m.group(2)): (int(m.group(1)), m.group(3)) for m in re.finditer(r'^--- !u!(\d+) &(\d+)\n(.*?)(?=^--- !u!|\Z)', prefab.read_text(encoding='utf-8'), re.M | re.S)}
names, transforms, components = {}, {}, {}
for key, (kind, text) in blocks.items():
    if kind == 1:
        names[key] = re.search(r'^  m_Name: (.*)$', text, re.M).group(1).strip("'")
    go = re.search(r'^  m_GameObject: \{fileID: (\d+)\}', text, re.M)
    if go:
        go = int(go.group(1))
        components.setdefault(go, []).append({'kind': kind, 'id': key, 'fields': text})
        if kind == 224:
            transforms[key] = {'go': go, 'parent': int(re.search(r'^  m_Father: \{fileID: (\d+)\}', text, re.M).group(1)), 'text': text}
def chain(key):
    t = transforms[key]
    return (chain(t['parent']) if t['parent'] in transforms else []) + [names[t['go']]]
nodes = []
for key, data in transforms.items():
    c = chain(key)
    rel = '/'.join(c[1:])
    if rel not in ['Pig', 'Pig/bg', 'Pig/img', 'Pig/Hammer ', 'Progress', 'Progress/Quantity/Img', 'Progress/Quantity/Text', 'Layout', 'Layout/Text', 'BtnSwitchTier', 'BtnSwitchTier/Label', 'TxtTierCd', 'TxtTierCdBg', 'UIBtnPurchase', 'RewardContent', 'Title', 'Bg']:
        continue
    fields = {m.group(1): m.group(2) for m in re.finditer(r'^  (m_(?:AnchorMin|AnchorMax|AnchoredPosition|SizeDelta|Pivot|LocalScale)): (.+)$', data['text'], re.M)}
    nodes.append({'path': rel, 'parent_chain': c[:-1], 'layout_owner': 'prefab RectTransform' if not rel.startswith('Layout/Text') else 'Layout HorizontalLayoutGroup', 'layout': fields, 'binding_review': 'Auto_UIMonopolyPigBanck.cs + UIMonopolyPigBanck.cs OnAutoLoad/RefreshView; fishing branch will use same existing nodes', 'components': [{k: v for k, v in x.items() if k != 'fields'} for x in components[data['go']]]})
out = {'references': [str(prefab), str(root / 'client/Assets/Scripts/UI/Gen/Auto_UIMonopolyPigBanck.cs'), 'C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/revision-v2/x3_views.js'], 'targets': [str(root / 'client/Assets/Scripts/UI/Actv/UIMonopolyPigBanck.cs'), str(root / 'client/Assets/Scripts/UI/Actv/UIMonopolyPigBanck.FishingGame.cs')], 'nodes': nodes, 'observations': ['三档按钮/倒计时节点已存在；无需改prefab YAML。', '原生UIBtnPurchase.Show需真实giftID；不能将钓鱼Pack cfgID当实例ID。', 'FishingGameRules只编服务端，客户端按同OrderRule配置字段读取。', '进度只读服务器state.piggyProgress，客户端不在购买回调清零或写购买标记。']}
out['targets'].append(str(root / 'client/Assets/Scripts/UI/Actv/UIMonopolyPigBanck.FishingGame.cs.meta'))
out['planned_nodes'] = [{'path': 'FishingDailyRules', 'template': 'TxtTierCd', 'parent_chain': ['UIMonopolyPigBanck'], 'layout_owner': 'fishing-only instance clone of measured native TxtTierCd', 'layout': {'anchor': 'center', 'size': [930, 100], 'position': 'TxtTierCd anchoredPosition + (0,-100)', 'fontSize': 24, 'bestFitMin': 20, 'bestFitMax': 24}, 'binding_review': 'TXT_FishingGame_Piggy_DailyRules; active only for fishing; no business state mutation'}]
Path(__file__).with_name('inspection.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
manifest = {'started_at': datetime.now(timezone.utc).isoformat(), 'inspection': 'inspection.json', 'targets': {}, 'views': ['piggy'], 'build': {}, 'runtime': []}
Path(__file__).with_name('inspection-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'nodes': len(nodes), 'paths': [x['path'] for x in nodes]}, ensure_ascii=False))
