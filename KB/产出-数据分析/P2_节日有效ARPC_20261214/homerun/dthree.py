from dingfind import *
from concurrent.futures import ThreadPoolExecutor
import urllib.parse
def around():
 v=find('--query','棒球','--sender','孙明昊')
 m=next(x for x in v['messages'] if 'mp4' in x['text'])
 c=m['conversationId']
 print('conversation',c[:3])
 v=run('chat','message','list','--group',c,'--time','2026-11-11 17:46:00','--limit','30','--direction','older')
 print('around',list(v))
 for z in v.get('messages',[]):
  t=z.get('text','')
  if z.get('sender')=='孙明昊' or z.get('senderId')==m['senderId'] or re.search(r'棒球|全垒|登月|demo\.',t):
   if 'demo.tap4fun' in t:
    url=re.search(r'https://demo.tap4fun.com/[^\s\]<>"]+',t)[0];print(urllib.parse.unquote(url.split('?')[0])[:170])
    P('minghao-demo.url').write_text('[InternetShortcut]\nURL='+url.split('?')[0]+'\n',encoding='utf8')
   if '小额棒球抽奖.mp4' in t:
    print(shape(z))
    ref=re.search('fileId: (\\w+)',t)[1]
    r=run('chat','+messages-resource-download','--type','fileId','--resource-id',ref,'--message-id',z['messageId'],'--open-conversation-id',c,'--output','minghao/')
    print(str(shape(r))[:320])
around()
