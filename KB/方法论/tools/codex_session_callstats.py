import json,sys,re,collections
f=sys.argv[1];ti=0;pend={};stats=collections.Counter();durs=collections.defaultdict(float);ex=[]
from datetime import datetime
def t(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
with open(f,encoding='utf-8',errors='replace') as fh:
    for line in fh:
        try:d=json.loads(line)
        except:continue
        if d.get('type')!='response_item':continue
        p=d.get('payload',{});ty=p.get('type')
        if ty=='message' and p.get('role')=='user':
            txt=''.join(c.get('text','') for c in p.get('content',[]) if isinstance(c,dict))
            if not(txt.startswith('<') or 'AGENTS.md' in txt[:200]):ti+=1
        if ti<2:continue
        if ty in('function_call','custom_tool_call'):
            a=str(p.get('arguments') or p.get('input') or '')
            if 'sys.path.insert' in a:k='inline-py-bridge'
            elif 'view_image' in a:k='view_image'
            elif 'apply_patch' in a:k='apply_patch'
            elif re.search(r'\brg\b|Get-Content|git grep',a):k='read/search'
            elif 'git ' in a:k='git'
            elif 'sleep' in a.lower() or 'Start-Sleep' in a or p.get('name') in('sleep','wait'):k='sleep/wait'
            elif 'ffmpeg' in a:k='ffmpeg'
            else:k='other'
            pend[p.get('call_id')]=(k,t(d['timestamp']),a)
        elif ty in('function_call_output','custom_tool_call_output'):
            c=pend.pop(p.get('call_id'),None)
            if not c:continue
            stats[c[0]]+=1;durs[c[0]]+=(t(d['timestamp'])-c[1]).total_seconds()
            if c[0]=='inline-py-bridge' and len(ex)<3:ex.append(c[2][:1500])
for k,v in stats.most_common():print(f"{k:18} n={v:4} total={durs[k]/60:6.1f}min")
for e in ex:print('----\n',e[:1500])
