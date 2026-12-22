from pathlib import Path
import json,hashlib,re,subprocess,shutil,os
root=Path(__file__).parent;w=Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
rel='client/Assets/Res/Config/ProtoGen/ActvPayGachaReward.bytes';p=w/rel
head=subprocess.check_output(['git','-C',str(w),'show','HEAD:'+rel]);expected=re.search(rb'oid sha256:([a-f0-9]{64})',head)[1].decode()
actual=hashlib.sha256(p.read_bytes()).hexdigest();receipt={'file':rel,'expected':expected,'actual_before':actual,'content_equal_HEAD_LFS':actual==expected}
if actual!=expected:
    fixture=root/'runtime/fixture-export/ProtoGen/ActvPayGachaReward.bytes'
    assert fixture.is_file() and fixture.read_bytes()==p.read_bytes(),'Unknown cache change: do not overwrite'
    backup=root/'df/private-fixture-sideeffect-ActvPayGachaReward.bytes';assert not backup.exists();shutil.copyfile(p,backup)
    # Restore only our proven private-fixture side effect, keeping its bytes as evidence.
    subprocess.run(['git','-C',str(w),'restore','--source=HEAD','--worktree','--ignore-skip-worktree-bits','--',rel],check=True,env=dict(os.environ,GIT_LFS_SKIP_SMUDGE='0'))
    assert hashlib.sha256(p.read_bytes()).hexdigest()==expected
    receipt['private_fixture_sideeffect_backed_up']=str(backup)
subprocess.run(['git','-C',str(w),'update-index','--refresh','--',rel],capture_output=True)
status=subprocess.check_output(['git','-C',str(w),'status','--porcelain=v1','--untracked-files=no']).decode();assert not status,status
receipt['final_tracked_status_clean']=True
(root/'df/export-sideeffect-restoration.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8');print(json.dumps(receipt))
