from pathlib import Path
import subprocess as sp,re,sys,hashlib
w=Path('D:/X3Worktrees/qa-xmas1221'+sys.argv[1])
def git(*args):return sp.check_output(['git','-C',str(w),*args])
proto='client/Assets/Res/Config/ProtoGen/'
out=w/'gdconfig/temp_dev/ProtoGen'
changes=[]
for f in out.rglob('*'):
 if not f.is_file():continue
 p=w/proto/f.relative_to(out)
 if not p.exists():print('NEW',p);continue
 b=p.read_bytes()
 if b.startswith(b'version https://git-lfs'):
  if hashlib.sha256(f.read_bytes()).hexdigest().encode() not in b or b'<<<<<<<' in b:changes.append(str(f.relative_to(out)))
 elif f.read_bytes().replace(b'\r\n',b'\n')!=b.replace(b'\r\n',b'\n'):changes.append(str(f.relative_to(out)))
print('CHANGES',len(changes),changes[:35])
