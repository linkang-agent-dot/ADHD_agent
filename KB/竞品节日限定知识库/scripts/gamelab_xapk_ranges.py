"""Read original APK members through HTTPS byte ranges, avoiding a second full XAPK.

Only an observed inventory URL is accepted. Bearer key remains in process memory.
Serial reads pin ETag, Content-Range and length; ZipFile verifies each extracted CRC.
Retains partial files on failure. Never deletes, overwrites, resigns or installs.
Refs: docs.python.org/3/library/zipfile.html and /http.client.html
"""
import argparse,hashlib,http.client,json,os,shutil,time,zipfile
from datetime import datetime,timedelta
from pathlib import Path

ap=argparse.ArgumentParser(__doc__)
ap.add_argument('--inventory',type=Path,required=True)
ap.add_argument('--name',required=True)
ap.add_argument('--out',type=Path,required=True)
ap.add_argument('--inspect-only',action='store_true',help='Probe metadata/range support; no local files written')
args=ap.parse_args()
cache=Path('D:/gamelab_cache').resolve()
assert args.out.resolve().is_relative_to(cache) and not args.out.exists()
index=json.loads(args.inventory.read_text(encoding='utf-8'))
assert isinstance(index,dict) and isinstance(index['items'],list)
found=[r for r in index['items'] if r['name']==args.name and r['dir'] is False]
assert len(found)==1 and args.name.lower().endswith('.xapk')
url=found[0]['url'];assert url.startswith('/api/game-files/') and not url.startswith('//')
now=datetime.now().astimezone()
assert now.hour>=21 or now.hour<9 or (now.hour==9 and now.minute<30),'Outside night shift'
cutoff=now.replace(hour=9,minute=30,second=0,microsecond=0)
if now>=cutoff:cutoff+=timedelta(days=1)
deadline=min(time.monotonic()+1200,time.monotonic()+(cutoff-now).total_seconds())
key=os.environ.get('GAMELAB_APP_KEY')
if not key and os.name=='nt':
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as reg:
        key=winreg.QueryValueEx(reg,'GAMELAB_APP_KEY')[0]
assert key,'GAMELAB_APP_KEY unavailable in process/User environment'

class RangedArchive:
    def __init__(self):
        self.conn=http.client.HTTPSConnection('gamelab.tap4fun.com',timeout=30)
        self.pos=0;self.requests=0;self.fetched=0
        self.headers={'Authorization':'Bearer '+key,'Accept-Encoding':'identity','User-Agent':'gamelab-night-ranges/1'}
        self.conn.request('HEAD',url,headers=self.headers)
        response=self.conn.getresponse();assert response.status==200,'HEAD HTTP '+str(response.status)
        self.size=int(response.getheader('Content-Length'))
        self.etag=response.getheader('ETag')
        assert self.etag and not self.etag.startswith('W/'),'Strong ETag needed to pin the archive'
        assert response.getheader('Accept-Ranges')=='bytes'
        response.read()
    def seekable(self):return True
    def readable(self):return True
    def tell(self):return self.pos
    def seek(self,offset,whence=0):
        value=offset if whence==0 else self.pos+offset if whence==1 else self.size+offset if whence==2 else -1
        assert 0<=value<=self.size,'Archive seek outside bounds'
        self.pos=value;return value
    def read(self,n=-1):
        assert time.monotonic()<deadline,'Night/20-minute transfer deadline reached'
        n=min(self.size-self.pos,n if n>=0 else self.size-self.pos)
        if n==0:return b''
        assert n<=8*1024**2,'Refusing an unbounded memory read'
        start=self.pos;end=start+n-1
        self.conn.request('GET',url,headers=self.headers|{'Range':f'bytes={start}-{end}','If-Match':self.etag})
        response=self.conn.getresponse()
        assert response.status==206,'Byte range must return 206, got '+str(response.status)
        assert response.getheader('Content-Range')==f'bytes {start}-{end}/{self.size}','Unexpected range'
        assert response.getheader('ETag')==self.etag,'Archive changed during transfer'
        assert int(response.getheader('Content-Length'))==n
        assert response.getheader('Content-Encoding') in [None,'identity']
        payload=response.read(n+1);assert len(payload)==n,'Incomplete range body'
        self.requests+=1;self.fetched+=len(payload);self.pos+=n
        assert self.fetched<=self.size+32*1024**2,'Unexpected repeated large reads'
        return payload
    def close(self):self.conn.close()

remote=RangedArchive()
try:
    with zipfile.ZipFile(remote) as z:
        mi=z.getinfo('manifest.json');assert mi.file_size<=1024**2
        manifest=json.loads(z.read(mi))
        rows=manifest['split_apks'];assert isinstance(rows,list) and rows
        names=[r['file'] for r in rows]
        assert len(names)==len(set(names))
        assert all(Path(n).name==n and n.endswith('.apk') for n in names)
        members=[z.getinfo(n) for n in names]
        assert all(m.compress_type in [0,8] and not (m.flag_bits&1) for m in members)
        total=sum(m.file_size for m in members)
        summary={'gamelab_url':url,'archive_bytes':remote.size,'etag':remote.etag,'package':manifest['package_name'],
            'version':manifest['version_name'],'versionCode':manifest['version_code'],'apk_bytes':total,
            'members':[{'name':m.filename,'bytes':m.file_size,'compressed':m.compress_size,'method':m.compress_type} for m in members],
            'free_D':shutil.disk_usage(cache).free,'range_probe':True}
        print(json.dumps(summary,ensure_ascii=False),flush=True)
        if not args.inspect_only:
            assert shutil.disk_usage(cache).free>total+512*1024**2,'Insufficient D reserve; no extraction started'
            args.out.mkdir(parents=True)
            records=[];remaining=total
            for member in members:
                assert shutil.disk_usage(cache).free>remaining+512*1024**2,'D reserve changed before next member'
                final=args.out/member.filename;partial=final.with_name(final.name+'.partial')
                with z.open(member) as src,partial.open('xb') as dst:
                    while True:
                        chunk=src.read(4*1024**2)
                        if not chunk:break  # Reading to EOF checks the member CRC.
                        assert shutil.disk_usage(cache).free>len(chunk)+256*1024**2,'D emergency reserve reached; partial retained'
                        dst.write(chunk)
                assert partial.stat().st_size==member.file_size
                assert not final.exists();partial.rename(final)
                with final.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
                records.append({'file':final.name,'bytes':final.stat().st_size,'sha256':sha,
                    'zip_crc32':f'{member.CRC:08x}','compressed_bytes':member.compress_size,'local_header_offset':member.header_offset})
                remaining-=member.file_size
                print(json.dumps({'completed_member':final.name,'bytes':member.file_size},ensure_ascii=False),flush=True)
            proof={k:summary[k] for k in ['gamelab_url','archive_bytes','etag','package','version','versionCode']}
            proof.update(files=records,bytes=total,archive_retained=False,started=now.isoformat(),finished=datetime.now().astimezone().isoformat(),
                range_requests=remote.requests,range_bytes=remote.fetched,
                verification='Original APK member payloads, pinned archive ETag and exact HTTP206 ranges; ZIP extraction CRC and disk SHA256. Full XAPK not stored, no resigning, no independent signing-origin certification.')
            def save(name,data):
                p=args.out.parent/name;assert not p.exists()
                p.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
            save('xapk_manifest.json',manifest);save('apk-set-evidence.json',proof)
            (args.out/'apk-inputs.sha256').write_bytes(''.join(r['sha256']+'  '+r['file']+'\n' for r in records).encode('ascii'))
            print(json.dumps({'complete':True,'package':proof['package'],'bytes':total,'range_requests':remote.requests,'range_bytes':remote.fetched},ensure_ascii=False))
finally:
    remote.close()
