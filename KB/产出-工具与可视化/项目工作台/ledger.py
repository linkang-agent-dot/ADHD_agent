"""任务按来源和依据编号。状态变更保留历史，日期以来源为准。"""
import datetime as dt, hashlib,re
CLOSED={'已定','已完成','暂缓','已取消','已替代'}
def code(s):return hashlib.sha256(s.encode()).hexdigest()[:10].upper()
def norm(s):return re.sub(r'[\W_]+','',s).lower()
def expired(date):
 try:return (dt.date.today()-dt.date.fromisoformat(date)).days>=3
 except (ValueError,TypeError):return True
def split(rows):
 live=[];archive=[]
 for t in rows:
  a=t.copy()
  reason=a.get('reason','')
  if a['status'] in CLOSED:reason=a['status']
  elif expired(a['date']):reason=reason or '超过 3 天'
  if reason:
   a['reason']=reason
   if a['status'] not in CLOSED:a['status']='待核实'
   archive.append(a)
  else:live.append(a)
 return dict(items=sorted(live,key=lambda r:r['date'],reverse=True),archive=sorted(archive,key=lambda r:r['date'],reverse=True))
def match(rows,a):
 possible=[r for r in rows if r['id']==a['id']]
 for field in ('evidence','action'):
  eq=[r for r in possible if norm(r[field])==norm(a[field])]
  if len(eq)==1:return eq[0]
 return None
def merge(rows,a,prior='',reopen=False):
 r=next((x for x in rows if prior and x['uid']==prior and x['id']==a['id']),None) or match(rows,a)
 if r is None:
  a=dict(a,uid=code(a['id']+'|'+norm(a['evidence'])+'|'+norm(a['action'])),history=[])
  rows.append(a);return a
 if r['status'] in CLOSED and not (reopen and a.get('ts',a['date'])>r.get('ts',r['date'])):return r
 if r.get('ts',r['date'])>a.get('ts',a['date']):return r
 if r['id'].startswith('K') and r.get('base')==a.get('base'):return r
 if r['status']!=a['status'] or a['evidence']!=r['evidence']:
  r['history'].append([r['date'],r['status'],r['action'],r['evidence']])
 r.update(a);r.pop('reason',None);return r
def resolve(rows,decisions,src):
 for z in decisions:
  if not isinstance(z,dict) or z.get('status') not in CLOSED:continue
  r=next((a for a in rows if a['uid']==z.get('uid')),None)
  if not r or r['status'] in CLOSED:continue
  quote=z.get('quote','')
  if not isinstance(quote,str) or len(quote)<2 or len(quote)>100:continue
  source=src.get(z.get('id'),{})
  for t,line in reversed(source.get('lines',[])):
   if not t.endswith('本人') or quote not in line or t[:16]<=r.get('ts',r['date']):continue
   if z.get('id')!=r['id'] and len(quote)<8:continue
   r['history'].append([r['date'],r['status'],r['action'],r['evidence']])
   r.update(status=z['status'],date=t[:10],ts=t[:16],progress='本人回复 · '+quote,evidence=quote,decisionSource=source.get('name',''))
   break

