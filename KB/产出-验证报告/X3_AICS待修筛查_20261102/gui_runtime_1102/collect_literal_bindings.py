from pathlib import Path
import re, json

project=Path(r'E:\x3-gui-runtime-20261102')
prefabs=['Assets/Res/UI/Prefab/Marquee/UIMarqueeRuntip.prefab',
         'Assets/Res/UI/Prefab/ActvGuildRegatta/UIActvGuildRegattaBoard.prefab',
         'Assets/Res/UI/Prefab/Public/UITopResource.prefab']
items=[]
for prefab in prefabs:
    source=(project/prefab).read_text(encoding='utf-8-sig')
    docs=[(int(t),int(i),body) for t,i,body in re.findall(r'--- !u!(\d+) &(-?\d+)(?: stripped)?\r?\n(.*?)(?=--- !u!|\Z)',source,re.S)]
    names={};parents={};transform_game={};game_transform={}
    for kind,id,body in docs:
        if kind==1:
            m=re.search(r'^  m_Name: (.*)$',body,re.M)
            if m:names[id]=m.group(1).strip('"')
        if kind in (4,224):
            g=re.search(r'm_GameObject: \{fileID: (-?\d+)\}',body)
            p=re.search(r'm_Father: \{fileID: (-?\d+)\}',body)
            if g and p:
                transform_game[id]=int(g.group(1));game_transform[int(g.group(1))]=id;parents[id]=int(p.group(1))
    def path_of(game):
        parts=[];t=game_transform.get(game)
        while t:
            g=transform_game.get(t)
            if g not in names:return None
            parts.append(names[g]);t=parents.get(t)
        return '/'.join(reversed(parts[:-1]))  # omit the root prefab's name
    for kind,id,body in docs:
        if kind!=114:continue
        g=re.search(r'm_GameObject: \{fileID: (-?\d+)\}',body)
        if not g:continue
        node=path_of(int(g.group(1)))
        if node is None:continue
        for key,typ in [('m_Sprite','Sprite'),('m_Font','Font')]:
            m=re.search(r'\b'+key+r': \{fileID: (-?\d+)(?:, guid: ([0-9a-f]+), type: \d+)?\}',body)
            if m:
                styles=[]
                if typ=='Font':
                    block=re.search(r'  m_FontData:\s*\n(.*?)(?=^  \S|\Z)',body,re.S|re.M)
                    if block:
                        for field,value in re.findall(r'^    (m_\w+): ([-.\d]+)\s*$',block.group(1),re.M):
                            styles.append({'path':'m_FontData.'+field,'number':float(value)})
                else:
                    fields=['m_Type','m_PreserveAspect','m_FillCenter','m_FillMethod','m_FillAmount','m_FillClockwise','m_FillOrigin','m_UseSpriteMesh','m_PixelsPerUnitMultiplier']
                    for field in fields:
                        value=re.search(r'^  '+field+r': ([-.\d]+)\s*$',body,re.M)
                        if value:styles.append({'path':field,'number':float(value.group(1))})
                for field in ['m_RaycastTarget','m_Maskable']:
                    value=re.search(r'^  '+field+r': ([-.\d]+)\s*$',body,re.M)
                    if value:styles.append({'path':field,'number':float(value.group(1))})
                color=re.search(r'^  m_Color: \{r: ([-.\d]+), g: ([-.\d]+), b: ([-.\d]+), a: ([-.\d]+)\}',body,re.M)
                rgba=dict(zip(['r','g','b','a'],map(float,color.groups()))) if color else None
                items.append({'prefab':prefab,'node':node,'kind':typ,'guid':m.group(2) or '', 'fileId':int(m.group(1)),'styles':styles,'hasColor':bool(color),'color':rgba})
dest=project/'literal_bindings.json';dest.write_text(json.dumps({'items':items},indent=2),encoding='utf-8')
Path(__file__).with_name('literal_bindings.json').write_bytes(dest.read_bytes())
print('exact original-prefab resource bindings',len(items))
