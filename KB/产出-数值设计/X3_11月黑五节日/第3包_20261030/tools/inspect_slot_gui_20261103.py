"""Read existing YAML only; write external GUI inspection evidence, never Unity assets."""
from pathlib import Path
import json,sys,hashlib
kb=Path(__file__).resolve().parent.parent
out=kb/'GUI补齐_20261103'
wt=Path(r'C:\x3p-wt-bf-week3-mech-20261030')
src=(kb/'tools/validate_slot_machine_prefab.py').read_text(encoding='utf-8')
src=src[:src.index('main=root/')]
sys.argv=['inspect','--repo',str(wt),'--output',str(out/'parse.json')]
ns={};exec(compile(src,'parser','exec'),ns)
base=wt/'client/Assets/Res/UI/Prefab'
refs=[base/'ActvWineCup/UIWineCup.prefab',base/'Activity/UIActvExchange.prefab']
refs += [base/'SlotMachine'/x for x in ['UISlotMachine.prefab','UISlotMachineDaily.prefab','UISlotMachineRules.prefab']]
nodes=[]
for file in refs:
    assert file.is_file(),file
    paths,components,classes=ns['parse'](file)
    print(file.name,[p for p in paths if p.count('/')<=3][:22])
    for path,gid in paths.items():
        if path.count('/')<=4 or any(x in path for x in ['/SlotPanel/','/DailyPanel/','/RulePanel/']):
            bodies=[b for k,b in components.get(gid,[]) if k in ['224','114','222']]
            if not bodies:continue
            nodes.append(dict(path=file.name+':'+path,parent_chain=path.split('/')[:-1] or ['prefab root'],layout_owner='Serialized UGUI RectTransform/layout components; frozen Builder controls generated layout',layout=dict(serialized_components=bodies),binding_review='UISlotMachine and Auto binding; Daily/Rules handlers; native UIActvExchange and ExchangeItem; WineCup Canvas/safe area/top bar source pattern'))
files=[wt/'client/Assets/GameMainLogicEditor/SlotMachine/SlotMachinePrefabBuilder.cs',wt/'client/Assets/Scripts/UI/Gen/Auto_UISlotMachine.cs']
files += [wt/'client/Assets/Scripts/UI/SlotMachine'/n for n in ['UISlotMachine.cs','UISlotMachineDaily.cs','UISlotMachineRules.cs','UISlotMachineStages.cs','UISlotMachineShop.cs','UISlotMachineResult.cs','SlotMachineViewRules.cs','UISlotMachineShop.cs.meta','UISlotMachineResult.cs.meta','SlotMachineViewRules.cs.meta']]
files += [base/'SlotMachine'/(n+s) for n in ['UISlotMachine','UISlotMachineDaily','UISlotMachineRules','UISlotMachineStages','UISlotMachineShop','UISlotMachineResult'] for s in ['.prefab','.prefab.meta']]
(out/'inspection.json').write_text(json.dumps(dict(references=list(map(str,refs)),targets=list(map(str,files)),nodes=nodes),ensure_ascii=False,indent=2),encoding='utf-8')
p=out/'gui-evidence.json';m=json.loads(p.read_text(encoding='utf-8'))
m.update(inspection=str(out/'inspection.json'),targets={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in files if f.is_file()},recording_required=True,blocker='Offline implementation only. Shared Unity, main-source recompilation and second Editor forbidden; runtime conditions go to leader.')
p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print('ACTUAL_INSPECTION_NODES',len(nodes),'PLANNED_TARGETS',len(files))
