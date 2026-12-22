"""Read-only Unity UI snapshots: exact serialized rects, components and sprite references."""
from pathlib import Path
import re,yaml,json,subprocess,io
SHA='f6c7136e730eebc837eb6152f41d4e798a064cd2'
def parse(text):
 matches=list(re.finditer(r'^--- !u!(\d+) &(-?\d+)(?: stripped)?\s*$',text,re.M));objects={}
 for i,m in enumerate(matches):
  data=yaml.load(text[m.end():matches[i+1].start() if i+1<len(matches) else len(text)],Loader=getattr(yaml,'CSafeLoader',yaml.SafeLoader))
  if data:objects[m[2]]={'class':int(m[1]),'line':text.count('\n',0,m.end())+1,'data':next(iter(data.values()))}
 gos={k:v for k,v in objects.items()if v['class']==1};trs={k:v for k,v in objects.items()if v['class']in[4,224] and 'm_GameObject'in v['data']};nodes={}
 def path(t):
  r=trs[t]['data'];p=str(r.get('m_Father',{}).get('fileID',0));name=str(gos[str(r['m_GameObject']['fileID'])]['data']['m_Name']);return(path(p)+'/' if p in trs else '')+name
 for t,v in trs.items():
  r=v['data'];go=gos[str(r['m_GameObject']['fileID'])];components=[]
  for c in go['data']['m_Component']:
   item=objects.get(str(c['component']['fileID']))
   if item and item['class']not in [4,224,222]:components.append({'line':item['line'],**item['data']})
  nodes[t]={'id':t,'path':path(t),'line':go['line'],'active':go['data']['m_IsActive'],'parent':str(r.get('m_Father',{}).get('fileID',0)),'rect':r,'components':components}
 return {'nodes':nodes,'instances':[v for v in objects.values()if v['class']==1001],'objects':objects}
def geometry(snapshot,size=(1080,1920)):
 nodes=snapshot['nodes'];done={}
 def resolve(t):
  if t in done:return done[t]
  n=nodes[t];r=n['rect']
  if n['parent']=='0':
   # UIBase's root Canvas is sized by the screen, not its zero-size prefab rect.
   done[t]={'x':0,'y':0,'w':size[0],'h':size[1],'sx':1,'sy':1,'active':bool(n['active'])};return done[t]
  parent=resolve(n['parent'])if n['parent']in nodes else {'x':0,'y':0,'w':size[0],'h':size[1],'sx':1,'sy':1,'active':True};amin=r.get('m_AnchorMin',{'x':.5,'y':.5});amax=r.get('m_AnchorMax',amin);delta=r.get('m_SizeDelta',{'x':0,'y':0});pivot=r.get('m_Pivot',{'x':.5,'y':.5});pos=r.get('m_AnchoredPosition',r.get('m_LocalPosition',{'x':0,'y':0}));scale=r.get('m_LocalScale',{'x':1,'y':1});sx=scale['x'] or 1;sy=scale['y'] or 1
  # Geometry uses Unity bottom-left, normalized to pixels, with cumulative scale.
  w=(parent['w']/parent['sx']*(amax['x']-amin['x'])+delta['x'])*parent['sx'];h=(parent['h']/parent['sy']*(amax['y']-amin['y'])+delta['y'])*parent['sy'];cx=parent['x']+parent['w']*(amin['x']+(amax['x']-amin['x'])*pivot['x'])+pos['x']*parent['sx'];cy=parent['y']+parent['h']*(amin['y']+(amax['y']-amin['y'])*pivot['y'])+pos['y']*parent['sy'];out={'x':cx-w*pivot['x']*sx,'y':cy-h*pivot['y']*sy,'w':w*sx,'h':h*sy,'sx':parent['sx']*sx,'sy':parent['sy']*sy,'active':bool(n['active']and parent['active'])};done[t]=out;return out
 for t in nodes:resolve(t)
 return done
def scan_meta_guids(wanted,root,cache=None):
 mapping=dict(cache or {});need=set(wanted)-set(mapping)
 if not need:return mapping
 repo=Path('C:/x3-project');scope=root.relative_to(repo).as_posix();query=subprocess.run(['git','-C',str(repo),'grep','-l','-F','-f','-',SHA,'--',':(glob)'+scope+'/**/*.meta'],input=('\n'.join(sorted(need))+'\n').encode(),capture_output=True);assert query.returncode in [0,1],query.stderr;files=[s.split(':',1)[1]for s in query.stdout.decode('utf-8').splitlines()];print('Resolving',len(need),'GUIDs via',len(files),'matched frozen metadata objects',flush=True)
 batch=subprocess.check_output(['git','-C',str(repo),'cat-file','--batch'],input=('\n'.join(SHA+':'+p for p in files)+'\n').encode());stream=io.BytesIO(batch)
 for rel in files:
  header=stream.readline().split();assert len(header)==3 and header[1]==b'blob',header;body=stream.read(int(header[2]));assert stream.read(1)==b'\n';filename=str(repo/rel);head=body[:400]
  m=re.search(rb'\bguid: ([a-f0-9]{32})',head)
  if m and m[1].decode()in need:
   g=m[1].decode();mapping[g]=filename[:-5];need.remove(g)
   if not need:break
 return mapping
