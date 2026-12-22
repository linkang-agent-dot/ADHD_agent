import json
from pathlib import Path

root = Path(__file__).resolve().parent / '续册开发_20261120'
work = Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
ui = work / 'client/Assets/Scripts/UI/CardBook'
targets = [str(ui / name) for name in ['UICardBook.cs', 'UICardBookFestival.cs', 'UICardBookHandbook.cs']]
nodes = []
for name, suffixes in [
    ('festival', ['BtnSwitchRoot/Layout/Title1', 'GrandShowcase/AwardCompleteState', 'GrandShowcase/done/Button9']),
    ('normal', ['Top/MiniGame_icon_topBg/Name', 'Top/AwardCompleteState']),
    ('handbook', ['TxtTitle', 'Footer', 'GridViewport/Grid/Slot/Card']),
]:
    trees = json.loads((root / (name + '-tree.json')).read_text(encoding='utf-8'))
    def walk(node, chain):
        path = '/'.join(chain + [node['name']])
        if any(path.endswith(suffix) for suffix in suffixes):
            nodes.append({'path': path, 'parent_chain': chain, 'layout_owner': 'Existing prefab RectTransform; unchanged',
                'layout': {key: value for key, value in node.items() if key != 'children'},
                'binding_review': 'Read OnLoad/OnAutoLoad and current refresh/claim handlers; reuse existing title, award state and claim button; no new coordinates.'})
        for child in node.get('children', []): walk(child, chain + [node['name']])
    for tree in trees: walk(tree['tree'], [])
assert len(nodes) >= 5, nodes
inspection = {'references': [str(work / 'client/Assets/Scripts/UI/Gen/Auto_UICardBookFestival.cs'),
    str(ui / 'UICardBookDailyPack.cs')], 'targets': targets, 'nodes': nodes,
    'runtime_limit': 'User forbids shared Unity/main-repo writes; this is static prefab/binding inspection, not runtime acceptance.'}
path = root / 'inspection.json'
path.write_text(json.dumps(inspection, ensure_ascii=False, indent=2), encoding='utf-8')
manifest = root / 'gui-evidence.json'
value = json.loads(manifest.read_text(encoding='utf-8'))
value['inspection'] = str(path)
manifest.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
print('inspected nodes:', len(nodes))
