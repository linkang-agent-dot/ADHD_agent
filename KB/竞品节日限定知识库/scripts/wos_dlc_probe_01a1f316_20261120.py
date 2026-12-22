"""Read cached WOS source/version evidence before attempting any official DLC URL."""
import json, re, hashlib, zipfile
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent
OUT=R/'美术资产/交付暂存/A主城_20261119/WOS_01a1f316'
OUT.mkdir(exist_ok=True)
BASE=Path('D:/gamelab_cache/wos')
apk=BASE/'probe_20261116/base.apk'
def write(name,data):(OUT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def urls(raw):
    found=re.findall(rb'https?://[^\x00\s<>"\x27\\]{5,240}',raw)
    return sorted(set(v.decode('utf-8','replace').split('?')[0] for v in found))
rows=[]
with zipfile.ZipFile(apk) as z:
    names=z.namelist()
    selected=[]
    for info in z.infolist():
        name=info.filename
        if info.file_size>12*2**20 or not name.startswith('assets/'):continue
        if any(s in name.lower() for s in ('config','version','update','manifest','setting','server','address','endpoint','init','catalog','assetbundle')):selected.append(info)
    for info in selected:
        raw=z.read(info);found=urls(raw)
        row={'name':info.filename,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'urls':found}
        if len(raw)<16000 and any(s in info.filename.lower() for s in ('config','version','server','setting','manifest')):
            try:row['text']=raw.decode('utf-8')
            except UnicodeDecodeError:pass
        rows.append(row)
    listing=[{'name':i.filename,'bytes':i.file_size} for i in z.infolist() if i.filename.startswith('assets/') and (i.file_size<300000 or any(s in i.filename.lower() for s in ('lua','metadata','assembl','globalgamemanagers')))]
other=[]
for p in (BASE/'probe_20261116/lua').glob('*.lua'):
    if p.stat().st_size>4*2**20:continue
    raw=p.read_bytes();found=urls(raw)
    hits=[line[:800] for line in raw.decode('utf-8','replace').splitlines() if any(s in line.lower() for s in ('cdn','http://','https://','assetbundle','resversion','resourceurl','hotupdate','asset_url'))]
    if found or hits:other.append({'path':str(p),'urls':found,'hits':hits[:15]})
samples=json.loads((R/'美术资产/主城皮肤_批次_20261119/WOS/原源10款复查.json').read_text(encoding='utf-8'))
write('缓存客户端与官方入口审计.json',{'at':datetime.now().astimezone().isoformat(),'apk':str(apk),'apk_members':len(names),'selected_members':rows,'asset_listing':listing,'cached_lua_candidates':other,'prior_10_empty_samples':samples,'note':'Cached APK version must not be silently equated to separate raw1.34.19 asset/config index; no media qualified yet.'})
print(json.dumps({'output':str(OUT),'apk_members':len(names),'selected_count':len(rows),'selected':[{'name':r['name'],'bytes':r['bytes'],'urls':r['urls']} for r in rows],'asset_listing':listing[:45],'lua_urls':[{'path':r['path'],'urls':r['urls']} for r in other]},ensure_ascii=False))
