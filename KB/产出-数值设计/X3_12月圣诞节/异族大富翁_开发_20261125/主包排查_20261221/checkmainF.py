from fbase import *
isogit.G=old/'.git'
paths=[p for p in git('ls-tree','-r','--name-only',tip).decode().splitlines() if p.endswith('.cs') and (re.match('server/[^/]+[.]Hotfix/',p) or p.startswith('client/Assets/Scripts/CSSharedHotfix/'))]
print(len(paths))
files=git('ls-tree','-r',tip,'server','client/Assets/Scripts/CSSharedHotfix').decode().splitlines()
names=set(paths)
objectsByPath={p:k.split()[2] for x in files if '\t' in x for k,p in [x.split('\t',1)] if p in names}
print(len(objectsByPath))
os.chdir(Path(__file__).resolve().parent);get(list(objectsByPath.values()))
r=sp.Popen(['git','-C',str(old),'cat-file','--batch'],stdin=sp.PIPE,stdout=sp.PIPE)
for p,oid in objectsByPath.items():
 r.stdin.write((oid+'\n').encode());r.stdin.flush()
 b=r.stdout.read(int(r.stdout.readline().split()[2]));r.stdout.read(1)
 for m in set(re.findall(rb'\b(?:OnChatPullStateChanged|OperateItemFailed|WATCHDOG_DRIFT_THRESHOLD_MS|WatchDog|StartWatchThread|StopWatchThread|StepProcessWatch|DriftTracker)\b',b)):
  print(p,m.decode())
print('done')
