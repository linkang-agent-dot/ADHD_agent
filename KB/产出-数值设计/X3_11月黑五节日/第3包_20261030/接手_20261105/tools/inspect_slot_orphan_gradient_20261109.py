from pathlib import Path
import re,json
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
p=W/'client/Assets/Res/UI/Prefab/SlotMachine/UISlotMachine.prefab';s=p.read_text(encoding='utf-8');blocks={m.group(2):{'type':m.group(1),'body':s[m.end():n.start()] if (n:=re.search(r'^--- !u!',s[m.end():],re.M)) else ''} for m in []}
matches=list(re.finditer(r'^--- !u!(\d+) &(\d+)\r?\n',s,re.M));blocks={m.group(2):{'type':m.group(1),'body':s[m.end():matches[i+1].start() if i+1<len(matches) else len(s)]} for i,m in enumerate(matches)}
transforms={};gos={}
for key,b in blocks.items():
 body=b['body']
 if b['type']=='1':gos[key]={'id':key,'name':re.search(r'^  m_Name: (.*)$',body,re.M)[1],'activeSelf':re.search(r'^  m_IsActive: (\d+)',body,re.M)[1]=='1'}
 elif b['type'] in ['4','224']:
  g=re.search(r'm_GameObject: \{fileID: (\d+)\}',body)[1];transforms[key]={'go':g,'father':re.search(r'm_Father: \{fileID: (\d+)\}',body)[1]}
result=[]
for key,b in blocks.items():
 if 'guid: 45facfdc6a639f041b007c036dc527b8' not in b['body']:continue
 g=re.search(r'm_GameObject: \{fileID: (\d+)\}',b['body'])[1];tr=next(k for k,v in transforms.items() if v['go']==g);chain=[]
 while tr!='0':
  t=transforms[tr];chain.append(gos[t['go']]);tr=t['father']
 result.append({'componentID':key,'gameObjectID':g,'parent_chain':list(reversed(chain)),'activeInHierarchy':all(r['activeSelf'] for r in chain),'legacy_contract_all_four':all(x in b['body'] for x in ['_gradientType:','_blendMode:','_modifyVertices:','_effectGradient:'])})
assert len(result)==1
(O/'旧渐变组件_实际父链.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False),flush=True)
