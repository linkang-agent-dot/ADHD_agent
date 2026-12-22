import json,zipfile,subprocess
from pathlib import Path
D=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\half_01a1f316');D.mkdir(exist_ok=True)
row=json.loads((D/'16146_components.json').read_text(encoding='utf-8'))
print('ROOT_SCRIPT_BINDINGS',json.dumps([{'class':r['class'],'assembly':r['assembly'],'fields':r['fields']} for r in row['scripts']],ensure_ascii=False))
apk=Path(r'D:\gamelab_cache\_awm\20261117\last_war_smoke\input_live\install_time_pack.apk')
with zipfile.ZipFile(apk) as z:
 members=[m for m in z.namelist() if m.startswith('assets/Assemblies/') and any(k in m.lower() for k in ['timeline','render','baseutil','perf'])]
 print('ORIGINAL_ASSEMBLIES',json.dumps(members))
 for member in members:
  if 'timeline' not in member.lower():continue
  raw=z.read(member);key=raw[0]^0x4D;assert key<=64;data=bytes(b^key for b in raw[:key])+raw[key:];assert data[:2]==b'MZ'
  p=D/Path(member).with_suffix('.dll').name;p.write_bytes(data);print('EXTRACTED',p,len(data))
tool=Path(r'D:\tools\ilspycmd\ilspycmd.exe');src=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\night\original_managed')
for assembly in ['Assembly-CSharp.dll','FibMatrix.Rendering.dll']:
 run=subprocess.run([str(tool),'--disable-updatecheck','--list','c',str(src/assembly)],capture_output=True,encoding='utf-8',errors='replace',check=True)
 classes=[line.removeprefix('Class ').strip() for line in run.stdout.splitlines() if any(k in line for k in ['ParticleRenderAdjuster','TrailRenderAdjuster','NovaDistortionCounter','ObjectScalePasser','TrailRendererRestrict','ShadowLODComponent'])]
 print('CLASSES',assembly,classes)
 for cls in classes:
  target=D/'decompiled';target.mkdir(exist_ok=True)
  run=subprocess.run([str(tool),'--disable-updatecheck','--type',cls,'--referencepath',str(src),str(src/assembly)],capture_output=True,encoding='utf-8',errors='replace',check=True)
  (target/(cls.replace('.','_')+'.cs')).write_text(run.stdout,encoding='utf-8');print('DECOMPILED',cls,len(run.stdout))
