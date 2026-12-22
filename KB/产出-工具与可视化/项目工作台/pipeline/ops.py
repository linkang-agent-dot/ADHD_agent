"""资源监控 bot 的取数：共享 Unity 的占用与排队、三个盘的余量。只读。用法：python ops.py <输出目录>"""
import sys,json,shutil,subprocess,datetime as dt,re
from pathlib import Path
B=Path(__file__).resolve().parent.parent;T=Path(r'C:\ADHD_agent\KB\方法论\tools');out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
def obj(p,d=None):
 try:return json.loads(Path(p).read_text(encoding='utf-8-sig'))
 except Exception:return d
def run(args,t=120):
 try:return subprocess.run([sys.executable,'-X','utf8']+args,capture_output=True,timeout=t,cwd=str(T),creationflags=0x08000000).stdout.decode('utf8','replace')
 except Exception as e:return '取数失败 '+type(e).__name__
lease=run(['x3_unity_lease.py','status']);m=re.search(r'RESULT: (\{.*\})',lease)
q=obj(r'C:\ADHD_agent\KB\方法论\多模型协同\agent_queue_state.json',{}) or {}
c=obj(B/'pipeline/pipeline.json',{}) or {};by={s['id']:s for s in c.get('stages',[])};st=obj(B/'pipeline/state.json',{}) or {}
cases={x['id']:x for x in st.get('cases',[])}
need=[dict(task=t['id'],case=cases.get(t['case'],{}).get('title'),due=cases.get(t['case'],{}).get('due'),stage=by.get(t['stage'],{}).get('name'),status=t['status'],since=t.get('updated')) for t in st.get('tasks',[]) if t['status'] in ('queued','running') and 'unity' in by.get(t['stage'],{}).get('locks',[])]
disks={}
for d in 'CDE':
 try:u=shutil.disk_usage(d+':/');disks[d]=dict(free_gib=round(u.free/2**30,1),total_gib=round(u.total/2**30))
 except OSError:pass
facts=dict(at=dt.datetime.now().isoformat(sep=' ',timespec='seconds'),
 unity=dict(status_text=lease[-2500:],result=json.loads(m.group(1)) if m else None,queue_active=q.get('active'),queue_waiting=q.get('queues'),queue_updated=q.get('updated_at'),pipeline_need=need),
 windows=[dict(name=w.get('name'),engine=w.get('engine'),state=w.get('state'),ts=w.get('ts')) for w in ((obj(B/'cache.json',{}) or {}).get('win',{}).get('rows',[]))],
 disks=disks,disk_policy=(obj(T/'disk_space_guard_policy.json',{}) or {}).get('drives'),
 repo_maint=(lambda L:[json.loads(x) for x in L.read_text(encoding='utf8').splitlines()[-3:]] if L.exists() else [])(Path(r'C:\ADHD_agent\KB\_自动流水\磁盘清理\主仓整理\log.jsonl')),
 disk_reports=dict(统一入口=r'C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口\scan_latest.md',自动三盘=r'C:\ADHD_agent\KB\_自动流水\磁盘清理\自动三盘'))
(out/'facts.json').write_text(json.dumps(facts,ensure_ascii=False,indent=1),encoding='utf8')
print('unity owner',(facts['unity']['result'] or {}).get('owner'),'disks',{k:v['free_gib'] for k,v in disks.items()},'need',len(need))
