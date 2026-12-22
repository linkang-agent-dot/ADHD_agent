# 按天×窗口统计 Claude Code token（含子代理），输入等价=input+5*output+1.25*cache_creation+0.1*cache_read；names 映射按需改。11-11 leader 7f 用于复盘 leader 模式 token 超预期。
import json,glob,os,sys
from collections import defaultdict
from datetime import datetime,timezone,timedelta
root=os.path.expanduser('~/.claude/projects/C--Users-linkang')
names={'67c73b01':'7f(leader-me)','b8550c9f':'c3(leader-old)','2e17a574':'e8','384c8d7b':'ed','c054217e':'eb','f2a6ebc0':'3c','dd75f3dd':'64','b9ccb664':'0d','b8e69b35':'1f','883fea42':'53'}
tz=timezone(timedelta(hours=8))
day=defaultdict(lambda:defaultdict(lambda:[0,0,0,0,0]))  # in,out,cc,cr,turns
for f in glob.glob(root+'/*.jsonl')+glob.glob(root+'/*/subagents/*.jsonl'):
    sid=os.path.basename(f)[:8]
    if os.path.getmtime(f)<datetime(2026,11,6,tzinfo=tz).timestamp(): continue
    seen=set()
    for l in open(f,encoding='utf-8',errors='ignore'):
        try:d=json.loads(l)
        except:continue
        if d.get('type')!='assistant':continue
        m=d.get('message',{}); u=m.get('usage');
        if not u: continue
        mid=m.get('id')
        if mid in seen: continue
        seen.add(mid)
        ts=d.get('timestamp','')
        try:t=datetime.fromisoformat(ts.replace('Z','+00:00')).astimezone(tz)
        except:continue
        if t<datetime(2026,11,6,tzinfo=tz):continue
        k=t.strftime('%m-%d')
        who=names.get(sid, 'sub/'+sid if 'subagents' in f else 'other/'+sid)
        r=day[k][who]
        r[0]+=u.get('input_tokens',0);r[1]+=u.get('output_tokens',0);r[2]+=u.get('cache_creation_input_tokens',0);r[3]+=u.get('cache_read_input_tokens',0);r[4]+=1
def eff(r): return r[0]+r[1]*5+r[2]*1.25+r[3]*0.1   # input-equivalent weight
for k in sorted(day):
    tot=sum(eff(r) for r in day[k].values())
    print(f"== {k} total(input-equiv) {tot/1e6:.1f}M")
    for who,r in sorted(day[k].items(),key=lambda x:-eff(x[1]))[:10]:
        print(f"  {who:18s} eq={eff(r)/1e6:6.1f}M  out={r[1]/1e3:7.0f}k cc={r[2]/1e6:5.1f}M cr={r[3]/1e6:7.1f}M turns={r[4]}")
