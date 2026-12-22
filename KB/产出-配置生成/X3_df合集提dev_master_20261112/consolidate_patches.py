import argparse,hashlib,json,os,subprocess,sys,urllib.request,winreg
from pathlib import Path
ROOT=Path(__file__).resolve().parent;HERE=ROOT/'补丁合并5501_5490'
FILE='client/Assets/Scripts/UI/Actv/UIActvMainPanel.cs'
ENV={**os.environ,'PYTHONUTF8':'1','GIT_LFS_SKIP_SMUDGE':'1','TMP':r'D:\X3Export\bf-bundle-hook-temp','TEMP':r'D:\X3Export\bf-bundle-hook-temp'}
def git(wt,*args):return subprocess.check_output(['git','-C',str(wt),*args],env=ENV)
def save(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def setup():
    HERE.mkdir(exist_ok=True)
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
    for iid,target in [(5501,'master'),(5490,'dev')]:
        case=HERE/target;case.mkdir(exist_ok=True)
        req=urllib.request.Request(f'https://git.tap4fun.com/api/v4/projects/2859/merge_requests/{iid}',headers={'PRIVATE-TOKEN':token})
        with urllib.request.urlopen(req,timeout=45) as response:m=json.load(response)
        save(case/'mr_before.json',m);assert m['state']=='opened'
        if target=='master':
            wt=Path(r'D:\x3p-wt-bf-smallbundle-master-20261112');branch='fix/bf-smallbundle-master-local-20261112';assert not wt.exists()
            subprocess.run(['git','-C',r'C:\x3-project','worktree','add','--no-checkout','-b',branch,str(wt),m['sha']],check=True,env=ENV,stdout=subprocess.PIPE)
            subprocess.run(['git','-C',str(wt),'config','--worktree','core.sparseCheckout','true'],check=True)
            patterns=['/.gitattributes','/AGENTS.md','/.githooks/','/scripts/','/gdconfig/scripts/','/gdconfig/tsv/ActvOnline__ActvOnline.tsv','/gdconfig/tsv/ItemObtain__ItemObtain.tsv','/client/Assets/Scripts/','/client/Assets/csc.rsp']
            subprocess.run(['git','-C',str(wt),'sparse-checkout','set','--no-cone','--stdin'],input=('\n'.join(patterns)+'\n').encode(),check=True,env=ENV,stdout=subprocess.PIPE)
            subprocess.run(['git','-C',str(wt),'checkout',branch],check=True,env=ENV,stdout=subprocess.PIPE)
        else:wt=Path(r'D:\x3p-wt-bf-df-sync-dev-20261112');branch=m['source_branch']
        assert git(wt,'branch','--show-current').decode().strip()==branch
        assert git(wt,'rev-parse','HEAD').decode().strip()==m['sha'] and not git(wt,'status','--porcelain').strip()
        save(case/'setup.json',{'iid':iid,'target':target,'wt':str(wt),'local_branch':branch,'remote_branch':m['source_branch'],'old_tip':m['sha']})
        print(target,'ready',m['sha'],flush=True)
def patch(target):
    case=HERE/target;r=json.loads((case/'setup.json').read_text(encoding='utf-8'));wt=Path(r['wt'])
    assert git(wt,'branch','--show-current').decode().strip()==r['local_branch']
    assert not git(wt,'diff','--name-only','--diff-filter=U').strip()
    old=(wt/FILE).read_bytes();(case/'main_before.cs').write_bytes(old)
    nl=b'\r\n' if b'\r\n' in old else b'\n'
    anchor=b'            if (IsDirectWindowTab(mActivityDatas[index]))\n            {\n'.replace(b'\n',nl)
    assert old.count(anchor)==1
    assert b'mAutoSwitchingTab' not in old.split(anchor)[1].split(b'UIActvCardBookFestivalEntry.OpenFestivalAlbum();')[0]
    previous=ROOT/'CardBookJump_dev_master_最小防护'/target
    inspector=json.loads((previous/'inspection.json').read_text(encoding='utf-8'));inspector['targets']=[str(wt/FILE)];inspector['references']+=[str(case/'main_before.cs')]
    save(case/'inspection.json',inspector)
    sop=r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py';manifest=case/'gui-evidence.json'
    subprocess.run([sys.executable,sop,'begin','--session-id','01a1ca6d-19d3-7783-97f3-bc8895e25ca7','--manifest',str(manifest),'--name','黑五补丁合集 '+target,'--view','活动中心自动恢复与手动直达 '+target],check=True,stdout=subprocess.PIPE)
    ledger=json.loads(manifest.read_text(encoding='utf-8'));ledger['inspection']=str(case/'inspection.json');save(manifest,ledger)
    subprocess.run([sys.executable,sop,'check','--manifest',str(manifest),'--phase','inspect'],check=True)
    added=('                // 恢复页签的同步回调不能执行直达窗口；保留玩家手动点击路径。\n                if (mAutoSwitchingTab)\n                {\n                    return;\n                }\n\n').encode().replace(b'\n',nl)
    new=old.replace(anchor,anchor+added);assert new.replace(added,b'',1)==old
    (wt/FILE).write_bytes(new)
    save(case/'guard_audit.json',{'file':FILE,'sha256':hashlib.sha256(new).hexdigest(),'only_inserted_six_lines':True,'all_other_bytes_unchanged':True,'before_sha256':hashlib.sha256(old).hexdigest()})
    print(target,'guard inserted',flush=True)
def compile_target(target):
    case=HERE/target;r=json.loads((case/'setup.json').read_text(encoding='utf-8'));wt=Path(r['wt']);out=Path('D:/X3Export/bf-patch-bundle-'+target+'-20261112/client_build');assert not out.exists()
    cmd=[sys.executable,r'C:\ADHD_agent\KB\方法论\tools\x3_client_offline_compile.py','--root',str(wt),'--out',str(out)]
    p=subprocess.run(cmd,cwd=wt,env=ENV,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);text=p.stdout.decode('utf-8','replace');(case/'compile_wrapper.log').write_text(text,encoding='utf-8');assert p.returncode==0,text[-4000:]
    c=json.loads(next(l for l in text.splitlines() if l.startswith('{')));assert c['errors']==0
    c.update(command=cmd,cwd=str(wt),process_exit=p.returncode,source_sha256=hashlib.sha256((wt/FILE).read_bytes()).hexdigest());save(case/'compile_receipt.json',c)
    ledger=json.loads((case/'gui-evidence.json').read_text(encoding='utf-8'));ledger.update(targets={str(wt/FILE):c['source_sha256']},build={'status':'pass','exit_code':0,'path':c['log']});save(case/'gui-evidence.json',ledger)
    print(json.dumps(c,ensure_ascii=False),flush=True)
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8');ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['setup','patch','compile']);ap.add_argument('--target',choices=['master','dev']);a=ap.parse_args()
    setup() if a.phase=='setup' else patch(a.target) if a.phase=='patch' else compile_target(a.target)
