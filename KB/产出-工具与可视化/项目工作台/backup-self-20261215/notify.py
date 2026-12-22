"""看板增量通知。既有窗口通知仍由原 watcher 发。"""
from board import *
FILE=B/'notifications.json'
def events(data,last,now):
 output=[]
 changes=[c for c in data.get('changes',[]) if c[0]>last.get('cursor',data['now'])]
 if changes:
  output.append(('排期变动',f'{len(changes)} 项计划有调整，'+clean(changes[0][1])[:32]+' → '+changes[0][3],'请核对上线时间轴及关联交付日期'))
 ai=data.get('ai',{})
 if ai.get('attempt',0)>last.get('attempt',ai.get('attempt',0)) and ai.get('failures'):
  fail=len(ai['failures'])>=3
  if not fail or not last.get('down'):
   output.append(('模型切换','三个摘要模型暂不可用，数据采集继续' if fail else '摘要已自动切至 '+ai['model'],'请检查模型额度或登录状态' if fail else '无需操作'))
 if last.get('down') and not ai.get('failures') and ai.get('model'):
  output.append(('摘要恢复','摘要已由 '+ai['model']+' 恢复生成','无需操作'))
 return output
def diagnosis(output):
 if '非应用创建者' in output:return '机器人权限不足（非应用创建者）'
 if '无权操作' in output or 'permission denied' in output.lower():return '发送权限不足'
 if '登录' in output or 'auth login' in output.lower():return '需检查钉钉登录'
 if 'timeout' in output.lower():return '请求超时'
 return '发送未确认'
def deliver(text,dry=False,report=None):
 p=B/('钉钉预览.md' if dry else '钉钉待发.md')
 save(p,text)
 cmd=[str(Path(sys.executable).with_name('python.exe')),w.DINGTALK,str(p),'--title','项目看板']+(['--dry-run'] if dry else [])
 try:
  res=subprocess.run(cmd,capture_output=True,timeout=55,creationflags=w.NO_WINDOW)
  ok=res.returncode==0
  reason='' if ok else diagnosis((res.stdout+res.stderr).decode('utf8','replace'))
 except subprocess.TimeoutExpired:ok=False;reason='请求超时'
 except OSError:ok=False;reason='本机发送程序未启动'
 if report is not None:report.update(failure=reason,checked=stamp(time.time()))
 return ok
def update(d):
 cfg={**w.DEFAULTS,**(obj(Path(w.CONFIG_FILE),{}) or {})}
 last=obj(FILE,{})
 quiet=w.in_quiet(cfg);ai=d.get('ai',{})
 q=last.get('pending',[])
 if 'failure' not in last and last.get('log') and last['log'][0][1]=='发送未确认':
  last['failure']='发送未确认'
  try:
   with (H/'.dws/logs/dws.log').open('rb') as f:
    f.seek(max(0,f.seek(0,2)-250000))
    for raw in f:
     event=w.jl(raw)
     if not isinstance(event,dict) or event.get('product')!='bot':continue
     when=w.parse_iso(event.get('time'))
     if when and abs(when-last.get('tried',0))<5 and '非应用创建者' in event.get('errorMsg',''):
      last['failure']='机器人权限不足（非应用创建者）'
  except Exception:pass
 for e in events(d,last,d['now']):
  q=[v for v in q if v[0]!=e[0] and not(e[0]=='摘要恢复' and v[0]=='模型切换')]
  q.append(e)
 now=time.time()
 last.update(cursor=d['now'],attempt=ai.get('attempt',0),down=len(ai.get('failures',[]))>=3,pending=q,quiet=quiet,hours=(str(cfg['quiet_start'])+' 时至次日 '+str(cfg['quiet_end'])+' 时') if cfg['quiet'] else '未启用')
 if q and not quiet and now-last.get('tried',0)>=600:
  msg='进度｜'+'，'.join(i[1] for i in q)+'  \n待办｜'+'，'.join(dict.fromkeys(i[2] for i in q))
  last['tried']=now;dump(FILE,last)
  ok=deliver(msg,report=last)
  last['log']=([[d['now'],'接口已受理' if ok else last.get('failure','发送未确认'),msg]]+last.get('log',[]))[:16]
  if ok:last['pending']=[]
 dump(FILE,last)
 return last
if __name__=='__main__':
 d=obj(B/'cache.json')
 print('dry-run',deliver('进度｜看板通知预览  \n待办｜无需操作',True))
 base=dict(cursor=d['now'],attempt=1)
 d.update(changes=[['2099-01-01','演示','旧','新']],ai=dict(attempt=2,model='Agy',failures=['Claude','Codex']))
 assert len(events(d,base,''))==2
 assert not events(d,dict(cursor='2099-01-01',attempt=2),'')
 print('dedup pass')
