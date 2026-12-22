"""Extract original LW update indexes; never install APKs or infer source names."""
import json,zipfile,hashlib,re
from pathlib import Path
from datetime import datetime

ROOT=Path(r'D:\gamelab_cache\_awm\20261117\last_war_smoke')
OUT=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119');OUT.mkdir(parents=True,exist_ok=True)
apk=ROOT/'input_live/install_time_pack.apk'
report={'at':datetime.now().astimezone().isoformat(),'apk':str(apk),'indexes':[]}
with zipfile.ZipFile(apk) as z:
    for n in ['VERSION_dev.txt','AssetBundles/download.version','AssetBundles/gameres.version','AssetBundles/packageres.version','AssetBundles/gameres']:
        original='assets/'+n
        data=z.read(original);target=OUT/Path(n).name
        if target.exists():assert target.read_bytes()==data
        else:target.write_bytes(data)
        report['indexes'].append({'apk_entry':original,'path':str(target),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'preview':data[:350].decode('utf-8','replace')})
    report['config_candidates']=[n for n in z.namelist() if re.search(r'urlconfig|cdnconfig|serverurl|localconfig|appversion',n,re.I)]
(OUT/'original_index_receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
