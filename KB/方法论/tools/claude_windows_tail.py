# 看各 Claude 窗口最近说了什么（leader 盘窗口用）。用法: python -X utf8 claude_windows_tail.py linkang-00,linkang-d8 [每窗条数=6]
# 按 ~/.claude/sessions/*.json 的 name 找 sessionId，再读 projects/*/<sid>.jsonl；时间为 UTC(Z)。
import json,glob,os,sys
names=sys.argv[1].split(',')
N=int(sys.argv[2]) if len(sys.argv)>2 else 6
sess={}
for f in glob.glob(os.path.expanduser('~/.claude/sessions/*.json')):
    try:d=json.load(open(f,encoding='utf-8'))
    except:continue
    sess[d.get('name')]=d
for n in names:
    d=sess.get(n)
    if not d: print('##',n,'无会话文件');continue
    sid=d['sessionId']; fs=glob.glob(os.path.expanduser(f'~/.claude/projects/*/{sid}.jsonl'))
    if not fs: print('##',n,'无transcript');continue
    msgs=[]
    for line in open(fs[0],encoding='utf-8',errors='replace'):
        try:o=json.loads(line)
        except:continue
        t=o.get('type')
        if t not in('user','assistant'):continue
        c=o.get('message',{}).get('content')
        if isinstance(c,str):txt=c
        else:txt=' '.join(x.get('text','') for x in (c or []) if isinstance(x,dict) and x.get('type')=='text')
        txt=txt.strip()
        if not txt or txt.startswith('<system-reminder') or 'task-notification' in txt[:200]:continue
        msgs.append((o.get('timestamp','')[11:16],t,txt))
    print('\n##',n,d.get('status'),'共',len(msgs),'条')
    for ts,t,txt in msgs[-N:]:
        print(f' [{ts}Z {"U" if t=="user" else "A"}]',txt[:600].replace('\n',' '))
