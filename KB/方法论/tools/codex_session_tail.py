r"""看某个 Codex 窗口最近 N 条对话。用法: python codex_session_tail.py <UUID前缀> <N>"""
import json,sys,os,glob
sys.stdout.reconfigure(encoding='utf-8')
f=glob.glob(os.path.expanduser(f'~/.codex/sessions/*/*/*/*{sys.argv[1]}*.jsonl'))[0];n=int(sys.argv[2]) if len(sys.argv)>2 else 20
ms=[]
with open(f,encoding='utf-8',errors='replace') as fh:
    for line in fh:
        if '"response_item"' not in line:continue
        try:d=json.loads(line);p=d['payload']
        except:continue
        if p.get('type')!='message':continue
        t=''.join(c.get('text','') for c in p.get('content',[]) if isinstance(c,dict)).replace('\n',' ')
        if p.get('role')=='user' and (t.startswith('<') or 'AGENTS.md' in t[:200]):continue
        if t:ms.append((d['timestamp'][5:16],p['role'][0].upper(),t))
for m in ms[-n:]:print(m[0],m[1],m[2][:700]);print()
