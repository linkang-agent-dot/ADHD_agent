from dingfind import *
from concurrent.futures import ThreadPoolExecutor
def video():
 v=run('chat','+search-msg','--sender','孙明昊','--query','小额棒球抽奖','--start','2026-11-11T17:36:00+08:00','--end','2026-11-11T17:41:00+08:00','--limit','10','--download-resources','--output-dir','minghao')
 print('download',v.get('count'),v.get('failures') and list(v['failures'][0]),list(v.get('messages',[{}])[0]) if v.get('messages') else 'none')
def around():
 v=find('--query','棒球','--sender','孙明昊')
 m=next(x for x in v['messages'] if 'mp4' in x['text'])
 c=m['conversationId']
 print('conversation',c[:3])
 v=run('chat','message','list','--group',c,'--time','2026-11-11 17:46:00','--limit','30','--descending','true')
 print('around',list(v))
 for z in v.get('messages',[]):
  t=z.get('text','')
  if z.get('sender')=='孙明昊' or z.get('senderId')==m['senderId'] or re.search(r'棒球|全垒|登月|demo\.',t):
   print(z.get('time'),re.sub(r'(?:https?|dingtalk)://\S+|fileId:.*','',t)[:70],[x.split('?')[0][:110] for x in re.findall('https?://[^\\s<>]+',t)][:3])
def drive():
 for q in ['全垒打','一棒登月','小额棒球']:
  v=run('drive','+search','--query',q,'--limit','10')
  print(q,str(shape(v))[:300])
with ThreadPoolExecutor(3) as ex:list(ex.map(lambda f:f(),[video,around,drive]))
