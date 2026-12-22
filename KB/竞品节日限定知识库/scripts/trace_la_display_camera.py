import json,sys,tarfile
from collect_eight_game_assets import CACHE
p=CACHE/'last_asylum/city_presentation';cs=json.loads((p/'original_index/containers.json').read_text(encoding='utf-8'));ms=[(k,v) for k,v in cs.items() if k.endswith('.prefab') and (('camera' in k and ('ui/' in k or 'cityscene/' in k)) or ('appearance' in k and ('common' in k or 'uicastleskinmainpanel.prefab' in k)))];print('camera/UI prefabs',json.dumps(ms[:25],ensure_ascii=False)[:5000])
t=tarfile.open(r'D:\gamelab_cache\last_asylum\probe_20261116\lua_src.tgz')
for m in t.getmembers():
 if not m.isfile() or '/._' in m.name or not ('/scenes/worldscene/' in m.name or '/logic/map/' in m.name):continue
 b=t.extractfile(m).read()
 if b'lookAtFor3D' in b and not m.name.endswith('/worldmodelutil.lua'):
  out=p/'code'/m.name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(b);lines=b.decode('utf-8','replace').splitlines();print('LOOKAT',m.name,[(i+1,s.strip()) for i,s in enumerate(lines) if 'lookAtFor3D' in s][:10])
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
rows=json.loads((p/'original_display_components.json').read_text(encoding='utf-8'));f=__import__('pathlib').Path(rows[0]['bundles'][0]['path']);b=f.read_bytes();e=UnityPy.load(b[8:] if b.startswith(b'UnityRawUnityFS\0') else b);print('unity',next(iter(e.objects)).assets_file.unity_version)
