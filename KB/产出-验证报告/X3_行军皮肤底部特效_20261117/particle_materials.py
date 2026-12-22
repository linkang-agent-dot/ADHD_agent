from pathlib import Path
import json,re,sys
sys.stdout.reconfigure(encoding='utf-8');r=Path(__file__).parent;root=Path('C:/x3-project/client/Assets/Res');out=[]
for p in [root/'Unit/WorldMap/Ship/JuneSuit2025/Prefab/JuneSuit2025All.prefab',root/'Effect/JuneSkin2025/Common/Fx_zhucheng_haitun_waigua.prefab']:
 s=p.read_text(encoding='utf-8');docs={m[2]:(int(m[1]),m[3])for m in re.finditer(r'^--- !u!(\d+) &(-?\d+)[^\n]*\n(.*?)(?=^---|\Z)',s,re.M|re.S)};names={}
 for k,(t,b)in docs.items():
  if t==1:
   m=re.search(r'^  m_Name: (.+)$',b,re.M)
   if m:names[k]=m[1]
 render=[]
 for k,(t,b)in docs.items():
  if t!=199:continue
  gid=re.search(r'm_GameObject: \{fileID: (-?\d+)\}',b)[1];match=re.search(r'  m_Materials:\n((?:  -[^\n]*\n)+)',b);guids=re.findall(r'guid: ([a-f0-9]+)',match[1])if match else[]
  if p.name.startswith('Fx_')and gid not in ['1664920181237732525','2869808208404251385','5844492784595895039']:continue
  render.append({'go_id':gid,'name':names.get(gid,'stripped'),'materials':guids})
 out.append({'prefab':str(p),'renderers':render})
matdir=root/'Effect/JuneSkin2025/Common/Material';mats={}
for meta in matdir.glob('*.mat.meta'):
 m=re.search(r'^guid: ([a-f0-9]+)$',meta.read_text(encoding='utf-8'),re.M)
 if m:mats[m[1]]=meta.stem
for item in out:
 print(Path(item['prefab']).name)
 for row in item['renderers']:
  row['material_names']=[mats.get(x,x)for x in row['materials']];print(row['name'],row['material_names'])
(r/'particle-materials.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
