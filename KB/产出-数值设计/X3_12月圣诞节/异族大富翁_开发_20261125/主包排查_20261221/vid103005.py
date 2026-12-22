from ml import *
import concurrent.futures as cf,hashlib
out=Path('C:/ADHD_agent/tmp/club103005')
dest=out/'check'
dest.mkdir(exist_ok=True)
def fetch(p):
 f=dest/p.name
 oid=p.read_text().split('sha256:')[1].split()[0]
 if not f.exists():
  r=s.get(base+'/repository/files/'+up.quote(p.as_posix(),safe='')+'/raw',params={'ref':tip,'lfs':'true'},timeout=35)
  assert hashlib.sha256(r.content).hexdigest()==oid,r.status_code
  f.write_bytes(r.content)
 info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(f)]))['streams'][0]
 r=sp.run(['ffmpeg','-v','error','-threads','2','-i',str(f),'-vf','scale=64:32,format=gray','-f','rawvideo','-'],capture_output=True)
 assert not r.stderr and r.stdout
 frames=[r.stdout[i:i+2048] for i in range(0,len(r.stdout),2048)]
 print(p.name,*[info.get(x) for x in ('codec_name','profile','level','width','height','pix_fmt','r_frame_rate')],len(frames),min(max(z[:1024]) for z in frames),min(max(z[1024:]) for z in frames),flush=True)
tip=local('rev-parse','origin/master').strip()
fs=[p for p in t if p.endswith('.mp4') and (('103005' in p or 'fletcher_skin05' in p or ('1030/103004' in p and 'idle' in p)))]
def check(p):
 try:
  ptr=out/Path(p).name
  actual=dest/ptr.name
  if not actual.exists():
   r=s.get(base+'/repository/files/'+up.quote(p,safe='')+'/raw',params={'ref':tip,'lfs':'true'},timeout=45)
   assert hashlib.sha256(r.content).hexdigest()==ptr.read_text().split('sha256:')[1].split()[0]
   actual.write_bytes(r.content)
  fetch(ptr)
 except Exception as e: print(Path(p).name,type(e).__name__)
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(check,fs))
