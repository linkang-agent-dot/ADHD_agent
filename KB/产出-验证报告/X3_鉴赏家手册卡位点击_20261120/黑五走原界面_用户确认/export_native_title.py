import json,re
from pathlib import Path
ROOT=Path(__file__).parent
raw=Path('C:/x3-project/client/Assets/Res/UI/Prefab/CardBook/UICardBookEntrance.prefab').read_text(encoding='utf-8-sig')
docs={m.group(1):m.group(0) for m in re.finditer(r'^--- !u!\d+ &(-?\d+)[^\n]*\n(?:(?!^--- !u!).*\n?)*',raw,re.M)}
names={k:re.search(r'^  m_Name: (.*)$',v,re.M).group(1).strip('"') for k,v in docs.items() if v.startswith('--- !u!1 ') and re.search(r'^  m_Name: (.*)$',v,re.M)}
rects={k:v for k,v in docs.items() if v.startswith('--- !u!224 ') and re.search(r'^  m_GameObject:',v,re.M) and re.search(r'^  m_Father:',v,re.M)}
def path(k):
    parts=[]
    while k in rects:
        d=rects[k];g=re.search(r'^  m_GameObject: \{fileID: (\d+)\}',d,re.M).group(1);parts.append(names.get(g,g));k=re.search(r'^  m_Father: \{fileID: (\d+)\}',d,re.M).group(1)
    return '/'.join(reversed(parts))
candidates=[k for k in rects if path(k).endswith('/Title1')]
assert len(candidates)==1,[(k,path(k)) for k in candidates]
key=candidates[0]
doc=rects[key];go=re.search(r'^  m_GameObject: \{fileID: (\d+)\}',doc,re.M).group(1)
text=next(v for v in docs.values() if f'  m_GameObject: {{fileID: {go}}}\n' in v and 'm_FontData:' in v)
data={'path':path(key),'rect':{k:v for k,v in re.findall(r'^  (m_AnchorMin|m_AnchorMax|m_AnchoredPosition|m_SizeDelta|m_Pivot): (.+)$',doc,re.M)},'font':{k:v for k,v in re.findall(r'^\s+(m_FontSize|m_BestFit|m_MinSize|m_MaxSize|m_HorizontalOverflow|m_VerticalOverflow): (.+)$',text,re.M)}}
(ROOT/'native-title-layout.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
p=ROOT/'inspection.json';inspection=json.loads(p.read_text(encoding='utf-8'));inspection['nodes'][1]['layout']['native_export']=data;inspection['references'].append(str(ROOT/'native-title-layout.json'));p.write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(data,ensure_ascii=False))
