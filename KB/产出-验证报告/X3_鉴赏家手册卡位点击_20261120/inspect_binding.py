"""Read-only handbook binding inspection from exact Git trees; no Unity access."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent
REPO = 'C:/x3-project'
UI = 'client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs'
PREFAB = 'client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab'
CARD = 'client/Assets/Res/UI/Prefab/Common/Item/MiniGameCard.prefab'
ITEM = 'client/Assets/Scripts/UI/CardBook/MiniGameCardItem.cs'
GUID = '46489831c31926e47b8a6689a94635a0'


def git(ref, path):
    return subprocess.check_output(['git', '-C', REPO, 'show', f'{ref}:{path}']).decode('utf-8-sig')


def blocks(text):
    return {int(m[2]): (int(m[1]), m[3]) for m in re.finditer(
        r'^--- !u!(\d+) &(\d+)[^\n]*\n(.*?)(?=^--- !u!|\Z)', text, re.M | re.S)}


def inspect(ref):
    ui, prefab, card, item = [git(ref, p) for p in (UI, PREFAB, CARD, ITEM)]
    docs = blocks(prefab)
    slot_id = next(k for k, (typ, s) in docs.items() if typ == 1 and '\n  m_Name: Slot\n' in s)
    transform_id = next(k for k, (typ, s) in docs.items() if typ == 224 and f'm_GameObject: {{fileID: {slot_id}}}' in s)
    chain, layout = [], {}
    tid = transform_id
    while tid:
        typ, s = docs[tid]
        gid = int(re.search(r'm_GameObject: \{fileID: (\d+)\}', s)[1])
        name = re.search(r'^  m_Name: (.*)$', docs[gid][1], re.M)[1]
        chain.append(name)
        layout[name] = {k: v for k, v in re.findall(r'^  (m_(?:AnchorMin|AnchorMax|Pivot|SizeDelta|LocalScale|AnchoredPosition)): (.*)$', s, re.M)}
        tid = int(re.search(r'm_Father: \{fileID: (\d+)\}', s)[1])
    instances = [(k, s) for k, (typ, s) in docs.items() if typ == 1001 and f'm_SourcePrefab: {{fileID: 100100000, guid: {GUID}' in s]
    assert len(instances) == 1, 'handbook uses one shared slot template'
    assert f'm_TransformParent: {{fileID: {transform_id}}}' in instances[0][1]
    card_docs = blocks(card)
    view_id, view = next((k, s) for k, (_, s) in card_docs.items() if 'guid: e217ac217c20d6e4898ebefbf26e081e' in s)
    listener_id, listener = next((k, s) for k, (_, s) in card_docs.items() if 'guid: 1da2a900e79078449848779d2f553a64' in s)
    assert re.search(r'm_GameObject: (.*)', view)[1] == re.search(r'm_GameObject: (.*)', listener)[1]
    onload = ui.split('protected override void OnLoad()', 1)[1].split('protected override void OnShown()', 1)[0]
    fixed = 'cardTemplate.TriggerListener = cardTemplate.GetComponent<EventTriggerListener>();' in onload
    assert 'if (TriggerListener != null)' in item
    assert 'TriggerListener.AddListener(EventTriggerType.Click' in item
    assert 'UIHelper.CreateAndRefreshChildren(m_GoGrid.transform, cards.Count, (i, t) => RefreshSlot(cards[i], t), m_GoSlot);' in ui
    return {'ref': ref, 'template_path': '/'.join(reversed(chain)) + '/Card', 'parent_chain': list(reversed(chain)),
            'layout': layout, 'template_instances': len(instances), 'slot_active': re.search(r'm_IsActive: (\d+)', docs[slot_id][1])[1],
            'component_fileID': view_id, 'listener_fileID': listener_id, 'serialized_listener': re.search(r'TriggerListener: (.*)', view)[1],
            'listener_enabled': re.search(r'm_Enabled: (\d+)', listener)[1],
            'template_binding_in_onload': fixed, 'coverage': 'All chapters and normal/black tabs use RefreshPage -> same m_GoSlot clone -> RefreshSlot.',
            'ui_sha256': hashlib.sha256(ui.encode()).hexdigest()}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(__doc__)
    ap.add_argument('ref')
    ap.add_argument('--output', required=True)
    ap.add_argument('--require-fixed', action='store_true')
    a = ap.parse_args()
    result = inspect(a.ref)
    Path(a.output).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False))
    raise SystemExit(1 if a.require_fixed and not result['template_binding_in_onload'] else 0)
