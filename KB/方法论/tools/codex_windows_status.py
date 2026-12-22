r"""列出最近的 Codex 窗口：会话 UUID / 最后活动 / 是否在跑 / 首条与最近一条用户消息 / AI 最近一句。
用法: python codex_windows_status.py [--hours 24] [--id <UUID前缀>]
判"在跑"= jsonl 3 分钟内有写入。给 leader 窗口派活/收反馈用。"""
import json,glob,os,sys,time,argparse
sys.stdout.reconfigure(encoding='utf-8')
ap=argparse.ArgumentParser();ap.add_argument('--hours',type=float,default=24);ap.add_argument('--id',default='')
a=ap.parse_args();now=time.time()
fs=[f for f in glob.glob(os.path.expanduser('~/.codex/sessions/*/*/*/*.jsonl')) if now-os.path.getmtime(f)<a.hours*3600 and a.id in f]
for f in sorted(fs,key=os.path.getmtime,reverse=True):
    us=[];last_a=''
    with open(f,encoding='utf-8',errors='replace') as fh:
        for line in fh:
            if '"response_item"' not in line:continue
            try:p=json.loads(line)['payload']
            except:continue
            if p.get('type')!='message':continue
            t=''.join(c.get('text','') for c in p.get('content',[]) if isinstance(c,dict)).replace('\n',' ')
            if p.get('role')=='user' and not t.startswith('<') and 'AGENTS.md' not in t[:200]:us.append(t)
            elif p.get('role')=='assistant' and t:last_a=t
    if not us and not a.id:continue
    age=(now-os.path.getmtime(f))/60;uuid=os.path.basename(f)[-42:-6]
    print(f"\n{uuid}  {'🟢在跑' if age<3 else f'⚪{age:.0f}分钟前'}  用户消息{len(us)}条")
    if us:print('  首条:',us[0][:90]);print('  最近:',us[-1][:90])
    print('  AI:',last_a[:160])
