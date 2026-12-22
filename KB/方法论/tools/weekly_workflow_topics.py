# 列出最近7天 Claude 会话首/末条用户话(CL)；用法: python weekly_workflow_topics.py <输出txt>
# 用途: 每周按模块给工作流分类(见 KB/方法论/多模型协同/README_落地方案.md)。Codex 会话首条指令另见同目录 codex_session_*.py；本人提交: git -C C:/x3-project log --all --since=<日期> --author=linkang --no-merges
import json,glob,os,time,re,io,sys
cut=time.time()-7*86400
def clean(t):
    t=re.sub(r'<[^>]+>.*?</[^>]+>','',t,flags=re.S); t=re.sub(r'\s+',' ',t).strip(); return t
out=[]
for f in glob.glob(r'C:\Users\linkang\.claude\projects\C--Users-linkang\*.jsonl'):
    if os.path.getmtime(f)<cut: continue
    msgs=[]
    for l in io.open(f,encoding='utf-8',errors='ignore'):
        try:d=json.loads(l)
        except:continue
        if d.get('type')!='user' or d.get('isMeta'):continue
        c=d.get('message',{}).get('content')
        if isinstance(c,list): c=' '.join(x.get('text','') for x in c if isinstance(x,dict) and x.get('type')=='text')
        if not isinstance(c,str):continue
        t=clean(c)
        if len(t)<4 or t.startswith('Stop hook') or 'Caveat' in t: continue
        msgs.append(t[:160])
    if msgs: out.append(('CL',time.strftime('%m-%d',time.localtime(os.path.getmtime(f))),len(msgs),msgs[0],msgs[-1] if len(msgs)>1 else ''))
for f in glob.glob(r'C:\Users\linkang\.codex\sessions\**\*.jsonl',recursive=True):
    if os.path.getmtime(f)<cut: continue
    msgs=[]
    for l in io.open(f,encoding='utf-8',errors='ignore'):
        try:d=json.loads(l)
        except:continue
        p=d.get('payload',{})
        if d.get('type')=='event_msg' and p.get('type')=='user_message':
            t=clean(p.get('message','') or '')
            if len(t)>=4: msgs.append(t[:160])
    if msgs: out.append(('CX',time.strftime('%m-%d',time.localtime(os.path.getmtime(f))),len(msgs),msgs[0],msgs[-1] if len(msgs)>1 else ''))
out.sort(key=lambda x:x[1])
with io.open(sys.argv[1],'w',encoding='utf-8') as w:
    for o in out: w.write(' | '.join(map(str,o))+'\n')
print(len(out))
