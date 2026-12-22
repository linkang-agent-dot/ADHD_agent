"""本人单聊路由预检。仅调用只读命令和 --dry-run，不发送消息。"""
from pathlib import Path
import json,subprocess,ast
exe=Path.home()/'bin/dws.exe'
def query(*args):
 r=subprocess.run([str(exe),*args,'--format','json'],capture_output=True,timeout=20,creationflags=subprocess.CREATE_NO_WINDOW)
 if r.returncode:raise ValueError('钉钉预检未通过')
 return json.loads(r.stdout)
def validate(receiver,auth,users,preview):
 if not receiver or not auth.get('authenticated') or str(auth.get('user_id'))!=receiver:return False
 match=[u for u in users if str(u.get('userId'))==receiver]
 if len(match)!=1 or not match[0].get('openDingTalkId'):return False
 actions=preview.get('actions',[])
 return (preview.get('dry_run') is True and preview.get('executed') is False and preview.get('failedCount')==0
     and len(actions)==1 and actions[0].get('identity')=='user'
     and actions[0]['arguments'].get('receiverOpenDingTalkId')==match[0]['openDingTalkId'])
def receiver_id():
 report=Path(__file__).resolve().parents[2]/'方法论/tools/x3_dingtalk_report.py'
 tree=ast.parse(report.read_text(encoding='utf-8-sig'))
 return next(x.value.value for n in ast.walk(tree) if isinstance(n,ast.Call) and n.args and getattr(n.args[0],'value','')=='--users' for x in n.keywords if x.arg=='default')
if __name__=='__main__':
 receiver=receiver_id()
 a=query('auth','status')
 users=query('contact','user','search','--query',a['user_name'])['result']
 d=query('chat','+messages-send','--as','user','--user',receiver,'--text','项目看板通知预览','--dry-run')
 print('本人路由匹配',validate(receiver,a,users,d),'其他收件人拦截',not validate(receiver+',other',a,users,d),'实际发送',d['executed'])
