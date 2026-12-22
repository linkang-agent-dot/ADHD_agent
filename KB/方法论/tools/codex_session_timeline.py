import json,sys,collections,re
f=sys.argv[1]
turns=[];cur=None
def new(ts,txt):
    global cur
    cur={'ts':ts,'u':txt,'calls':0,'tools':collections.Counter(),'err':0,'cmds':[],'final':'','imgs':0,'outbytes':0}
    turns.append(cur)
new('start','(init)')
with open(f,encoding='utf-8',errors='replace') as fh:
    for line in fh:
        try:d=json.loads(line)
        except:continue
        ts=d.get('timestamp','')[5:19];p=d.get('payload',{})
        if d.get('type')!='response_item':continue
        t=p.get('type')
        if t=='message' and p.get('role')=='user':
            txt=''.join(c.get('text','') for c in p.get('content',[]) if isinstance(c,dict))
            imgs=sum(1 for c in p.get('content',[]) if isinstance(c,dict) and c.get('type')=='input_image')
            if txt.startswith('<') or 'AGENTS.md' in txt[:200]:
                cur['imgs']+=imgs;continue
            new(ts,txt[:300].replace('\n',' '))
        elif t=='message' and p.get('role')=='assistant':
            cur['final']=''.join(c.get('text','') for c in p.get('content',[]) if isinstance(c,dict))[:400].replace('\n',' ')
        elif t in('function_call','custom_tool_call','local_shell_call'):
            cur['calls']+=1;n=p.get('name','?');cur['tools'][n]+=1
            a=p.get('arguments') or p.get('input') or ''
            try:
                aj=json.loads(a);a=aj.get('command') or aj.get('cmd') or a
                if isinstance(a,list):a=' '.join(a)
            except:pass
            cur['cmds'].append((ts,str(a)[:160].replace('\n',' ')))
        elif t in('function_call_output','custom_tool_call_output'):
            o=p.get('output','');o=o if isinstance(o,str) else json.dumps(o)
            cur['outbytes']+=len(o)
            if re.search(r'exit code: [1-9]|Exit code: [1-9]|"exit_code":\s*[1-9]|Traceback|error|Error',o[:3000]):cur['err']+=1
for i,t in enumerate(turns):
    print(f"\n### T{i} {t['ts']} calls={t['calls']} err~{t['err']} out={t['outbytes']//1024}KB imgs={t['imgs']} {dict(t['tools'].most_common(4))}")
    print('U:',t['u'])
    if '-v' in sys.argv:
        for c in t['cmds'][:int(sys.argv[-1]) if sys.argv[-1].isdigit() else 8]:print('   ',c[0][6:],c[1])
    print('A:',t['final'][:300])
