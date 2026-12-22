"""Read selected members of a large gamelab ZIP/APK using authenticated HTTP ranges.

All byte fragments, receipts and extracted originals stay in D:/gamelab_cache.
Read-only; no full archive transfer fallback; no game execution.
"""
import argparse
import io
import json
import os
import re
import subprocess
import zipfile
from datetime import datetime
from pathlib import Path

def key_from_environment():
    key = os.environ.get('GAMELAB_APP_KEY')
    if not key:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as env:
            key = winreg.QueryValueEx(env,'GAMELAB_APP_KEY')[0]
    if not key:
        raise RuntimeError('GAMELAB_APP_KEY unavailable')
    return key

def on_cache(path):
    path = path.resolve()
    assert path.is_relative_to(Path('D:/gamelab_cache').resolve())
    return path

class RemoteZipFile(io.RawIOBase):
    def __init__(self, url, size, cache):
        assert url.startswith('/api/game-files/')
        self.url = 'https://gamelab.tap4fun.com'+url
        self.size = size
        self.cache = on_cache(cache)
        self.cache.mkdir(parents=True,exist_ok=True)
        self.pos = 0
        self.key = key_from_environment()

    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, offset, whence=0):
        self.pos = offset + (0 if whence == 0 else self.pos if whence == 1 else self.size)
        if self.pos < 0: raise ValueError('negative seek')
        return self.pos

    def read(self, size=-1):
        end = self.size if size < 0 else min(self.size,self.pos+size)
        if end <= self.pos: return b''
        start = self.pos
        path = self.cache/f'{start}-{end-1}.bin'
        receipt_path = path.with_suffix('.receipt.json')
        if path.exists():
            receipt = json.loads(receipt_path.read_text(encoding='utf-8'))
            assert receipt['http'] == 206 and receipt['url'] == self.url
            assert path.stat().st_size == end-start
        else:
            now = datetime.now().astimezone()
            assert now.hour >= 21 or now.hour < 9 or (now.hour == 9 and now.minute < 30), 'Outside night shift'
            cmd = ['curl.exe','--fail','--silent','--show-error','--location',
                '--connect-timeout','20','--max-time','180','--max-filesize',str(end-start),
                '--range',f'{start}-{end-1}','-H','@-','--output',str(path),'-w','%{json}',self.url]
            proc = subprocess.run(cmd,input=('Authorization: Bearer '+self.key+'\n').encode(),capture_output=True,timeout=185)
            info = json.loads(proc.stdout.decode('utf-8')) if proc.stdout else {}
            receipt = {'at':now.isoformat(timespec='seconds'),'url':self.url,'start':start,
                'end_inclusive':end-1,'http':info.get('http_code'),'exit':proc.returncode,
                'bytes':info.get('size_download'),'seconds':info.get('time_total'),
                'error':proc.stderr.decode('utf-8',errors='replace')}
            receipt_path.write_text(json.dumps(receipt,indent=2),encoding='utf-8')
            assert proc.returncode == 0 and receipt['http'] == 206, 'Range request failed; full download not allowed'
            assert path.stat().st_size == end-start
        data = path.read_bytes()
        self.pos = end
        return data

def main():
    ap = argparse.ArgumentParser(__doc__)
    ap.add_argument('--url',required=True)
    ap.add_argument('--size',required=True,type=int,help='Actual HEAD Content-Length')
    ap.add_argument('--out-dir',type=Path,required=True)
    ap.add_argument('--match',default='')
    ap.add_argument('--extract',help='Exact member name from saved central directory')
    ap.add_argument('--destination',type=Path)
    args = ap.parse_args()
    out = on_cache(args.out_dir)
    remote = RemoteZipFile(args.url,args.size,out/'ranges')
    with zipfile.ZipFile(remote) as archive:
        entries = [{'name':x.filename,'bytes':x.file_size,'compressed':x.compress_size,
            'compression':x.compress_type,'header_offset':x.header_offset,'crc32':x.CRC} for x in archive.infolist()]
        (out/'zip_index.json').write_text(json.dumps({'url':remote.url,'archive_bytes':args.size,
            'entries':entries},ensure_ascii=False,indent=2),encoding='utf-8')
        if args.extract:
            assert args.destination is not None
            target = on_cache(args.destination)
            assert not target.exists(), 'Refusing to overwrite extracted original'
            target.parent.mkdir(parents=True,exist_ok=True)
            # archive.read verifies the member CRC after decompression.
            target.write_bytes(archive.read(args.extract))
            print(json.dumps({'extracted':args.extract,'output':str(target),'bytes':target.stat().st_size},ensure_ascii=False))
        matched = [r for r in entries if not args.match or re.search(args.match,r['name'],re.I)]
        print(json.dumps({'entries':len(entries),'matched':len(matched),'sample':matched[:20],
            'downloaded_range_bytes':sum(p.stat().st_size for p in (out/'ranges').glob('*.bin'))},ensure_ascii=False))

if __name__ == '__main__': main()
