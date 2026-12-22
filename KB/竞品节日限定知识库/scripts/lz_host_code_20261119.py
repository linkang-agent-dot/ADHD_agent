"""Locate original runtime trajectory and acquisition code in the existing APK."""
import argparse,json,zipfile
from pathlib import Path
from lz_march_native_20261119 import APK,CACHE,load,write
def main():
 with zipfile.ZipFile(APK) as z:
  members=[n for n in z.namelist() if 'luatxt' in n]
  print('LUA_MEMBERS',json.dumps([{'name':Path(n).name,'bytes':z.getinfo(n).file_size} for n in members],ensure_ascii=False))
  selected=[n for n in members if any(k in n for k in ['_world_','_scene_','_manager_','_decoration_','_vehicle_','_season4_'])]
  out=[]
  for n in selected:
   raw=z.read(n);env=load(raw);names=[]
   for o in env.objects:
    if o.type.name!='TextAsset':continue
    t=o.read_typetree();name=t.get('m_Name','');names.append(name)
    if any(k in name.lower() for k in ['troop','march','vehicle','decoration','dinosaur','season4']):
     script=t['m_Script'];b=script.encode('utf-8',errors='surrogateescape') if isinstance(script,str) else bytes(script);p=CACHE/'host_code'/Path(name).name
     p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);out.append({'name':name,'path':str(p),'bytes':len(b),'prefix':repr(b[:25]),'source_member':n,'source_id':str(o.path_id)})
   print('BUNDLE',Path(n).name,'TEXT_COUNT',len(names),'SAMPLE_NAMES',names[:12],flush=True)
  write(CACHE/'host_code/index.json',out);print('CANDIDATES',json.dumps(out,ensure_ascii=False)[:10000])
if __name__=='__main__':main()
