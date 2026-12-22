from gr_art import *
from PIL import Image
import io,urllib.request,urllib.parse,datetime
sys.path.insert(0,str(cli.parent))
import call_grfal as api
base=api.get_base_url(None)
for i in range(16,17):
 if P(f"gr{i}.path").exists():continue
 id=P(f'art{i}.id').read_text()
 v=json.loads(subprocess.check_output([sys.executable,str(cli),'--check-task',id],stderr=subprocess.DEVNULL))
 print(i,v.get('status'),v.get('success'))
 out=P('C:/ADHD_agent/GRFal返图台账')/datetime.datetime.now().strftime('%Y%m%d')/id
 out.mkdir(exist_ok=True,parents=True)
 for n,url in enumerate(v.get('result',[])):
  try:
   req=urllib.request.Request(url)
   if urllib.parse.urlsplit(url).hostname==urllib.parse.urlsplit(base).hostname:req.add_header('Authorization','Bearer '+api.get_bearer_token(base_url=base,auth_interactive=False))
   data=urllib.request.urlopen(req,timeout=60).read()
   im=Image.open(io.BytesIO(data));w,h=im.size
   dest=out/f'{n+1}_{w}x{h}.{im.format.lower()}'
   dest.write_bytes(data)
   P(f'gr{i}.path').write_text(str(dest),encoding='utf8')
   print(dest)
  except Exception as e: print(type(e).__name__,getattr(e,'code',''),urllib.parse.urlsplit(url).hostname)


