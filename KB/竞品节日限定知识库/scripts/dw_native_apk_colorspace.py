"""Read original XAPK nested APK settings through authenticated curl byte ranges."""
import io,json,os,re,struct,subprocess,sys,zipfile,hashlib
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
from dw_native_fetch import ROOT
APKROOT=ROOT/'apk_settings';APKROOT.mkdir(parents=True,exist_ok=True)
def key():
    v=os.environ.get('GAMELAB_APP_KEY')
    if not v:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as h:v=winreg.QueryValueEx(h,'GAMELAB_APP_KEY')[0]
    return v
class Remote(io.RawIOBase):
    def __init__(self,url):
        self.url=url;self.pos=0;self.receipts=[]
        hp=APKROOT/'source_head.txt'
        if not hp.exists():
            r=subprocess.run(['curl.exe','-sS','--fail','--location','--head','--connect-timeout','20','--max-time','60','-H','@-','-o',str(hp),'https://gamelab.tap4fun.com'+url],input='Authorization: Bearer '+key()+'\n',text=True,capture_output=True,timeout=70)
            if r.returncode:raise RuntimeError('HEAD failed '+str(r.returncode)+' '+r.stderr[:200])
        h=hp.read_text();sizes=re.findall(r'(?im)^content-length:\s*(\d+)',h);assert sizes,h
        self.size=int(sizes[-1]);print('XAPK bytes',self.size,flush=True)
    def readable(self):return True
    def seekable(self):return True
    def tell(self):return self.pos
    def seek(self,off,whence=0):self.pos=off if whence==0 else self.pos+off if whence==1 else self.size+off;return self.pos
    def read(self,n=-1):
        if n<0:n=self.size-self.pos
        n=min(n,self.size-self.pos)
        if n<=0:return b''
        assert n<=32*1024*1024,('unexpected large range',n)
        start=self.pos;end=start+n-1;fp=APKROOT/f'range_{start}_{end}.bin';hp=fp.with_suffix('.headers.txt')
        if not fp.exists():
            r=subprocess.run(['curl.exe','-sS','--fail','--location','--connect-timeout','20','--max-time','90','--max-filesize',str(32*1024*1024),'-r',f'{start}-{end}','-H','@-','-D',str(hp),'-o',str(fp),'https://gamelab.tap4fun.com'+self.url],input='Authorization: Bearer '+key()+'\n',text=True,capture_output=True,timeout=100)
            if r.returncode:raise RuntimeError('range failed '+str(r.returncode)+' '+r.stderr[:200])
        data=fp.read_bytes();assert len(data)==n,(len(data),n)
        headers=hp.read_text();assert re.search(r'(?im)^HTTP/\S+\s+206',headers),headers[:1000]
        self.receipts.append({'url':self.url,'range':[start,end],'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'cache':str(fp)})
        self.pos+=len(data);return data
class Span(io.RawIOBase):
    def __init__(self,remote,start,size):self.r=remote;self.start=start;self.size=size;self.pos=0
    def seekable(self):return True
    def readable(self):return True
    def tell(self):return self.pos
    def seek(self,p,w=0):self.pos=p if w==0 else self.pos+p if w==1 else self.size+p;return self.pos
    def read(self,n=-1):
        if n<0:n=self.size-self.pos
        n=min(n,self.size-self.pos)
        if n<=0:return b''
        self.r.seek(self.start+self.pos);d=self.r.read(n);self.pos+=len(d);return d
def local_data_start(r,z):
    r.seek(z.header_offset);h=r.read(30);assert h[:4]==b'PK\x03\x04';n,x=struct.unpack_from('<HH',h,26)
    return z.header_offset+30+n+x
def find(v,path=''):
    if isinstance(v,dict):
        for k,x in v.items():
            if 'colorspace' in k.lower() or 'graphicsapi' in k.lower() or k in ['bundleVersion','productName','m_Version','m_CompanyName','m_ProductName']:yield {'path':path+'/'+k,'value':x}
            elif isinstance(x,(dict,list)):yield from find(x,path+'/'+k)
    elif isinstance(v,list):
        for i,x in enumerate(v):yield from find(x,path+'/'+str(i))
def main():
    d=json.loads((ROOT/'directories/apk.json').read_text(encoding='utf8'));item=next(x for x in d['items'] if x['name'].endswith('.xapk'));r=Remote(item['url'])
    out={'source':item,'source_bytes':r.size,'method':'HTTP206 byte ranges via curl, original ZIP metadata and member CRC verified by zipfile; no full XAPK download','apk_entries':[],'settings':[]}
    with zipfile.ZipFile(r) as outer:
        for z in outer.infolist():
            if z.filename.endswith('.apk'):out['apk_entries'].append({'name':z.filename,'bytes':z.file_size,'compressed_bytes':z.compress_size,'compression':z.compress_type,'CRC32':hex(z.CRC)})
        print('APK entries',out['apk_entries'],flush=True)
        mf=next((z for z in outer.infolist() if z.filename=='manifest.json'),None)
        if mf:out['xapk_manifest']=json.loads(outer.read(mf))
        base=next(z for z in outer.infolist() if z.filename.endswith('.apk') and not any(t in z.filename.lower() for t in ['config.','split_','install_time_pack']))
        if base.compress_type!=zipfile.ZIP_STORED:
            out['unresolved']='Base APK is compressed in outer XAPK; range-only nested extraction not possible without downloading that compressed entry.'
        else:
            start=local_data_start(r,base);span=Span(r,start,base.file_size)
            with zipfile.ZipFile(span) as apk:
                names=[n for n in apk.namelist() if n.endswith(('/globalgamemanagers','/globalgamemanagers.assets'))]
                out['base_apk_member']=base.filename;out['base_apk_span_start']=start;out['global_managers_members']=names
                for name in names:
                    raw=apk.read(name);fp=APKROOT/Path(name).name;fp.write_bytes(raw);env=UnityPy.load(raw);objects=[];errors=[]
                    for obj in env.objects:
                        try:t=obj.read_typetree()
                        except Exception as e:errors.append({'type':obj.type.name,'id':str(obj.path_id),'error':str(e)});continue
                        matches=list(find(t))
                        if matches or obj.type.name in ['PlayerSettings','BuildSettings','GraphicsSettings']:
                            objects.append({'type':obj.type.name,'id':str(obj.path_id),'matches':matches});(APKROOT/(obj.type.name+'_'+str(obj.path_id)+'.json')).write_text(json.dumps(t,ensure_ascii=False,indent=2),encoding='utf8')
                    out['settings'].append({'member':name,'path':str(fp),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'objects':objects,'errors':errors})
    out['ranges']=r.receipts
    (APKROOT/'colorspace_evidence.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps({'settings':out['settings'],'unresolved':out.get('unresolved'),'manifest':out.get('xapk_manifest')},ensure_ascii=False)[:6000])
if __name__=='__main__':main()
