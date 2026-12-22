"""Read original APK indices/resource manifests and cached source shapes only."""
import json,zipfile,re,hashlib,csv
from pathlib import Path
C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\puzzles_and_survival')
D=Path(r'D:\gamelab_cache\pns_night_01a1f316_20261119');D.mkdir(exist_ok=True)
I=Path(r'D:\gamelab_cache\_awm\20261117\pns_smoke\input')
rows=[]
for apk in I.glob('*.apk'):
 with zipfile.ZipFile(apk) as z:
  assets=[m for m in z.infolist() if m.filename.startswith('assets/')]
  selected=[m for m in assets if m.file_size<8*2**20 and re.search(r'(?i)(manifest|version|config|resinfo|filelist|abinfo|resource|catalog|url|host)',m.filename) and not m.filename.endswith('.assetbundles')]
  small=[]
  for m in selected[:60]:
   raw=z.read(m);sha=hashlib.sha256(raw).hexdigest();p=D/(apk.stem+'_'+sha[:12]+'_'+Path(m.filename).name);p.write_bytes(raw)
   readable=raw.decode('utf-8',errors='replace');urls=sorted(set(re.findall(r'https?://[^\s\x00<>\"\x27]+',readable)))
   small.append({'member':m.filename,'bytes':len(raw),'path':str(p),'sha256':sha,'urls':urls[:30]})
  rows.append({'apk':str(apk),'assets_count':len(assets),'selected_small_resources':small,'asset_other_names':[(m.filename,m.file_size) for m in assets if m.file_size<2*2**20 and not m.filename.endswith('.assetbundles')][:80]})
images=json.loads((C/'art_index/images.json').read_text(encoding='utf-8'))
world=Path(r'D:\gamelab_cache\pns_night_20261119_sprite_worldmap.json')
worldrows=json.loads(world.read_text(encoding='utf-8'))['items'] if world.is_file() else []
extra=[]
with zipfile.ZipFile(I/'abPack1.apk') as z:
 for m in z.infolist():
  if 'ABAsset' in m.filename:
   item={'member':m.filename,'bytes':m.file_size}
   if m.file_size<2*2**20:
    raw=z.read(m);p=D/Path(m.filename).name
    if not p.is_file():p.write_bytes(raw)
    item.update(path=str(p),header_hex=raw[:48].hex(),printable_head=repr(raw[:48]))
   extra.append(item)
result={'rows':rows,'images_schema':{'type':type(images).__name__,'count':len(images),'sample':images[:2],'type_counts':{k:sum(r.get('type')==k for r in images) for k in {r.get('type') for r in images}}},'abasset_files':extra,'worldmap_sprite_rows':len(worldrows),'army_sprite_matches':[r for r in worldrows if re.search(r'army(?:32|33|34|35|36|40)',r['name'],re.I)],'army_names_sample':[r['name'] for r in worldrows if 'army' in r['name'].lower()][:15],'searched_original_nondefault':True,'downloaded_new_apk':False,'website_modified':False}
(D/'source_probe.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'out':str(D/'source_probe.json'),'apk_selected':[{r['apk']:len(r['selected_small_resources'])} for r in rows],'abasset_files':extra,'worldmap_sprite_rows':len(worldrows),'army_matches':len(result['army_sprite_matches']),'army_sample':result['army_names_sample'],'images_type_counts':result['images_schema']['type_counts']},ensure_ascii=False)[:4000])
