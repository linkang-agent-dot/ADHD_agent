from pathlib import Path
import json,re,sys
sys.stdout.reconfigure(encoding='utf-8');r=Path(__file__).parent;base=Path('C:/x3-project/client/Assets/Res/UI/Prefab')
out=[]
for rel,names in [('Player/UISkinPreview.prefab',{'ShipModel','Content','Root','Tips','Sp_Effect'}),('Public/UIModelDisplayCamera.prefab',{'Camera','Water','Model','ModelRoot','Root'})]:
 p=base/rel;s=p.read_text(encoding='utf-8');docs={m[2]:(m[1],m[3])for m in re.finditer(r'^--- !u!(\d+) &(-?\d+)[^\n]*\n(.*?)(?=^---|\Z)',s,re.M|re.S)}
 for gid,(typ,b)in docs.items():
  if typ!='1':continue
  m=re.search(r'^  m_Name: (.+)$',b,re.M)
  if not m or m[1]not in names:continue
  fields=[]
  for cid in re.findall(r'component: \{fileID: (-?\d+)\}',b):
   if cid not in docs:continue
   ctyp,cb=docs[cid]
   fields.append({'type':ctyp,'body':cb if ctyp in ['4','224','20','114']else cb[:1000]})
  out.append({'prefab':rel,'name':m[1],'go_id':gid,'components':fields})
(r/'preview-layout.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
for x in out:
 print(x['prefab'],x['name'])
 for c in x['components']:
  print('\n'.join(z for z in c['body'].splitlines()if any(k in z for k in ['m_LocalPosition','m_LocalScale','m_SizeDelta','m_AnchoredPosition','m_Shader','m_IsActive','needWater','look','modelScale','modelPosition','scaleFactor','rawImage','m_CullingMask','m_Bits','near clip','far clip','field of view','orthographic','m_Script','m_Enabled'])))
