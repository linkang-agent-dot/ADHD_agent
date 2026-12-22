"""Read bounded IL2CPP string literals rather than greedy concatenated strings."""
import zipfile,struct,json,re
from pathlib import Path
D=Path(r'D:\gamelab_cache\pns_night_01a1f316_20261119')
apk=Path(r'D:\gamelab_cache\_awm\20261117\pns_smoke\input\com.global.ztmslg.apk')
with zipfile.ZipFile(apk) as z:
 member=next(n for n in z.namelist() if n.endswith('global-metadata.dat'));raw=z.read(member)
magic,version,offset,size,data_offset,data_size=struct.unpack_from('<6I',raw)
assert magic==0xfab11baf and version==31 and size%8==0 and offset+size<=len(raw) and data_offset+data_size<=len(raw)
urls=[];selected=[];literals=[]
for p in range(offset,offset+size,8):
 length,index=struct.unpack_from('<II',raw,p);assert index+length<=data_size
 if length>2048:literals.append('');continue
 try:s=raw[data_offset+index:data_offset+index+length].decode('utf-8')
 except UnicodeError:literals.append('');continue
 literals.append(s)
 if s.startswith(('https://','http://')):urls.append(s)
 if any(x in s.lower() for x in ['server.json','cdn','versionurl','resurl','version.txt','abasset','assetbundles','guidname','abhash']):selected.append(s)
contexts=[]
for i,s in enumerate(literals):
 if s in ['ABAsset','/PackageVersion.txt','Version.txt','https://puzzles-config.37games.com/server.json?']:
  contexts.append({'literal':s,'neighbors':[{'index':j,'value':literals[j]} for j in range(max(0,i-10),min(len(literals),i+11)) if len(literals[j])<220]})
out={'metadata_version':version,'literal_count':size//8,'url_literals':urls,'resource_config_literals':selected,'path_contexts':contexts}
(D/'literal_urls.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'literal_count':size//8,'path_contexts':contexts,'urls_count':len(urls)},ensure_ascii=False)[:9000])
