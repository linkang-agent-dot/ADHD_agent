from pathlib import Path as P
import json,subprocess,re,sys
def run(*args):
 r=subprocess.run([str(P.home()/'bin/dws.exe'),*args,'--format','json'],capture_output=True,encoding='utf8',errors='replace')
 try:return json.loads(r.stdout)
 except:print(r.returncode,re.sub('https?://\\S+|[A-Za-z0-9_-]{30,}','***',r.stderr)[:130]);return {}
def shape(v):
 if isinstance(v,list):return [len(v),shape(v[0]) if v else '']
 if isinstance(v,dict):return {k:shape(a) for k,a in v.items()}
 return type(v).__name__
def find(*args):return run('chat','+search-msg','--days','90','--limit','30',*args)
if __name__=='__main__':
 v=find('--query','全垒打')
 print(str(shape(v))[:1300])

