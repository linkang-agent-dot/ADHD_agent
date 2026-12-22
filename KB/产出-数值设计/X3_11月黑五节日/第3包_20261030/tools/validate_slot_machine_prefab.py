from pathlib import Path
import re,json,hashlib,argparse
parser=argparse.ArgumentParser()
parser.add_argument('--repo',type=Path,default=Path(r'C:\x3p-wt-bf-week3-mech-20261030'))
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
root=args.repo
output=args.output
output.parent.mkdir(parents=True,exist_ok=True)
def parse(path):
 text=path.read_text(encoding='utf-8');parts=re.split(r'^--- !u!(\d+) &(-?\d+)(?: stripped)?\s*$',text,flags=re.M)
 names={};transforms={};parents={};components={};classes={}
 for i in range(1,len(parts),3):
  kind,fid,body=parts[i:i+3];classes[fid]=(kind,body)
  if kind=='1':
   m=re.search(r'm_Name: (.*)',body);names[fid]=m.group(1).strip() if m else '?'
  owner=re.search(r'm_GameObject: \{fileID: (-?\d+)\}',body)
  if owner:components.setdefault(owner.group(1),[]).append((kind,body))
  if kind in ['4','224'] and owner:
   transforms[fid]=owner.group(1);m=re.search(r'm_Father: \{fileID: (-?\d+)\}',body);parents[fid]=m.group(1) if m else '0'
 paths={}
 def path_of(fid):
  parent=parents.get(fid,'0');name=names.get(transforms[fid],'?')
  return path_of(parent)+'/'+name if parent in transforms else name
 for tid,gid in transforms.items():paths[path_of(tid)]=gid
 return paths,components,hashlib.sha256(path.read_bytes()).hexdigest()
main=root/'client/Assets/Res/UI/Prefab/SlotMachine/UISlotMachine.prefab';stage=root/'client/Assets/Res/UI/Prefab/SlotMachine/UISlotMachineStages.prefab'
paths,comps,sha=parse(main);sp,sc,ssha=parse(stage)
auto=(root/'client/Assets/Scripts/UI/Gen/Auto_UISlotMachine.cs').read_text(encoding='utf-8')
required=set(re.findall(r'"(Root/[^"]+)"',auto))
required={p for p in required if '{' not in p}
required.update('Root/SlotPanel/Reel%d/Strip'%i for i in range(3))
full={'UISlotMachine/'+p for p in required};missing=sorted(full-set(paths))
checks={'all_auto_paths_resolve':not missing,'main_root_canvas':any(x[0]=='223' for x in comps.get(paths.get('UISlotMachine',''),[])),'stage_root_canvas':any(x[0]=='223' for x in sc.get(sp.get('UISlotMachineStages',''),[])),'stage_back_button':'UISlotMachineStages/Root/SlotClose' in sp}
for reel in range(3):
 row='UISlotMachine/Root/SlotPanel/Reel%d/Strip'%reel
 checks['reel_%d_has_seven_symbols'%reel]=all(row+'/Symbol%d'%i in paths for i in range(7))
 for symbol in range(7):
  for child in ['Icon','Number']:
   p=row+'/Symbol%d/'%symbol+child
   for kind,body in comps.get(paths.get(p,''),[]):
    if kind=='224':
     m=re.search(r'm_AnchoredPosition: \{x: ([^,]+), y: ([^}]+)\}',body)
     checks['reel_children_centered']=checks.get('reel_children_centered',True) and m is not None and float(m.group(2))==0
daily=root/'client/Assets/Res/UI/Prefab/SlotMachine/UISlotMachineDaily.prefab'
rules=root/'client/Assets/Res/UI/Prefab/SlotMachine/UISlotMachineRules.prefab'
extra={};details={}
for file,panel,prefix in [(daily,'DailyPanel','UISlotMachineDaily'),(rules,'RulePanel','UISlotMachineRules')]:
 if not file.exists():
  checks[prefix+'_exists']=False
  continue
 pp,cc,h=parse(file);extra[prefix]=h
 checks[prefix+'_root_canvas']=any(k=='223' for k,b in cc.get(pp.get(prefix,''),[]))
 required_extra={prefix+'/Root/'+panel+'/Close'}
 if prefix=='UISlotMachineDaily':
  for index in range(6):
   required_extra.update(prefix+'/Root/DailyPanel/Row%d/'%index+child for child in ['Symbol','Progress','Rewards','Claim','Claim/Text'])
 else:
  for index in range(6):
   required_extra.update(prefix+'/Root/RulePanel/Axis/Row%d/'%index+child for child in ['Icon','Rate0','Rate1','Rate2'])
  for index in range(13):
   required_extra.update(prefix+'/Root/RulePanel/Rules/Content/Row%d/'%index+child for child in ['Pattern','Reward','Rate','Icon0','Icon1','Icon2','Any0','Any1','Any2'])
  for index in range(13):
   row=prefix+'/Root/RulePanel/Rules/Content/Row%d/'%index
   rect={}
   for child in ['Pattern','Reward','Rate','Icon0','Any0']:
    for kind,body in cc.get(pp.get(row+child,''),[]):
     if kind=='224':
      at=re.search(r'm_AnchoredPosition: \{x: ([^,]+), y: ([^}]+)\}',body)
      size=re.search(r'm_SizeDelta: \{x: ([^,]+), y: ([^}]+)\}',body)
      if at and size:rect[child]=tuple(map(float,at.groups()+size.groups()))
   if len(rect)==5:
    pattern,rew,rate=rect['Pattern'],rect['Reward'],rect['Rate']
    checks['rule_text_columns_do_not_overlap']=checks.get('rule_text_columns_do_not_overlap',True) and pattern[0]+pattern[2]/2 <= rew[0]-rew[2]/2 and rew[0]+rew[2]/2 <= rate[0]-rate[2]/2
   else:checks['rule_text_columns_do_not_overlap']=False
 extra_missing=sorted(required_extra-set(pp));details[prefix]={'required_paths':len(required_extra),'missing':extra_missing}
 checks[prefix+'_all_paths_resolve']=not extra_missing
summary={'status':'PASS' if all(checks.values()) else 'FAIL','checks':checks,'missing_paths':missing,'main_sha256':sha,'stage_sha256':ssha,'extra_sha256':extra,'detail':details,'binding_count':len(required),'note':'Static binding/Canvas/own-layout geometry only, not runtime/visual acceptance'}
output.write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(summary,ensure_ascii=True,indent=2))
raise SystemExit(0 if summary['status']=='PASS' else 1)
