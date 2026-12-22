"""每日自动化日志审查的取数：把本机各条自动化昨晚到今早的运行结果收成一份事实表，交给审查 agent 读。只读，不改任何东西。
用法：python autolog.py <输出目录>"""
import sys,json,csv,io,subprocess,datetime as dt
from pathlib import Path
B=Path(__file__).resolve().parent.parent;out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
def obj(p,d=None):
 try:return json.loads(Path(p).read_text(encoding='utf-8-sig'))
 except Exception:return d
def tasks():
 raw=subprocess.run(['schtasks.exe','/Query','/FO','CSV','/V'],capture_output=True,creationflags=0x08000000).stdout
 for enc in ('utf-8','gbk'):
  try:text=raw.decode(enc);break
  except UnicodeDecodeError:text=raw.decode('gbk','replace')
 rows=[];seen=set()
 for r in csv.reader(io.StringIO(text)):
  if len(r)<9 or r[1] in seen or r[1] in ('任务名','TaskName') or '\\Microsoft' in r[1] or r[1].count('\\')>1 and 'Claude' not in r[1]:continue
  seen.add(r[1]);name=r[1].lstrip('\\')
  if not any(k in name for k in ('Claude','Codex','X3','ProjectBoard','Gamelab','WC-')):continue
  code=r[6].strip();state=r[3].strip()
  kind='停用' if '禁用' in state or 'Disabled' in state else '运行中' if code=='267009' else '从未运行' if code=='267011' else '正常' if code=='0' else '异常'
  rows.append(dict(name=name,state=state,last=r[5].strip(),code=code,next=r[2].strip(),kind=kind,cmd=r[8][:160]))
 return rows
ts=tasks();N=B/'X3Night'
night=obj(N/'latest.json',{}) or {}
facts=dict(at=dt.datetime.now().isoformat(sep=' ',timespec='seconds'),
 tasks=dict(异常=[t for t in ts if t['kind']=='异常'],正常=len([t for t in ts if t['kind']=='正常']),运行中=[t['name'] for t in ts if t['kind']=='运行中'],从未运行=[t['name'] for t in ts if t['kind']=='从未运行'],停用=len([t for t in ts if t['kind']=='停用'])),
 x3night=dict(day=night.get('day'),sha=night.get('sha'),weekly=night.get('weekly'),rows=night.get('rows'),delivery=night.get('delivery'),scheduler={p.stem:obj(p) for p in (N/'scheduler').glob('*.json')},probe=obj(N/'preflight/probe.json'),run_dir=str(N/'runs'/str(night.get('day')))),
 board=dict(errors=(obj(B/'cache.json',{}) or {}).get('errors'),ai=(lambda a:dict(model=a.get('model'),failures=a.get('failures'),at=a.get('at')))(obj(B/'ai.json',{}) or {}),notice=(lambda n:dict(failure=n.get('failure'),pending=n.get('pending'),log=(n.get('log') or [])[:5]))(obj(B/'notifications.json',{}) or {})),
 pipeline=(lambda s:dict(auto=s.get('auto'),failed=[t['id']+' '+t['stage'] for t in s.get('tasks',[]) if t['status']=='failed'],waiting=[t['id']+' '+t['stage']+' '+t['status'] for t in s.get('tasks',[]) if t['status'] in ('gate','ask')]))(obj(B/'pipeline/state.json',{}) or {}))
(out/'facts.json').write_text(json.dumps(facts,ensure_ascii=False,indent=1),encoding='utf8')
print(len(ts),'tasks',len(facts['tasks']['异常']),'abnormal')
