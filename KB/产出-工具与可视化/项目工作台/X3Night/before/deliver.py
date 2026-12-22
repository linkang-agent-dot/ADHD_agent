import sys,os,time,uuid,json,subprocess as sp,hashlib,re
from pathlib import Path
B=Path(__file__).resolve().parent;sys.path.insert(0,str(B.parent))
import self_preview as chk
from self_channel import confirmed
def send(path,dry):
 p=path.resolve(strict=True)
 if not ((p.parent.parent==B/'runs' and re.fullmatch(r'20\d\d-\d\d-\d\d',p.parent.name)) or (dry and p.parent==B/'preflight')):return '路径不符'
 if p.name not in ('初验.md','异常.md','修复.md','index.html'):return '非本轮报告'
 os.chdir(p.parent)
 receiver=chk.receiver_id();a=chk.query('auth','status')
 if not a.get('authenticated') or str(a.get('user_id'))!=receiver:return '本人账号未登录'
 users=chk.query('contact','user','search','--query',a['user_name'])['result']
 key=str(uuid.uuid5(uuid.NAMESPACE_URL,'X3-Night/'+str(p)))
 payload=['--msg-type','file','--file','./index.html'] if p.suffix=='.html' else ['--text',p.read_text(encoding='utf-8-sig')]
 args=['chat','+messages-send','--as','user','--user',receiver,*payload,'--idempotency-key',key]
 pre=chk.query(*args,'--dry-run')
 if not chk.validate(receiver,a,users,pre):return '本人路由校验失败'
 if dry:return '预检通过'
 r=chk.query(*args,'--yes')
 task=(r.get('sendReceipt') or {}).get('openTaskId')
 if not task or not r.get('ok') or not r.get('result',{}).get('success'):return '未获发送回执'
 for delay in (2,4,6):
  time.sleep(delay)
  if confirmed(chk.query('chat','message','query-send-status','--open-task-id',task)):return '已确认发送'
 return '已受理，发送状态未确认'
if __name__=='__main__':
 dry='--dry-run' in sys.argv
 try:status=send(Path(sys.argv[1]),dry)
 except Exception as e:status='发送异常 '+type(e).__name__
 print(status);sys.exit(0 if status==('预检通过' if dry else '已确认发送') else 1)
