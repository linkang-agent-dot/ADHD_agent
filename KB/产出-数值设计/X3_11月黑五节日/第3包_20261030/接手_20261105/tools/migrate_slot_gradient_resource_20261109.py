from pathlib import Path
import re,json,hashlib,subprocess
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');p=W/'client/Assets/Res/UI/Prefab/SlotMachine/UISlotMachine.prefab'
raw=p.read_bytes();(O/'UISlotMachine_旧渐变原像.prefab').write_bytes(raw);s=raw.decode('utf-8');nl='\r\n' if '\r\n' in s else '\n'
matches=list(re.finditer(r'^--- !u!(\d+) &(\d+)\r?\n',s,re.M));found=[(m,matches[i+1].start() if i+1<len(matches) else len(s)) for i,m in enumerate(matches) if m.group(2)=='4762195282099007274'];assert len(found)==1
m,end=found[0];old=s[m.start():end];assert '45facfdc6a639f041b007c036dc527b8' in old and all(k in old for k in ['_gradientType:','_blendMode:','_modifyVertices:','_effectGradient:'])
prefix=old[:old.index('  _gradientType:')].replace('45facfdc6a639f041b007c036dc527b8','3fb48d82dc0e94a2b9246d17d04f8748')
fields=['  m_Direction: 1','  m_Color1: {r: 0.99607843, g: 0.99215686, b: 0.6392157, a: 1}','  m_Color2: {r: 0.9372549, g: 0.81960785, b: 0.45882353, a: 1}','  m_Color3: {r: 1, g: 1, b: 1, a: 1}','  m_Color4: {r: 1, g: 1, b: 1, a: 1}','  m_Rotation: 0','  m_Offset1: 0','  m_Offset2: 0','  m_GradientStyle: 0','  m_ColorSpace: -1','  m_IgnoreAspectRatio: 1']
new=s[:m.start()]+prefix+nl.join(fields)+nl+s[end:];assert '45facfdc6a639f041b007c036dc527b8' not in new;p.write_bytes(new.encode('utf-8'))
paths=['client/Assets/GameMainLogicEditor/SlotMachine/SlotMachinePrefabBuilder.cs','client/Assets/Res/UI/Prefab/SlotMachine/UISlotMachine.prefab'];subprocess.run(['git','-C',str(W),'add','--',*paths],check=True)
ledger=json.loads((O/'gui-guid-evidence.json').read_text(encoding='utf-8'));ledger['targets']={str(W/x):hashlib.sha256((W/x).read_bytes()).hexdigest() for x in paths};(O/'gui-guid-evidence.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8');print('Only legacy title effect migrated; same GO/component IDs, font, bounds, binding, original two gold endpoints preserved')
