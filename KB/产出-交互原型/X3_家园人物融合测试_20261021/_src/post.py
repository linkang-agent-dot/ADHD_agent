# green -> grfal remove_background -> verify_transparency -> despill
import subprocess,sys,json,re,os,urllib.request,glob
G=r'C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py'
SK=r'C:\Users\linkang\.claude\skills\x3-media\scripts'
D=r'C:\ADHD_agent\KB\产出-交互原型\X3_家园人物融合测试_20261021\01_生成原件'
from concurrent.futures import ThreadPoolExecutor
def urls(txt):
  return [u if u.startswith('http') else 'https://grfal.tap4fun.com'+u for u in re.findall(r'"((?:https?://[^"]+|/api/output/[^"]+)\.png)"',txt)]
def one(g):
  out=g.replace('_green','');raw=out.replace('.png','_rmbg_raw.png')
  if not os.path.exists(raw):
    r=subprocess.run([sys.executable,G,'--tool','remove_background','--file','image_paths='+g,'--timeout','300'],capture_output=True)
    t=r.stdout.decode('utf-8','replace');us=urls(t)
    if not us: return g,'NO URL '+t[-300:]
    urllib.request.urlretrieve(us[0],raw)
  v=subprocess.run([sys.executable,SK+r'\verify_transparency.py',raw],capture_output=True)
  subprocess.run([sys.executable,SK+r'\despill_alpha.py','--in',raw,'--out',out],capture_output=True)
  v2=subprocess.run([sys.executable,SK+r'\verify_transparency.py',out],capture_output=True)
  return g,'verify rc %d / after despill rc %d | %s'%(v.returncode,v2.returncode,v2.stdout.decode('utf-8','replace').strip().splitlines()[-1:] )
gs=sorted(glob.glob(D+r'\*_green*.png'))
with ThreadPoolExecutor(6) as ex:
  for g,m in ex.map(one,gs): print(os.path.basename(g),m,flush=True)
