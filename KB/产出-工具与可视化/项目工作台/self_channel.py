"""仅用于项目看板和窗口监控的本人单聊。"""
import argparse,sys,time,uuid,re,subprocess
from pathlib import Path
import self_preview as sp

B=Path(__file__).resolve().parent
WATCH=B.parents[1]/'_自动流水'/'window_idle_watch'
def allowed(p,dry):
 return (p==B/'钉钉待发.md' or (dry and p==B/'钉钉预览.md') or
         p==WATCH/'last_message.md' or (p.parent==WATCH/'hook_queue' and p.suffix=='.md' and not p.name.endswith('.dryrun.md')))

def confirmed(v):
 if not isinstance(v,dict) or v.get('success') is False or v.get('ok') is False:return False
 return bool(v.get('openMessageId') and v.get('openConversationId')) or confirmed(v.get('result'))

def send(p,dry,prefix):
 if not allowed(p,dry):return '来源未授权'
 text=re.sub(r'(?m)^#+\s*','',p.read_text(encoding='utf-8-sig')).replace('**','').strip()
 if not text:return '空内容'
 if prefix:text=prefix+'\n'+text
 receiver=sp.receiver_id()
 a=sp.query('auth','status')
 if not a.get('authenticated') or str(a.get('user_id'))!=receiver:return '登录账号不匹配'
 users=sp.query('contact','user','search','--query',a['user_name'])['result']
 key=str(uuid.uuid5(uuid.NAMESPACE_URL,str(p)+'/'+time.strftime('%Y%m%d')+'/'+text))
 args=['chat','+messages-send','--as','user','--user',receiver,'--text',text,'--idempotency-key',key]
 if not sp.validate(receiver,a,users,sp.query(*args,'--dry-run')):return '本人校验失败'
 if dry:return '预检通过'
 v=sp.query(*args,'--yes')
 task=(v.get('sendReceipt') or {}).get('openTaskId')
 if v.get('ok') is not True or v.get('result',{}).get('success') is not True or not task:return '未获受理回执'
 for delay in (1,2,3):
  time.sleep(delay)
  if confirmed(sp.query('chat','message','query-send-status','--open-task-id',task)):return '已确认发送'
 return '已受理，发送状态未确认'

if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('md',type=Path)
 ap.add_argument('--title')
 ap.add_argument('--prefix',default='')
 ap.add_argument('--dry-run',action='store_true')
 a=ap.parse_args()
 try:status=send(a.md.resolve(),a.dry_run,a.prefix)
 except subprocess.TimeoutExpired:status='timeout'
 except Exception as e:status='本人单聊调用失败 '+type(e).__name__
 sys.stdout.buffer.write((status+'\n').encode('utf8'))
 sys.exit(0 if status==('预检通过' if a.dry_run else '已确认发送') else 1)
