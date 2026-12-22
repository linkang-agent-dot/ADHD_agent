"""Static bindings, local-reference integrity, new geometry and JSON/YAML parity.
Does not load an Editor or prove visual/runtime acceptance.
"""
from pathlib import Path
import re,json,sys,hashlib
KB=Path(__file__).resolve().parent.parent;OUT=KB/'GUI补齐_20261103'
WT=Path(r'C:\x3p-wt-bf-week3-mech-20261030');BASE=WT/'client/Assets/Res/UI/Prefab/SlotMachine'
s=(KB/'tools/validate_slot_machine_prefab.py').read_text(encoding='utf-8');s=s[:s.index('main=root/')]
sys.argv=['static','--output',str(OUT/'unused.json')];ns={};exec(compile(s,'parser','exec'),ns)
spec=json.loads((WT/'client/Assets/GameMainLogicEditor/SlotMachine/SlotMachineGuiLayout.json').read_text(encoding='utf-8'))
checks={};errors=[];warnings=[];views={}
def check(name,passed,detail=''):
 checks[name]=bool(passed)
 if not passed:errors.append(dict(check=name,detail=detail))
def number(body,name):
 m=re.search(r'^\s*'+re.escape(name)+r': ([\d.-]+)\s*$',body,re.M);return float(m[1]) if m else None
def xy(body,name):
 m=re.search(re.escape(name)+r': \{x: ([\d.eE+-]+), y: ([\d.eE+-]+)\}',body);return [float(m[1]),float(m[2])] if m else None
def same(a,b):return a is not None and len(a)==len(b) and all(abs(x-y)<.01 for x,y in zip(a,b))
for name in ['UISlotMachine','UISlotMachineDaily','UISlotMachineRules','UISlotMachineStages','UISlotMachineShop','UISlotMachineResult']:
 path=BASE/(name+'.prefab');paths,components,_=ns['parse'](path)
 parts=re.split(r'^--- !u!(\d+) &(-?\d+)(?: stripped)?\s*$',path.read_text(encoding='utf-8'),flags=re.M)
 classes={parts[i+1]:(parts[i],parts[i+2]) for i in range(1,len(parts),3)}
 views[name]=(paths,components,classes)
 def rect(p):return next(b for k,b in components[paths[p]] if k=='224')
 check(name+'_Canvas',any(k=='223' for k,b in components[paths[name]]))
 missing=set()
 for _,body in classes.values():
  for match in re.finditer(r'\{fileID: (-?\d+)(,\s*guid:[^}]*)?\}',body):
   if not match[2] and match[1]!='0' and match[1] not in classes:missing.add(match[1])
 check(name+'_local_references',not missing,str(sorted(missing)[:15]))
 for p,g in paths.items():
  for k,b in components[g]:
   if k=='224':
    t=next(fid for fid,(kind,body) in classes.items() if kind=='224' and body==b)
    par=re.search(r'm_Father: \{fileID: (-?\d+)\}',b)[1]
    if par!='0' and par in classes:check(name+'_parent_'+t,'{fileID: '+t+'}' in classes[par][1].split('m_Children:',1)[1].split('m_Father:',1)[0],p)
 spec_view=next((v for v in spec['views'] if v['name']==name),None)
 if spec_view:
  for entry in spec_view['nodes']+spec_view['edits']:
   p=name+'/'+entry['path'];check(name+'_path_'+entry['path'],p in paths,p)
   if p not in paths:continue
   body=rect(p)
   for key,field in [('pos','m_AnchoredPosition'),('size','m_SizeDelta'),('anchor','m_AnchorMin'),('pivot','m_Pivot')]:
    if key in entry:check(name+'_'+key+'_'+entry['path'],same(xy(body,field),entry[key]),p)
   if 'active' in entry:
    go=classes[paths[p]][1];check(name+'_active_'+entry['path'],number(go,'m_IsActive')==int(entry['active']))
   if entry.get('fill'):
    img=next(b for k,b in components[paths[p]] if 'm_Sprite:' in b)
    check(name+'_fill_'+entry['path'],number(img,'m_Type')==3 and number(img,'m_FillAmount')==0 and 'guid:' in re.search(r'm_Sprite: (.*)',img)[1])
 for p,g in paths.items():
  scroll=next((b for k,b in components[g] if 'm_ScrollSensitivity:' in b),None)
  if scroll is not None:
   vp=re.search(r'm_Viewport: \{fileID: (-?\d+)\}',scroll)[1]
   vg=re.search(r'm_GameObject: \{fileID: (-?\d+)\}',classes[vp][1])[1]
   has_graphic=any('m_Color:' in b and number(b,'m_RaycastTarget')==1 for k,b in components[vg])
   if name=='UISlotMachineStages' and not has_graphic:
    warnings.append(dict(path=p,reason='Unchanged native task-template reward LoopScroll viewport has no direct raycast Graphic; native item/ancestor hit behavior needs runtime review, not inferred from this field alone.'))
   else:check(name+'_scroll_hit_'+p,has_graphic)
main,mc,md=views['UISlotMachine']
auto=(WT/'client/Assets/Scripts/UI/Gen/Auto_UISlotMachine.cs').read_text(encoding='utf-8')
for path in set(re.findall(r'"(Root/[^"$]+)"',auto)):
 if '{' not in path:check('main_binding_'+path,'UISlotMachine/'+path in main)
for i in range(3):check('reel_7_'+str(i),sum(p.startswith(f'UISlotMachine/Root/SlotPanel/Reel{i}/Strip/Symbol') and p.count('/')==5 for p in main)==7)
gp='UISlotMachine/Root/SlotPanel/GrandPrize'
check('grand_video_full_tree',any('/GrandPrize/Display/VideoRoot/' in p for p in main))
check('grand_effect_custom_rect',any(number(b,'customVideoRootRect')==1 for k,b in mc[main[gp+'/Display']]))
def getrect(name,path):
 p,c,d=views[name];return next(b for k,b in c[p[name+'/'+path]] if k=='224')
gr=getrect('UISlotMachine','Root/SlotPanel/GrandPrize');dt=getrect('UISlotMachine','Root/SlotPanel/GrandPrize/Details')
check('grand_details_inside_clip',abs(xy(dt,'m_AnchoredPosition')[1])+xy(dt,'m_SizeDelta')[1]/2<=xy(gr,'m_SizeDelta')[1]/2)
for name in ['UISlotMachineDaily','UISlotMachineRules']:
 p,c,d=views[name];count=6 if name.endswith('Daily') else 13
 prefix='Root/DailyPanel' if name.endswith('Daily') else 'Root/RulePanel/Rules/Content'
 for i in range(count):
  root=f'{name}/{prefix}/Row{i}'
  for suffix in ['RewardItems/Template/Icon','RewardItems/Template/Count']:
   check(name+'_reward_'+str(i)+'_'+suffix,root+'/'+suffix in p)
  if name.endswith('Daily'):
   for state in ['Claim','Goto','Locked','Claimed','Track/Fill']:check('daily_'+str(i)+'_'+state,root+'/'+state in p)
  else:
   pattern=getrect(name,prefix+f'/Row{i}/Pattern');grid=getrect(name,prefix+f'/Row{i}/RewardItems');rate=getrect(name,prefix+f'/Row{i}/Rate')
   pr=xy(pattern,'m_AnchoredPosition')[0]+xy(pattern,'m_SizeDelta')[0]/2
   gl=xy(grid,'m_AnchoredPosition')[0]-xy(grid,'m_SizeDelta')[0]/2;rr=xy(grid,'m_AnchoredPosition')[0]+xy(grid,'m_SizeDelta')[0]/2
   rl=xy(rate,'m_AnchoredPosition')[0]-xy(rate,'m_SizeDelta')[0]/2
   check('rules_columns_'+str(i),gl-pr>=10 and rl-rr>=10)
   for j in range(3):
    body=next(b for k,b in c[p[root+'/Any'+str(j)]] if 'm_FontData:' in b)
    check('rules_no_question_'+str(i)+'_'+str(j),'m_Text: "*"' in body)
check('rules_three_groups',all('UISlotMachineRules/Root/RulePanel/Rules/Content/Group'+str(i) in views['UISlotMachineRules'][0] for i in [0,6,12]))
result=dict(status='PASS' if not errors else 'FAIL',checks_passed=sum(checks.values()),checks_total=len(checks),errors=errors,warnings=warnings,source_fingerprints={str(BASE/(n+'.prefab')):hashlib.sha256((BASE/(n+'.prefab')).read_bytes()).hexdigest() for n in views},runtime_passed=False,unity_used=False,checks=checks)
(OUT/'gui_static_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ['checks','source_fingerprints']},ensure_ascii=False,indent=2))
raise SystemExit(bool(errors))
