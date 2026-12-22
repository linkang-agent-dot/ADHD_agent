"""Locate exact original nondefault atlas GUIDs and public resource CDN literals."""
import json,re,zipfile,urllib.parse
from pathlib import Path
D=Path(r'D:\gamelab_cache\pns_night_01a1f316_20261119')
v=json.loads((D/'Version.txt').read_text(encoding='utf-8-sig'));print('VERSION_KEYS',list(v))
ab=v.get('abList',[]);print('ABLIST_SHAPE',type(ab).__name__,len(ab),'SAMPLE',str(ab)[:1600])
rows=ab if isinstance(ab,list) else list(ab.values())
hits=[r for r in rows if re.search(r'(?i)(army(?:32|33|34)(?:[._/]|$)|cdn|server\.json)',str(r))]
world=[r for r in rows if 'worldmap' in str(r).lower()]
containers=json.loads(Path(r'D:\gamelab_cache\ui_review_20261117\pns_containers.json').read_text(encoding='utf-8'))
keys=[{'path':k,'source':val} for k,val in containers.items() if any(s in k.lower() for s in ['cdnmanager','worldmapprefabmanager','serverconfig','downloadmanager','updatemanager','urlconfig'])]
urls=[]
for apk in [Path(r'D:\gamelab_cache\_awm\20261117\pns_smoke\input\com.global.ztmslg.apk'),Path(r'D:\gamelab_cache\_awm\20261117\pns_smoke\input\config.arm64_v8a.apk')]:
 with zipfile.ZipFile(apk) as z:
  for m in z.infolist():
   if not m.filename.endswith(('global-metadata.dat','libil2cpp.so')):continue
   data=z.read(m)
   for raw in set(re.findall(rb'https?://[a-zA-Z0-9._~:/?&=%+@!#$(),;\[\]-]{5,400}',data)):
    text=raw.decode('ascii')
    if any(k in text.lower() for k in ['cdn','server.json','37games','37.com','resversion','resource']):urls.append({'apk':str(apk),'member':m.filename,'url':text})
payload={'version_keys':list(v),'first_ab_entry':rows[0] if rows else None,'army32_33_34_manifest_entries':hits,'worldmap_bundle_count':len(world),'worldmap_sample':world[:6],'source_code_keys':keys,'resource_cdn_literals':urls}
(D/'version_atlas_cdn_probe.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'army_hits':hits,'worldmap_count':len(world),'world_sample':world[:4],'source_code_keys':keys,'resource_cdn_urls':[{'url':r['url']} for r in urls if 'server.json' in r['url'] or 'cdn' in r['url'].lower()][:25],'out':str(D/'version_atlas_cdn_probe.json')},ensure_ascii=False)[:8500])
