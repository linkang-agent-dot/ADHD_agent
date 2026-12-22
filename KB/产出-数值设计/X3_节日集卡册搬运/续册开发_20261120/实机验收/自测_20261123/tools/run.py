"""Run a C# snippet in the shared Editor (owner must be this session). usage: run.py <file.cs|-c code> <name>"""
import json,sys,urllib.request
from pathlib import Path
ROOT=Path(r'D:\X3PrestigeMerge_Handbook_20261120\selftest-1123');SRC=Path(r'D:\X3PrestigeMerge_Handbook_20261120\ready-runtime-2010')
OWNER=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030\共享Unity_20261102.json')
assert json.loads(OWNER.read_text(encoding='utf-8-sig'))['current_owner'].startswith('Claude主会话 11-23'),'owner'
import os
UID=os.environ.get('QA_UID','32847')
if sys.argv[1]=='-c': code=sys.argv[2];name=sys.argv[3]
else:
    p=Path(sys.argv[1]); p=p if p.exists() else SRC/p; code=p.read_text(encoding='utf-8');name=sys.argv[2] if len(sys.argv)>2 else p.stem
code=code.replace('32819',UID)
payload={'type':'MCPForUnity.Editor.Tools.ExecuteCode','member':'HandleCommand','kind':'call','args':[{'action':'execute','code':code,'safety_checks':False}]}
r=json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:21891/invoke',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'}),timeout=90))
(ROOT/(name+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
res=r.get('result',{});print(res.get('data',{}).get('result') if res.get('success') else json.dumps(r,ensure_ascii=False)[:1500])
