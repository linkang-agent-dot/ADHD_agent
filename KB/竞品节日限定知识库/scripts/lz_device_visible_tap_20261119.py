"""One observed LastZ phone control, using fresh screenshot-to-video coordinate conversion."""
import json,subprocess,hashlib,time
from pathlib import Path
from PIL import Image
ROOT=Path(r'D:\gamelab_cache\_awm\20261119\lastz_retry_01a1f316');p=ROOT/'retry_early.png';meta=json.loads(p.with_suffix('.meta.json').read_text(encoding='utf-8'));job='20261119-100740-393aa6';serial='R5CR30YEZ2F';pkg='com.readygo.barrel.gp';awm=r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe'
assert time.time()-p.stat().st_mtime<90 and meta['privacy_check_safe'] and meta['job']==job
def call(*a):return subprocess.check_output([awm,*a],text=True,encoding='utf-8')
s=json.loads(call('status',job,'--json'));assert s['state']=='running' and s['device']['serial']==serial
u=json.loads(call('device','ui',serial,'--json'));packages=set();risky=False
def walk(n):
 global risky
 if isinstance(n,dict):
  if n.get('package'):packages.add(n['package'])
  if n.get('password') is True or str(n.get('password','')).lower()=='true' or '@' in str(n.get('text','')):risky=True
  for v in n.values():walk(v)
 elif isinstance(n,list):
  for v in n:walk(v)
walk(u);assert pkg in packages and packages.issubset({pkg,'com.android.systemui'}) and not risky
with Image.open(p) as im:w,h=im.size
assert (u['deviceWidth'],u['deviceHeight'])==(w,h)
point=(940,890);video=[round(point[0]*u['videoWidth']/w),round(point[1]*u['videoHeight']/h)]
call('device','tap',serial,*map(str,video))
(ROOT/'close_optional_update.json').write_text(json.dumps({'job':job,'serial':serial,'intent':'关闭明确可见的建议更新弹窗右上X，不进入商店','source':str(p),'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'screenshot_point':point,'video_point':video,'source_size':[w,h],'video_size':[u['videoWidth'],u['videoHeight']]},ensure_ascii=False,indent=2),encoding='utf-8');print('Tapped optional-update close X',video)
