import sys,os,time,uuid,json,subprocess as sp,hashlib,re
from pathlib import Path
B=Path(__file__).resolve().parent;sys.path.insert(0,str(B.parent))
import self_preview as chk
from self_channel import confirmed
def send(path,dry):
 p=path.resolve(strict=True)
 if not ((p.parent.parent==B/'runs' and re.fullmatch(r'20\d\d-\d\d-\d\d',p.parent.name)) or (dry and p.parent==B/'preflight')):return '路径不符'
 if p.name not in ('初验.md','异常.md','预检.md','修复.md','index.html'):return '非本轮报告'
 os.chdir(p.parent)
 receiver=chk.receiver_id();a=chk.query('auth','status')
 if not a.get('authenticated') or str(a.get('user_id'))!=receiver:return '本人账号未登录'
 users=chk.query('contact','user','search','--query',a['user_name'])['result']
 key=str(uuid.uuid5(uuid.NAMESPACE_URL,'X3-Night/'+str(p)))
 payload=['--msg-type','file','--file','./index.html'] if p.suffix=='.html' else ['--text',p.read_text(encoding='utf-8-sig')]
 args=['chat','+messages-send','--as','user','--user',receiver,*payload,'--idempotency-key',key]
 pre=chk.query(*args,'--dry-run')
 if p.suffix=='.html':
  matches=[u.get('openDingTalkId') for u in users if str(u.get('userId'))==receiver]
  acts=pre.get('actions',[])
  if not (len(matches)==1 and matches[0] and pre.get('executed') is False and pre.get('dry_run') is True and pre.get('failedCount')==0 and len(acts)==2 and all(i.get('identity')=='user' for i in acts) and acts[0]['tool']=='init/commit_conversation_file_upload' and acts[1]['tool']=='send_personal_message' and acts[0]['target']=={'openDingTalkId':matches[0]} and acts[1]['target']=={'receiverOpenDingTalkId':matches[0]}):return '文件本人校验失败'
 elif not chk.validate(receiver,a,users,pre):return '本人路由校验失败'
 if dry:return '预检通过'
 r=chk.query(*args,'--yes')
 task=(r.get('sendReceipt') or {}).get('openTaskId')
 if not task or not r.get('ok') or not r.get('result',{}).get('success'):return '未获发送回执'
 for delay in (2,4,6):
  time.sleep(delay)
  if confirmed(chk.query('chat','message','query-send-status','--open-task-id',task)):return '已确认发送'
 return '已受理，发送状态未确认'
WEBHOOK=r'C:\ADHD_agent\KB\方法论\tools\webhook_channel.py'
def send_webhook(path,dry):
 """12-21 本人同意改走「AI通知」群机器人：原来的「自己发给自己」在计划任务里每晚报发送异常，而且发出去也没有推送提醒。
 群机器人不能发文件，周报告（index.html）改成发一条带本机路径的提醒，报告在本机打开。"""
 p=path.resolve(strict=True)
 if not ((p.parent.parent==B/'runs' and re.fullmatch(r'20\d\d-\d\d-\d\d',p.parent.name)) or (dry and p.parent==B/'preflight')):return '路径不符'
 if p.name not in ('初验.md','异常.md','预检.md','修复.md','index.html'):return '非本轮报告'
 if p.suffix=='.html':
  md=p.parent/'周验收提醒.md'
  md.write_text('X3 '+p.parent.name+' 周五整包 R0 报告已生成\n\n在本机打开：'+str(p)+'\n\n按问题编号反馈修改、保留或暂缓，未确认不改。',encoding='utf8');p=md
 r=sp.run([sys.executable,WEBHOOK,str(p),'--title','X3 夜间验收']+(['--dry-run'] if dry else []),capture_output=True,timeout=40,creationflags=0x08000000)
 if r.returncode!=0:return '群机器人发送失败'
 return '预检通过' if dry else '已确认发送'
if __name__=='__main__':
 dry='--dry-run' in sys.argv
 try:status=send_webhook(Path(sys.argv[1]),dry)
 except Exception as e:status='发送异常 '+type(e).__name__
 print(status);sys.exit(0 if status==('预检通过' if dry else '已确认发送') else 1)
