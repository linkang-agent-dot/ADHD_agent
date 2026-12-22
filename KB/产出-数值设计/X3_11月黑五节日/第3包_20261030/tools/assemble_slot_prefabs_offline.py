"""Assemble only the six owned SlotMachine YAML assets, using inspected native nodes.

No Editor, bridge, server or main-workspace writes. Layout data is shared with the
Unity Builder. This proves serialized structure, never runtime/visual acceptance.
"""
from pathlib import Path
from collections import OrderedDict
import re,json,hashlib,subprocess

WT=Path(r'C:\x3p-wt-bf-week3-mech-20261030')
KB=Path(__file__).resolve().parent.parent
OUT=KB/'GUI补齐_20261103'
SPEC=json.loads((WT/'client/Assets/GameMainLogicEditor/SlotMachine/SlotMachineGuiLayout.json').read_text(encoding='utf-8'))
BASE=WT/'client/Assets/Res/UI/Prefab'
# Freeze the inspected prototype baseline: commits made by this task must not
# become the input of the next generation and duplicate the newly added nodes.
PROTOTYPE_COMMIT='eae88ca69bf0d5f02c974d49007dc95c8bf4e650'
def head(path):return subprocess.check_output(['git','-C',str(WT),'show',PROTOTYPE_COMMIT+':'+path]).decode('utf-8')
def field(body,name,value):
    pattern=r'^([ \t]*)'+re.escape(name)+r':[^\n]*$'
    if not re.search(pattern,body,re.M):raise ValueError('Missing serialized field '+name)
    return re.sub(pattern,lambda m:m[1]+name+': '+str(value),body,flags=re.M)
def scalar(v):return json.dumps(v,ensure_ascii=False)
def vec(x):return '{'+', '.join(k+': '+str(v) for k,v in zip(['x','y','z','w'],x))+'}'
def rgba(x):return '{'+', '.join(k+': '+str(v) for k,v in zip(['r','g','b','a'],x))+'}'
def fid(body,key):return re.search(re.escape(key)+r': \{fileID: (-?\d+)\}',body)[1]

class Prefab:
    def __init__(self,text):
        self.docs=OrderedDict();self.counter=7100000000000000
        self.stripped=set(re.findall(r'^--- !u!\d+ &(-?\d+) stripped\s*$',text,re.M))
        parts=re.split(r'^--- !u!(\d+) &(-?\d+)(?: stripped)?\s*$',text,flags=re.M)
        for i in range(1,len(parts),3):self.docs[parts[i+1]]=(parts[i],parts[i+2].lstrip('\n'))
        self.refresh()
    def refresh(self):
        self.names={};self.gotrans={};self.transgo={};self.parent={};self.components={}
        for i,(kind,b) in self.docs.items():
            if kind=='1':
                name=re.search(r'^  m_Name: (.*)$',b,re.M)
                if name:self.names[i]=name[1].strip('"')
            if 'm_GameObject: {fileID:' in b:
                g=fid(b,'m_GameObject');self.components.setdefault(g,[]).append(i)
                if kind in ['224','4']:self.gotrans[g]=i;self.transgo[i]=g;self.parent[i]=fid(b,'m_Father')
        self.paths={}
        def path(t):
            g=self.transgo[t];par=self.parent.get(t,'0')
            return (path(par)+'/' if par in self.transgo else '')+self.names[g]
        for t,g in self.transgo.items():self.paths[path(t)]=g
        self.root=next(g for g,t in self.gotrans.items() if self.parent.get(t)=='0')
        self.rootname=self.names[self.root]
    def alloc(self):
        while str(self.counter) in self.docs:self.counter+=1
        i=str(self.counter);self.counter+=1;return i
    def go(self,path):return self.paths[self.rootname+'/'+path] if path else self.root
    def body(self,i):return self.docs[i][1]
    def set(self,i,name,value):self.docs[i]=(self.docs[i][0],field(self.body(i),name,value))
    def component(self,g,needle):
        return next((i for i in self.components.get(g,[]) if needle in self.body(i)),None)
    def rename(self,name):self.set(self.root,'m_Name',name);self.refresh()
    def children(self,t):
        return [m[1] for m in re.finditer(r'^  - \{fileID: (-?\d+)\}',self.body(t).split('  m_Children:',1)[1].split('  m_Father:',1)[0],re.M)]
    def attach(self,g,parent):
        t=self.gotrans[g];p=self.gotrans[parent]
        self.set(t,'m_Father','{fileID: '+p+'}')
        b=self.body(p);children=self.children(p)
        if t not in children:children.append(t)
        b=re.sub(r'  m_Children:.*?(?=  m_Father:)',lambda _: '  m_Children:\n'+''.join('  - {fileID: '+x+'}\n' for x in children),b,flags=re.S)
        self.docs[p]=(self.docs[p][0],b);self.refresh()
    def clone(self,src,path,parent,name,deep=True):
        root=src.go(path);gs={root}
        if deep:
            prefix=src.rootname+('/'+path if path else '')+'/'
            gs.update(g for p,g in src.paths.items() if p.startswith(prefix))
        ids=[]
        for g in sorted(gs,key=int):ids.append(g);ids.extend(src.components[g])
        mapping={i:self.alloc() for i in ids}
        for old in ids:
            k,b=src.docs[old]
            def subst(m):
                if m[2]:return m[0]
                return '{fileID: '+mapping.get(m[1],'0')+'}'
            b=re.sub(r'\{fileID: (-?\d+)(,\s*guid:[^}]*)?\}',subst,b)
            if k in ['4','224'] and not deep:b=re.sub(r'  m_Children:.*?(?=  m_Father:)','  m_Children: []\n',b,flags=re.S)
            self.docs[mapping[old]]=(k,b)
        self.refresh();g=mapping[root];self.set(g,'m_Name',name);self.refresh();self.attach(g,parent);return g
    def add_component(self,g,src,source_component):
        new=self.alloc();k,b=src.docs[source_component]
        def subst(m):
            if m[2]:return m[0]
            return '{fileID: '+(g if m[1]==fid(b,'m_GameObject') else '0')+'}'
        b=re.sub(r'\{fileID: (-?\d+)(,\s*guid:[^}]*)?\}',subst,b)
        self.docs[new]=(k,b)
        body=self.body(g);body=body.replace('  m_Layer:', '  m_Layer:',1)
        end=body.index('  m_Layer:');body=body[:end]+'  - component: {fileID: '+new+'}\n'+body[end:]
        self.docs[g]=('1',body);self.refresh();return new
    def rect(self,g,props,new=False):
        t=self.gotrans[g]
        if 'pos' in props:self.set(t,'m_AnchoredPosition',vec(props['pos']))
        if 'size' in props:self.set(t,'m_SizeDelta',vec(props['size']))
        if new or 'anchor' in props:
            a=props.get('anchor',[.5,.5]);self.set(t,'m_AnchorMin',vec(a));self.set(t,'m_AnchorMax',vec(a))
        if new or 'pivot' in props:self.set(t,'m_Pivot',vec(props.get('pivot',[.5,.5])))
        if new:self.set(t,'m_LocalScale',vec([1,1,1]));self.set(t,'m_LocalPosition',vec([0,0,0]))
        if 'active' in props:self.set(g,'m_IsActive',int(props['active']))
    def image(self,g,props):
        i=self.component(g,'m_Sprite:')
        if i is None:return
        if 'color' in props:self.set(i,'m_Color',rgba(props['color']))
        if 'sprite' in props:
            guid=props['sprite'];self.set(i,'m_Sprite','{fileID: 21300000, guid: '+guid+', type: 3}' if guid else '{fileID: 0}')
            self.set(i,'m_Type',1 if guid else 0)
        if 'raycast' in props:self.set(i,'m_RaycastTarget',int(props['raycast']))
        if props.get('fill'):
            self.set(i,'m_Type',3);self.set(i,'m_FillMethod',0);self.set(i,'m_FillOrigin',0);self.set(i,'m_FillAmount',0)
    def text(self,g,props):
        i=self.component(g,'m_FontData:')
        if i is None:return
        if 'font' in props:
            self.set(i,'m_FontSize',props['font']);self.set(i,'m_BestFit',1);self.set(i,'m_MinSize',20);self.set(i,'m_MaxSize',props['font'])
        self.set(i,'m_VerticalOverflow',1);self.set(i,'m_RaycastTarget',0)
        if 'text' in props:
            self.set(i,'languageKey',scalar(props['text'] if props.get('key') else ''));self.set(i,'m_Text',scalar('' if props.get('key') else props['text']))
        if 'color' in props:self.set(i,'m_Color',rgba(props['color']))
    def grid(self,g,props):
        i=self.component(g,'m_ConstraintCount:');f=self.component(g,'m_VerticalFit:')
        if i is not None:
            if 'cell' in props:self.set(i,'m_CellSize',vec(props['cell']))
            if 'spacing' in props:self.set(i,'m_Spacing',vec(props['spacing']))
            if 'constraint' in props:self.set(i,'m_Constraint',props['constraint'])
            if 'count' in props:self.set(i,'m_ConstraintCount',props['count'])
        if f is not None:
            if 'fitX' in props:self.set(f,'m_HorizontalFit',props['fitX'])
            if 'fitY' in props:self.set(f,'m_VerticalFit',props['fitY'])
    def save(self,path):
        text='%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n'+''.join('--- !u!'+k+' &'+i+(' stripped' if i in self.stripped else '')+'\n'+b.rstrip()+'\n' for i,(k,b) in self.docs.items())
        path.write_text(text,encoding='utf-8',newline='\n')

old={name:Prefab(head('client/Assets/Res/UI/Prefab/SlotMachine/'+name+'.prefab')) for name in ['UISlotMachine','UISlotMachineDaily','UISlotMachineRules','UISlotMachineStages']}
main=old['UISlotMachine'];rules=old['UISlotMachineRules']
wine=Prefab((BASE/'ActvWineCup/UIWineCup.prefab').read_text(encoding='utf-8'))
exchange=Prefab((BASE/'Activity/UIActvExchange.prefab').read_text(encoding='utf-8'))
hero=Prefab((BASE/'Role/UIHeroSkinPreview.prefab').read_text(encoding='utf-8'))
video=Prefab(head('client/Assets/Res/Video/Prefab/VideoRoot.prefab'))
SOURCE={'container':(main,'Root/SlotPanel/Cost',False),'text':(main,'Root/SlotPanel/Cost/Count',False),'image':(main,'Root/SlotPanel/Cost/Icon',False),'button':(main,'Root/SlotPanel/Spin',True),'grid':(main,'Root/SlotPanel/Preview/Content',False),'scroll':(rules,'Root/RulePanel/Rules',False),'hero':(hero,'Root/Hero/HeroSpine',True)}
image_go=main.go('Root/SlotPanel/Cost/Icon');image_component=main.component(image_go,'m_Sprite:');renderer=next(i for i in main.components[image_go] if main.docs[i][0]=='222')
mask_component=main.component(main.go('Root/SlotPanel/Reel0'),'m_Softness:')
def ensure_image(p,g):
    if p.component(g,'m_Sprite:') is None:
        if not any(p.docs[i][0]=='222' for i in p.components[g]):p.add_component(g,main,renderer)
        p.add_component(g,main,image_component)
    p.image(g,dict(color=[0,0,0,0],raycast=True,sprite=''))

manifest=[]
for view in SPEC['views']:
    name=view['name']
    if view['base']=='existing':p=Prefab(head('client/Assets/Res/UI/Prefab/SlotMachine/'+name+'.prefab'))
    else:
        src=exchange if view['base']=='exchange' else wine
        p=Prefab('%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n'+''.join('--- !u!'+k+' &'+i+'\n'+b for i,(k,b) in src.docs.items()))
        p.rename(name)
        if view['base']=='wine':
            rt=p.gotrans[p.go('Root')]
            for t in p.children(rt):
                if t in p.transgo:p.set(p.transgo[t],'m_IsActive',0)
    for props in view['nodes']:
        parent,path=props['path'].rsplit('/',1);src,source_path,deep=SOURCE[props['kind']]
        g=p.clone(src,source_path,p.go(parent),path,deep);p.rect(g,props,True)
        if props['kind']=='button':
            p.image(g,dict(sprite=SPEC['styles']['button'],color=[1,1,1,1],raycast=True))
            p.text(p.go(props['path']+'/Text'),dict(text=props.get('text',''),key=props.get('key',False),font=props.get('font',32)))
            p.rect(p.go(props['path']+'/Text'),dict(pos=[0,0],size=[props['size'][0]-20,props['size'][1]-12]),True)
        elif props['kind']=='text':p.text(g,props)
        elif props['kind']=='image':
            p.image(g,dict(sprite='',color=[1,1,1,1],raycast=False));p.image(g,props)
        elif props['kind']=='grid':p.grid(g,{'fitX':0,'fitY':0,**props})
        elif props['kind']=='scroll':ensure_image(p,g)
        elif props['kind']=='hero':
            component=next(i for i in p.components[g] if p.docs[i][0]=='114')
            if 'customVideoRootRect:' in p.body(component):p.set(component,'customVideoRootRect',1)
            else:p.docs[component]=(p.docs[component][0],p.body(component).rstrip()+'\n  customVideoRootRect: 1\n')
            vg=p.clone(video,'',g,'VideoRoot',True);p.rect(vg,dict(pos=[0,0],size=props['size']),True)
            prefix=p.rootname+'/'+props['path']+'/VideoRoot'
            for full_path,video_go in list(p.paths.items()):
                if full_path!=prefix and not full_path.startswith(prefix+'/'):continue
                t=p.gotrans[video_go]
                p.set(t,'m_AnchorMin',vec([0,0]));p.set(t,'m_AnchorMax',vec([1,1]));p.set(t,'m_Pivot',vec([.5,.5]));p.set(t,'m_AnchoredPosition',vec([0,0]));p.set(t,'m_SizeDelta',vec([0,0]));p.set(t,'m_LocalScale',vec([1,1,1]));p.set(t,'m_LocalRotation',vec([0,0,0,1]))
                for component in p.components[video_go]:
                    if 'm_RaycastTarget:' in p.body(component):p.set(component,'m_RaycastTarget',0)
        if props.get('clip'):p.add_component(g,main,mask_component)
    for props in view['edits']:
        g=p.go(props['path']);p.rect(g,props);p.image(g,props);p.text(g,props);p.grid(g,props)
    for path,g in list(p.paths.items()):
        if p.component(g,'m_ScrollSensitivity:') is not None:
            ensure_image(p,g)
        if re.search(r'/Row\d+/Bg$',path):p.image(g,dict(sprite=SPEC['styles']['board'],color=[1,1,1,1]))
        if p.component(g,'m_TargetGraphic:') is not None or p.component(g,'targetGraphic:') is not None:
            # Only untextured prototype controls are restyled; explicit result mask stays transparent.
            if '/SlotPanel/' in path or '/DailyPanel/' in path or '/RulePanel/' in path:
                p.image(g,dict(sprite=SPEC['styles']['button'],color=[1,1,1,1]))
    for props in view['nodes']:
        if props['kind']=='scroll':
            g=p.go(props['path']);component=p.component(g,'m_ScrollSensitivity:')
            p.set(component,'m_Content','{fileID: '+p.gotrans[p.go(props['content'])]+'}');p.set(component,'m_Viewport','{fileID: '+p.gotrans[g]+'}');p.set(component,'m_Horizontal',0);p.set(component,'m_Vertical',1)
    target=BASE/'SlotMachine'/(name+'.prefab');p.save(target)
    meta=target.with_suffix('.prefab.meta')
    if not meta.exists():
        guid={'UISlotMachineShop':'0586daf9b05b43529fd0529b40cc6b49','UISlotMachineResult':'b0a11cd9e89e4bb094c8dd90e8656e01'}[name]
        meta.write_text('fileFormatVersion: 2\nguid: '+guid+'\nPrefabImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n',encoding='utf-8')
    manifest.append(dict(path=str(target),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),nodes=len(p.paths),documents=len(p.docs)))
(OUT/'offline_prefab_assembly.json').write_text(json.dumps(dict(layout_source='SlotMachineGuiLayout.json',layout_sha256=hashlib.sha256((WT/'client/Assets/GameMainLogicEditor/SlotMachine/SlotMachineGuiLayout.json').read_bytes()).hexdigest(),generated=manifest,unity_used=False,runtime_passed=False),ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(manifest,ensure_ascii=False,indent=2))
