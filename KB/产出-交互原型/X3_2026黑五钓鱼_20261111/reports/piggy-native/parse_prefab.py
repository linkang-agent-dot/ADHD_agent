from pathlib import Path
import re,json,yaml,subprocess
R=Path(__file__).parent;s=(R/'native-UiFishingPiggyBank.txt').read_text(encoding='utf-8-sig');matches=list(re.finditer(r'^--- !u!(\d+) &(\d+)(?: stripped)?\s*$',s,re.M));objects={}
for i,m in enumerate(matches):
 body=s[m.end():matches[i+1].start() if i+1<len(matches) else len(s)];data=yaml.safe_load(body);objects[m[2]]={'class':int(m[1]),'line':s.count('\n',0,m.end())+1,'data':next(iter(data.values())) if data else {}}
gos={k:v for k,v in objects.items() if v['class']==1};trans={k:v for k,v in objects.items() if v['class']in[4,224] and 'm_GameObject'in v['data']};got={v['data']['m_GameObject']['fileID']:k for k,v in trans.items()};nodes=[]
def path(t):
 tr=trans[t]['data'];name=gos[str(tr['m_GameObject']['fileID'])]['data']['m_Name'];parent=str(tr['m_Father']['fileID']);return(path(parent)+'/' if parent in trans else '')+name
for t,v in trans.items():
 tr=v['data'];go=gos[str(tr['m_GameObject']['fileID'])];g=go['data'];components=[]
 for c in g['m_Component']:
  item=objects.get(str(c['component']['fileID']))
  if item and item['class']not in [4,224,222]:components.append({'line':item['line'],**item['data']})
 nodes.append({'path':path(t),'line':go['line'],'active':g['m_IsActive'],'rect':{k:tr[k] for k in ['m_LocalScale','m_AnchorMin','m_AnchorMax','m_AnchoredPosition','m_SizeDelta','m_Pivot','m_Children'] if k in tr},'components':components})
(R/'prefab-nodes.json').write_text(json.dumps(nodes,ensure_ascii=False,indent=2),encoding='utf-8');guids={c['m_Sprite']['guid'] for n in nodes for c in n['components'] if c.get('m_Sprite',{}).get('guid')};guids|={c['m_Script']['guid']for n in nodes for c in n['components']if c.get('m_Script',{}).get('guid')}
root=Path('C:/x3-project/client/Assets');paths=subprocess.check_output(['rg','-l','-g','*.meta','-e','|'.join(sorted(guids)),str(root/'Res/UI'),str(root/'Scripts/TFW')]) if (root/'Scripts/TFW').exists() else subprocess.check_output(['rg','-l','-g','*.meta','-e','|'.join(sorted(guids)),str(root/'Res/UI')]);mapping={}
for p in paths.decode('utf-8').splitlines():
 txt=Path(p).read_text(encoding='utf-8-sig');m=re.search(r'^guid: (\w+)',txt,re.M)
 if m:mapping[m[1]]=str(Path(p).with_suffix(''))
(R/'guid-map.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding='utf-8')
for n in nodes:
 vals=[{k:c[k]for k in ['m_Sprite','m_Text','m_FontSize','m_Color','m_Alignment','m_Type','m_PreserveAspect','m_Script']if k in c}for c in n['components']];print(n['path'].split('UiFishingPiggyBank/')[-1],n['active'],n['rect'].get('m_AnchoredPosition'),n['rect'].get('m_SizeDelta'),json.dumps(vals,ensure_ascii=False)[:220])
print('Resolved sprite paths:',json.dumps({g:p for g,p in mapping.items()if not p.endswith('.cs')},ensure_ascii=False))
