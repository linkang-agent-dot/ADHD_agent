import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from session_runtime import ROOT,REPO,OWNER,FILES,git,save,call
assert git('rev-parse','HEAD')==(ROOT/'head-before.txt').read_bytes()
assert git('ls-files','-s','-z')==(ROOT/'index-before.bin').read_bytes()
for p in FILES:assert (REPO/p).read_bytes()==(ROOT/'original'/p).read_bytes(),p
print(call((ROOT/'hold.cs').read_text(encoding='utf-8'),'hold-refresh'),flush=True)
for p in FILES:(REPO/p).write_bytes((ROOT/'staged'/p).read_bytes())
save('overlay.json',{'files':{p:hashlib.sha256((REPO/p).read_bytes()).hexdigest() for p in FILES},'old3_absent':True})
owner=json.loads(OWNER.read_text(encoding='utf-8'));owner['live_written']=True;OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
print(call((ROOT/'refresh.cs').read_text(encoding='utf-8'),'refresh-overlay'),flush=True)
