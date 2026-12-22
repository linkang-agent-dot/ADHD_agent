from pathlib import Path
import os, subprocess,datetime,sys,shutil
d=Path(__file__).resolve().parent
os.chdir(d.parent.parent)
cmd=shutil.which("codex.cmd") or str(Path.home()/"AppData/Roaming/npm/codex.cmd")
assert Path(cmd).is_file()
data=(d/"任务.md").read_text(encoding="utf-8-sig")
if "--check" in sys.argv:
 print("ready",len(data),cmd,datetime.datetime.now());sys.exit()
if datetime.datetime.now()<datetime.datetime(2026,12,16,22):sys.exit("early")
if datetime.datetime.now()>=datetime.datetime(2026,12,17,0):sys.exit("expired")
try:(d/"已触发.txt").touch(exist_ok=False)
except FileExistsError:sys.exit(0)
with (d/'状态.txt').open('a',encoding='utf8') as f:
 print(datetime.datetime.now(),"开始",file=f,flush=True)
 with (d/'night.log').open('ab') as log:
  a=subprocess.run([cmd,"exec","--skip-git-repo-check","-o","UnityNight/R2/结果.md","-"],input=data.encode("utf8"),stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 print(datetime.datetime.now(),"exit",a.returncode,file=f)
 if a.returncode==0 and (d/'结果.md').exists():(d/'执行结束.txt').touch()
 sys.exit(a.returncode)

