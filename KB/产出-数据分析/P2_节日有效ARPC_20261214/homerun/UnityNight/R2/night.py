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
 import json
 report=d/'结果.md'
 evidence=json.loads((d/'gui-evidence.json').read_text(encoding='utf-8-sig')) if (d/'gui-evidence.json').exists() else {}
 ok=(a.returncode==0 and report.exists() and '验收通过' in report.read_text(encoding='utf-8-sig') and not any(t in report.read_text(encoding='utf-8-sig') for t in ['未通过','阻塞','未验']) and len(evidence.get('views') or [])>=7 and any(x.stat().st_size>0 for x in (d/'交付').glob('*.mp4')))
 print('业务通过' if ok else '业务未通过',file=f)
 if ok:(d/'业务验收通过.txt').touch()
 sys.exit(0 if ok else (a.returncode or 2))
