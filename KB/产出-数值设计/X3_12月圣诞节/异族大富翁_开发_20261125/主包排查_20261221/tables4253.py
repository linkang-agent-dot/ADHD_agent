from ml import *
out=Path('C:/ADHD_agent/tmp/X3NEW4253')
tip=(out/'tip').read_text()
fs=json.loads((out/'files.json').read_text())
ps=[p for p in fs if not (out/p).exists()]
print(len(ps),flush=True)
get([fs[p] for p in ps])
r=sp.Popen(['git','-C',str(repo),'cat-file','--batch'],stdin=sp.PIPE,stdout=sp.PIPE)
for p in ps:
 r.stdin.write((fs[p]+'\n').encode());r.stdin.flush()
 b=r.stdout.read(int(r.stdout.readline().split()[2]));r.stdout.read(1)
 f=out/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
print('done')
