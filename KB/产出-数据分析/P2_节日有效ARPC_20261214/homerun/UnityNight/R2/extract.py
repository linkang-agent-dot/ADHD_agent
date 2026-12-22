import re,json,subprocess as sp,yaml
from pathlib import Path
p=Path(__file__).resolve().parent
repo=Path('C:/x3-project')
base='client/Assets/'
nodes=[];refs=[];sources={}
for name,rev,src in [
 ('Activity/UIActvMainPanel','','Actv/UIActvMainPanel'),
 ('Activity/UIActvPreorderPack','','Activity/UIActvPreorderPack'),
 ('Button/UIBtnPurchase','','Gift/UIBtnPurchase'),
 ('Activity/UIActvSchedulePack','','Actv/UIActvSchedulePack'),
 ('Activity/UIActvWinRecord','','Actv/UIActvWinRecord'),
 ('Public/UIItemTemplate','','Warehouse/UIItemTemplate'),
 ('Public/UIItemReceive','','Public/UIItemReceive'),
 ('FishingGame/UIActivityFishGame','5f2a122','Actv/FishingGame/UIActivityFishGame.ActivityLayout'),
 ('FishingGame/UiFishGet','5f2a122','Actv/FishingGame/UiFishGet'),
 ('Activity/UIActvSmallRandomPack','325d8d52676','Actv/UIActvSmallRandomPack'),
 ('Activity/UIActvSmallRandomPack','228c5e87bb3','Actv/UIActvSmallRandomPack')]:
 file='Res/UI/Prefab/'+name+'.prefab'
 def read(path):
  if rev:return sp.check_output(['git','-C',str(repo),'show',rev+':'+base+path]).decode('utf-8-sig')
  refs.append(str(repo/base/path))
  return (repo/base/path).read_text(encoding='utf-8-sig')
 raw=read(file)
 codepath='Scripts/UI/'+src+'.cs'
 code=read(codepath)
 auto='Scripts/UI/Gen/Auto_'+name.split('/')[-1]+'.cs'
 if not rev and (repo/base/auto).exists():code+='\n'+read(auto)
 key=(rev or 'workspace')+':'+file
 lines=[x.strip() for x in code.splitlines() if re.search(r'Find\(|FindByFullPath|SetParent|SetActive|SetAmount|SetItemBasic|ShowSub|mParent =|\.sprite|\.font|Fx_bao|OnShown|OnClick|RefreshIcon|SetSizeWith',x)]
 sources[key]={'source':codepath,'binding':lines}
 obj={}
 for h,b in re.findall(r'^--- !u!\d+ &(-?\d+).*?\n(.*?)(?=^--- !u!|\Z)',raw,re.S|re.M):
  obj[int(h)]=next(iter(yaml.load(b,Loader=yaml.CSafeLoader).items()))
 sources[key]['nested']=[d.get('m_SourcePrefab') for typ,d in obj.values() if typ=='PrefabInstance']
 if 'SmallRandomPack' in name:
  sources[key]['purchase']=[x.strip() for x in code.splitlines() if 'Purchase/UIBtnPurchase' in x or 'mBuy.Show(' in x or 'mBuy.OnBuySuccessEvent' in x]
 def ref(x):return x.get('fileID',0)
 def go(t):return obj[ref(t['m_GameObject'])][1]
 def chain(t):
  a=[]
  while ref(t.get('m_GameObject',{})):
   a.insert(0,str(go(t)['m_Name']))
   t=obj.get(ref(t.get('m_Father',{})),('',{}))[1]
  return a
 for tid,(kind,t) in obj.items():
  if kind not in ['RectTransform','Transform'] or not ref(t.get('m_GameObject',{})):continue
  path=chain(t);g=go(t);comps=[]
  for c in g['m_Component']:
   typ,d=obj.get(ref(c['component']),('unknown',{}))
   if typ in ['Transform','RectTransform']:continue
   comps.append(dict(type=typ,**{k:v for k,v in d.items() if re.search('Script|Sprite|Font|Text$|Spacing|Constraint|Child|Padding|Mask|Enabled|Layout|Alignment|RaycastTarget|Material|CellSize|Interactable|Resource|IconPath',k)}))
  hit=[x for x in lines if '"'+path[-1]+'"' in x or '/'+path[-1]+'"' in x]
  nodes.append(dict(path='/'.join(path),parent_chain=path[:-1] or [key],layout_owner=kind+' @ '+key,layout=dict(active=g['m_IsActive'],id=tid,components=comps,**{k:v for k,v in t.items() if k.startswith(('m_Anchor','m_Pivot','m_Size','m_Local','m_Father'))}),binding_review=hit or 'No direct literal match in '+codepath+'; dynamic bindings not verified'))
 print(key,len(obj),len(nodes))
def save(name,data):(p/name).write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
save('inspection.json',dict(references=refs+[str(p/'review.jpg')],targets=[str(p/n) for n in ['probe.inc','flow.inc','gameLogic.inc']],nodes=nodes,sources=sources))
m=json.loads((p/'gui.json').read_text(encoding='utf-8-sig'));m.update(inspection=str(p/'inspection.json'),recording_required=True);save('gui.json',m)
