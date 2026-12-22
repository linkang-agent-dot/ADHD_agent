"""Read selected original MDL assemblies from the already cached install-time pack."""
import hashlib,json,subprocess,zipfile,argparse
from pathlib import Path
BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\night')
OUT=BASE/'original_managed';OUT.mkdir(exist_ok=True)
APK=Path(r'D:\gamelab_cache\_awm\20261117\last_war_smoke\input_live\install_time_pack.apk')
ap=argparse.ArgumentParser();ap.add_argument('--assemblies',nargs='+');args=ap.parse_args()
names=args.assemblies or ['Assembly-CSharp','Assembly-CSharp-firstpass','FibMatrix.BaseUtils','FibMatrix.PerfTools','FibMatrix.Rendering','UnityEngine','UnityEngine.CoreModule','UnityEngine.AnimationModule','UnityEngine.DirectorModule','UnityEngine.ParticleSystemModule']
prior=json.loads((OUT/'origin.json').read_text(encoding='utf-8')) if (OUT/'origin.json').exists() else []
rows=[]
with zipfile.ZipFile(APK) as z:
    members=set(z.namelist())
    for name in names:
        member='assets/Assemblies/'+name+'.mdl'
        if member not in members:continue
        raw=z.read(member);key=raw[0]^0x4D;assert key<=64
        decoded=bytes(v^key for v in raw[:key])+raw[key:];assert decoded[:2]==b'MZ'
        p=OUT/(name+'.dll')
        if p.exists():assert p.read_bytes()==decoded
        else:p.write_bytes(decoded)
        row={'source':str(APK)+'!/'+member,'path':str(p),'bytes':len(decoded),'xor_header_length':key,'raw_sha256':hashlib.sha256(raw).hexdigest(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
        if name=='Assembly-CSharp':assert decoded==Path(r'D:\gamelab_cache\_awm\20261117\last_war_smoke\Assembly-CSharp.dll').read_bytes()
        if name.startswith('FibMatrix') or name.endswith('firstpass'):
            cmd=[r'D:\tools\ilspycmd\ilspycmd.exe','--disable-updatecheck','--list','c',str(p)]
            run=subprocess.run(cmd,capture_output=True,encoding='utf-8',errors='replace',check=True)
            row['object_pool_types']=[line for line in run.stdout.splitlines() if 'ObjectPool' in line]
        rows.append(row)
combined=[r for r in prior if r['path'] not in {x['path'] for x in rows}]+rows
(OUT/'origin.json').write_text(json.dumps(combined,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'assemblies':len(rows),'pool_types':{Path(r['path']).name:r['object_pool_types'] for r in rows if r.get('object_pool_types')},'Assembly_CSharp_current_pack_byte_exact':True,'out':str(OUT)},ensure_ascii=False))
