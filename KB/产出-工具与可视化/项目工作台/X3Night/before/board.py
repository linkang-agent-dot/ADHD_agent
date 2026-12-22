from pathlib import Path
import os,json,re,sys,time,datetime as dt,hashlib,subprocess,shutil
from bs4 import BeautifulSoup
B=Path(__file__).resolve().parent
K=B.parents[1]; H=Path.home()
A=K/'产出-数据分析'; S=K/'产出-数值设计'
J=S/'X3_2027年1月节日'; X=S/'X3_12月圣诞节'
D=A/'节日日报_实时'
sys.path.insert(0,str(K/'方法论/tools'))
import window_idle_dingtalk_watch as w
def read(p):return p.read_text(encoding='utf-8-sig')
def obj(p,default=None):
 try:return json.loads(read(p))
 except Exception:return default
def save(p,s):
 t=p.with_suffix(p.suffix+'.new');t.write_text(s,encoding='utf8');os.replace(t,p)
def dump(p,d):save(p,json.dumps(d,ensure_ascii=False))
def stamp(t):return dt.datetime.fromtimestamp(t).strftime('%Y-%m-%d %H:%M:%S')
def clean(s):
 s=re.sub(r'https?://\S+|[a-zA-Z]:[\\/]\S+|[\w-]{28,}','…',str(s))
 return '' if re.search(r'(?i)token\s*[:=]|bearer|secret|密码|密钥|api.?key|cookie|凭证',s) else ' '.join(s.split())[:160]
def windows():
 state=obj(Path(w.STATE_FILE));wins=state['windows'];rows=[]
 for key,st in wins.items():
  if not st.get('alive'):continue
  typ,u=key.split(':',1)
  if not re.fullmatch('[a-zA-Z0-9_-]+',u):continue
  name=clean(st['name']);msg='';artifact='';status=st['state'];ts=''
  try:
   if typ=='codex':
    f=next((H/'.codex/sessions').glob('*/*/*/*'+u+'.jsonl'));info=w.codex_tail(str(f))
    if info.get('running'):status='running' if time.time()-info['last_ts']<1800 else 'stuck'
   elif typ=='claude':
    f=next((H/'.claude/projects').glob('*/'+u+'.jsonl'));info=w.claude_tail(str(f))
   else:
    f=H/'.gemini/antigravity-cli/brain'/u/'.system_generated/logs/transcript.jsonl';info=w.agy_tail(str(f))
   if info.get('last_ts'):ts=stamp(info['last_ts'])
   raw=info.get('text','') or ''
   pb=w.progress_block(raw)
   msg=clean(w._pb_field(pb,'完成') if pb else raw)
   if pb:
    path=w._pb_field(pb,'产物') or ''
    if re.fullmatch(r'[C-Dc-d]:\\[^|｜\r\n]+',path) and Path(path).suffix.lower() in ('.md','.html','.pdf','.png','.jpg','.mp4','.webp') and Path(path).is_file():artifact=Path(path).as_uri()
   if re.match(r'(?i)^(you.ve hit your (usage )?limit|usage limit reached|quota exceeded|insufficient_quota)',raw.strip()):status='quota'
  except Exception:pass
  rows.append(dict(name=name,engine=st['type'],state=status,msg=msg,ts=ts,artifact=artifact))
 return dict(rows=rows,seen=state['last_run'])
def timeline():
 p=max(J.glob('一月与十二月投放对照_v*.html'),key=lambda p:tuple(map(int,re.findall(r'\d+',p.stem))))
 s=BeautifulSoup(read(p),'html.parser')
 rows=[]
 for b in s.select('article')[1].select('.g-bar'):
  m=re.match(r'(.+?)\s+(\d\d\.\d\d)\s*–\s*(\d\d\.\d\d)',b.get('title',''))
  if m:rows.append([m[1],'2027-'+m[2].replace('.','-'),'2027-'+m[3].replace('.','-'),'一月草案'])
 if not rows:raise ValueError()
 def table(q):return [[c.get_text(' ',strip=True) for c in tr.select('td')] for tr in s.select(q+' tr') if tr.select('td')]
 return dict(rows=rows,risks=table('#todoJan'),metrics=table('#metrics'),source=p.as_uri(),version=p.stem)
def christmas():
 p=max(X.glob('iGame主批提单清单_草稿_*.md'))
 rows=[]
 for line in read(p).splitlines():
  a=[i.strip() for i in line.split('|')]
  if len(a)<6:continue
  m=re.fullmatch(r'(\d\d-\d\d)~(\d\d-\d\d)',a[3])
  if m:rows.append([a[2],*[('2027-' if x.startswith('01') else '2026-')+x for x in m.groups()],'圣诞草稿 · '+a[4]])
 if not rows:raise ValueError()
 return dict(rows=rows,source=p.as_uri(),version=p.stem)
def daily():
 p=D/'X3圣诞日报_latest.html';s=BeautifulSoup(read(p),'html.parser')
 table=next(t for t in s.select('table') if '周起始' in t.text and 'ARPC' in t.text)
 rows=[[c.get_text(' ',strip=True) for c in r.select('td')] for r in table.select('tr') if r.select('td')]
 if not rows:raise ValueError()
 return dict(rows=rows[-4:],source=p.as_uri(),title=s.title.text.strip(),seen=stamp(p.stat().st_mtime))
def history():
 p=A/'X3_一月节日体验验证_20261214/持续性调整日均ARPC试算.md'
 return [l.split('|') for l in read(p).splitlines() if re.match(r'^[^|]+\|\d+\.',l)]
def collect():
 data=obj(B/'cache.json',{});errors=[]
 for k,fn in [('win',windows),('jan',timeline),('xmas',christmas),('daily',daily),('score',history)]:
  try:data[k]=fn()
  except Exception as e:errors.append(k+' '+type(e).__name__)
 plans={r[3].split(' · ')[0]+' / '+r[0]:r[1]+' ~ '+r[2] for k in ('jan','xmas') for r in data.get(k,{}).get('rows',[])}
 last=data.get('plans',plans)
 changes=[[stamp(time.time()),k,last.get(k,'新增'),plans.get(k,'来源已移除')] for k in sorted(set(last)|set(plans)) if last.get(k)!=plans.get(k)]
 data['changes']=(changes+data.get('changes',[]))[:60];data['plans']=plans
 data.update(errors=errors,now=stamp(time.time()),ai=obj(B/'ai.json',{}))
 try:
  import notify
  data['notice']=notify.update(data)
 except Exception as e:errors.append('钉钉 '+type(e).__name__)
 try:
  import personal
  data['mine']=personal.show()
 except Exception as e:errors.append('个人任务 '+type(e).__name__)
 dump(B/'cache.json',data)
 html=read(B/'view.htm').replace('/*DATA*/',json.dumps(data,ensure_ascii=False).replace('<',r'\u003c'))
 save(B/'项目看板.html',html)
 return data
if __name__=='__main__':
 d=collect()
 print(d['errors'],len(d.get('win',{}).get('rows',[])),len(d.get('jan',{}).get('rows',[])),len(d.get('xmas',{}).get('rows',[])))

