import subprocess as s,collections
from pathlib import Path
R='C:/x3-project'
def git(*a):return s.check_output(['git','-C',R,*a])
df='830c5173b5c'
base=git('merge-base','153d21b0054',df).decode().strip()
targets={'dev':'153d21b0054','master':'9e63cbf32a4'}
def diff(a,b):return set(git('diff','--name-only','--no-renames',a,b,'--','client').decode().splitlines())
if __name__=='__main__':
 paths=diff(base,df);print('base',base[:10],len(paths))
 for t,ref in targets.items():
  needs=paths&diff(df,ref)
  print(t,len(needs),sum(x.endswith('.cs') for x in needs));Path(t+'-need.txt').write_text('\n'.join(sorted(needs)))
  print('diverged',len(needs&diff(base,ref)))
  print([x.split('/')[-1] for x in sorted(needs&diff(base,ref)) if x.endswith('.cs')])

