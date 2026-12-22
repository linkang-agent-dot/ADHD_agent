"""Bounded byte-string inspection of the one already-cached APK, without execution."""
import json, re, zipfile, hashlib
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent
A=R/'美术资产/交付暂存/A主城_20261119/WOS_01a1f316'
apk=Path('D:/gamelab_cache/wos/probe_20261116/base.apk')
found=[];scanned=0;members=[]
with zipfile.ZipFile(apk) as z:
 for info in z.infolist():
  name=info.filename
  if not (name.startswith('assets/') or name.endswith(('libil2cpp.so','.dex'))):continue
  if info.file_size>128*2**20:continue
  scanned+=info.file_size
  raw=z.read(info)
  if info.file_size>2**20:members.append({'name':name,'bytes':info.file_size})
  values=set(v.decode('utf-8','replace').split('?')[0] for v in re.findall(rb'https?://[^\x00\s<>"\x27\\]{5,300}',raw))
  for v in re.findall(rb'h\x00t\x00t\x00p\x00(?:s\x00)?[^\r\n]{10,600}',raw):
   s=v.decode('utf-16-le','ignore').split('\x00')[0]
   match=re.match(r'https?://[^\s<>"\x27\\]{5,300}',s)
   if match:values.add(match[0].split('?')[0])
  if values:found.append({'member':name,'sha256':hashlib.sha256(raw).hexdigest(),'urls':sorted(values)})
data={'at':datetime.now().astimezone().isoformat(),'apk':str(apk),'scanned_uncompressed_bytes':scanned,'large_members':members,'findings':found}
(A/'缓存APK_URL字节审计.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
interesting=[{'member':r['member'],'urls':[u for u in r['urls'] if not any(s in u.lower() for s in ('google','android','facebook','microsoft','w3.org','youtube','unity3d.com','apache','iana','example.','rfc','mozilla','apple.com'))]} for r in found]
print(json.dumps({'scanned_bytes':scanned,'large_members':members,'interesting':[r for r in interesting if r['urls']]},ensure_ascii=False))
