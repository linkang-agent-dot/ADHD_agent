"""合并各模块真实改前排查，统一维护根会话GUI证据入口。"""
import json
from pathlib import Path

ROOT = Path(__file__).parent
WT = Path('E:/x3p-wt-fishing-web-restore-20261112')
combined = {'references': [], 'targets': [], 'nodes': []}
for rel in ['reports/main/inspection.json', 'reports/piggy/inspection.json', 'reports/results/inspection-full.json']:
    path = ROOT / rel
    data = json.loads(path.read_text(encoding='utf-8-sig'))
    assert isinstance(data, dict) and isinstance(data['nodes'], list), path
    for key in combined:
        combined[key].extend(data[key])
for rel in ['client/Assets/Scripts/UI/Actv/FishingGame/UiFishGet.cs',
            'client/Assets/Scripts/UI/Actv/FishingGame/UiFishingResult.Harvest.cs',
            'client/Assets/Scripts/UI/Actv/FishingGame/FishingGameCatchPresentation.cs',
            'client/Assets/Scripts/UI/Actv/UIActvMainPanel.FishingMaster.cs',
            'client/Assets/Scripts/Config/DisplayKeyConfig.cs',
            'client/Assets/Editor/Config/DisplayKey/Display_FishingGame.asset',
            'client/Assets/Res/Config/DisplayKey/Path_FishingGame.asset']:
    combined['targets'].append(str(WT / rel))
for target in list(combined['targets']):
    if target.endswith('.cs'):
        combined['targets'].append(target+'.meta')
combined['targets'].append(str(ROOT/'register_approved_assets.py'))
for key in ['references', 'targets']:
    combined[key] = list(dict.fromkeys(str(Path(x).resolve()) for x in combined[key]))
inspection = ROOT / 'inspection.json'
inspection.write_text(json.dumps(combined, ensure_ascii=False, indent=2), encoding='utf-8')
manifest = ROOT / 'gui-evidence.json'
data = json.loads(manifest.read_text(encoding='utf-8-sig'))
data['inspection'] = str(inspection)
data['recording_required'] = True
manifest.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'references':len(combined['references']), 'targets':len(combined['targets']), 'nodes':len(combined['nodes'])}))
