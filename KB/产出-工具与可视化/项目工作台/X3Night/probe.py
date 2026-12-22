import subprocess as sp, shutil,concurrent.futures as cf,os
def check(item):
 name,args=item
 try:
  r=sp.run([shutil.which(name),*args,'Respond exactly READY. No tools.'],capture_output=True,timeout=120,creationflags=sp.CREATE_NO_WINDOW)
  print(name,r.returncode,'READY' in r.stdout.decode(errors='ignore'),len(r.stdout),len(r.stderr),flush=True)
  if r.returncode:
   msg=(r.stdout+r.stderr).decode(errors='ignore').lower()
   print([k for k in ['login','access','permission','connection','unauthorized','auth','not found','rate limit','quota','invalid','trusted','required'] if k in msg])
 except Exception as e:print(name,type(e).__name__)
with cf.ThreadPoolExecutor(3) as ex:list(ex.map(check,[('agy.exe',['--dangerously-skip-permissions','--print']),('claude.cmd',['-p','--permission-mode','dontAsk','--tools','','--output-format','text']),('codex.cmd',['exec','--skip-git-repo-check','--sandbox','read-only'])]))
