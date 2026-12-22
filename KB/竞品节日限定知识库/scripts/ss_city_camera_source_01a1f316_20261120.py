"""Fetch the exact small original camera-configuration container needed for source-view verification."""
import json,hashlib,zlib,sys,urllib.request
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
from ss_city_dlc_assemble_01a1f316_20261120 import unwrap
sys.stdout.reconfigure(encoding='utf-8')
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554';D=E/'来源证据/原PreviewCameraTransform';D.mkdir(parents=True,exist_ok=True)
rows=json.loads((O/'bundle_rows_GR.json').read_text(encoding='utf-8'));r=next(r for r in rows if r['id']==200666);assert r['size']==34342 and r['vfs']==''
p=D/r['hash'];url='https://ss-global-cdn.akamaized.net/assets/bundle/1.27.200.5155/G/Android/'+r['hash']
if not p.exists():
 with urllib.request.urlopen(url,timeout=30) as response:assert response.status==200;raw=response.read(r['size']+1)
 assert len(raw)==r['size'] and zlib.crc32(raw)==r['crc'];p.write_bytes(raw)
raw=p.read_bytes();assert len(raw)==r['size'] and zlib.crc32(raw)==r['crc'];bundle,header=unwrap(raw);env=UnityPy.load(bundle);records=[]
for obj in env.objects:
 if obj.type.name!='TextAsset':continue
 t=obj.read_typetree();name=t['m_Name'];data=t['m_Script'];records.append({'name':name,'type':type(data).__name__,'length':len(data)})
 if 'camera' in name.lower():
  out=D/(name+'.txt');out.write_bytes(data if isinstance(data,bytes) else data.encode('utf-8','surrogateescape'));records[-1].update(path=str(out),preview=out.read_bytes()[:250].decode('utf-8','replace'))
proof={'source_row':r,'url':url,'original_CRC_verified':True,'sha256':hashlib.sha256(raw).hexdigest(),'purpose':'Original preview camera table for SS sample view; source-root data remains unchanged','records':records};(D/'receipt.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'evidence':str(D/'receipt.json'),'objects':[{'type':o.type.name,'path_id':str(o.path_id)} for o in env.objects if o.type.name not in ('TextAsset',)][:3],'camera_records':[r for r in records if 'camera' in r['name'].lower()],'textasset_count':len(records)},ensure_ascii=False))
