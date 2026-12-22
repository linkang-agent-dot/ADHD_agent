import argparse, hashlib, json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HERE = ROOT / 'CardBookJump_dev_master_最小防护'
REPO = r'C:\x3-project'
FILE = 'client/Assets/Scripts/UI/Actv/UIActvMainPanel.cs'
HAND = 'client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs'
SOP = r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py'
ENV = {**os.environ, 'PYTHONUTF8':'1', 'GIT_LFS_SKIP_SMUDGE':'1', 'TMP':r'D:\X3Export\bf-bundle-hook-temp', 'TEMP':r'D:\X3Export\bf-bundle-hook-temp'}
def run(args, **kw):
    return subprocess.run(args, check=True, env=ENV, **kw)
def git(repo, *args):
    return subprocess.check_output(['git','-C',str(repo),*args], env=ENV)
def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
def prepare():
    HERE.mkdir(exist_ok=True)
    assert not (HERE/'inventory.json').exists()
    records=[]
    for target in ['dev','master']:
        case=HERE/target;case.mkdir(exist_ok=True)
        base=git(REPO,'rev-parse','origin/'+target).decode().strip()
        wt=Path('D:/x3p-wt-cardbook-guard-'+target+'-20261112')
        branch='fix/cardbook-auto-direct-guard-'+target+'-20261112'
        assert not wt.exists()
        old=git(REPO,'show',base+':'+FILE);hand=git(REPO,'show',base+':'+HAND)
        (case/'before.cs').write_bytes(old);(case/'handbook_readonly.cs').write_bytes(hand)
        anchor=b'            if (IsDirectWindowTab(mActivityDatas[index]))\n            {\n'
        nl=b'\r\n' if b'\r\n' in old else b'\n'; anchor=anchor.replace(b'\n',nl)
        assert old.count(anchor)==1
        after=old.split(anchor)[1]
        assert b'mAutoSwitchingTab' not in after[:after.index(b'UIActvCardBookFestivalEntry.OpenFestivalAlbum();')]
        assert b'mAutoSwitchingTab = true' in old and b'mAutoSwitchingTab = false' in old
        (case/'guard_history.txt').write_bytes(git(REPO,'log','-3','--format=%h %an %ad %s','--date=iso','-S','mAutoSwitchingTab',base,'--',FILE))
        (case/'preview_history.txt').write_bytes(git(REPO,'log','-3','--format=%h %an %ad %s','--date=iso','-S','CertPreview',base,'--',HAND))
        declaration=re.search(rb'private static readonly \(int id, int num\)\[\] CertPreview[^;]+;',hand)
        assert declaration and b'view.Refresh(CertPreview[i].id, CertPreview[i].num)' in hand
        prefab=git(REPO,'show',base+':client/Assets/Res/UI/Prefab/Activity/UIActvMainPanel.prefab')
        (case/'UIActvMainPanel.prefab').write_bytes(prefab)
        # Reuse the actual extracted prefab node only if current target prefab is byte-identical.
        previous=ROOT/'CardBookJump_CertPreview_重做5416'
        assert prefab.decode('utf-8-sig').replace('\r\n','\n')==(previous/'UIActvMainPanel.prefab').read_text(encoding='utf-8-sig')
        nodes=[n for n in json.loads((previous/'inspection.json').read_text(encoding='utf-8'))['nodes'] if n['path'].endswith('/Content')]
        assert nodes
        run(['git','-C',REPO,'worktree','add','--no-checkout','-b',branch,str(wt),base],stdout=subprocess.PIPE)
        run(['git','-C',str(wt),'config','--worktree','core.sparseCheckout','true'])
        patterns=['/.gitattributes','/.gitmodules','/AGENTS.md','/CLAUDE.md','/.githooks/','/.agents/rules/','/scripts/','/client/AGENTS.md','/client/CLAUDE.md','/client/Assets/Scripts/','/client/Assets/csc.rsp']
        run(['git','-C',str(wt),'sparse-checkout','set','--no-cone','--stdin'],input=('\n'.join(patterns)+'\n').encode(),stdout=subprocess.PIPE)
        run(['git','-C',str(wt),'checkout',branch],stdout=subprocess.PIPE)
        assert git(wt,'branch','--show-current').decode().strip()==branch
        assert not git(wt,'status','--porcelain').strip() and (wt/FILE).read_bytes()==old
        run([sys.executable,SOP,'begin','--session-id','01a1ca6d-19d3-7783-97f3-bc8895e25ca7','--manifest',str(case/'gui-evidence.json'),'--name','集卡册自动直达防护 '+target,'--view','活动中心自动恢复与手动直达 '+target],stdout=subprocess.PIPE)
        save(case/'inspection.json',{'references':[str(case/'before.cs'),str(case/'UIActvMainPanel.prefab'),str(previous/'README.md')], 'targets':[str(wt/FILE)],'nodes':nodes,'binding_review':'OnLoad -> RegisterTabClick(OnClickActivityTab); ShowActivityInfos mAutoSwitchingTab true -> RefreshChildCount/SwitchTab -> callback -> IsDirectWindowTab; automatic guard absent, manual click false remains allowed. No layout or binding change.'})
        manifest=json.loads((case/'gui-evidence.json').read_text(encoding='utf-8'));manifest['inspection']=str(case/'inspection.json');save(case/'gui-evidence.json',manifest)
        run([sys.executable,SOP,'check','--manifest',str(case/'gui-evidence.json'),'--phase','inspect'])
        added=('                // 恢复页签的同步回调不能执行直达窗口；保留玩家手动点击路径。\n'
               '                if (mAutoSwitchingTab)\n'
               '                {\n'
               '                    return;\n'
               '                }\n\n').encode().replace(b'\n',nl)
        new=old.replace(anchor,anchor+added)
        (wt/FILE).write_bytes(new)
        assert new.replace(added,b'',1)==old
        assert git(wt,'diff','--name-only').decode().splitlines()==[FILE]
        (case/'implementation.diff').write_bytes(git(wt,'diff','--',FILE))
        record={'target':target,'wt':str(wt),'branch':branch,'base':base,'file':FILE,'added_lines':6,'sha256':hashlib.sha256(new).hexdigest(),'original_blob':git(REPO,'rev-parse',base+':'+FILE).decode().strip(),'preview_hardcoded':declaration.group().decode(),'preview_blob':git(REPO,'rev-parse',base+':'+HAND).decode().strip(),'fishing_already_in_target':b'ActvDirectWindowTab.Is(' in old,'only_insertion':True}
        save(case/'inventory.json',record);records.append(record)
    save(HERE/'inventory.json',records)
    print(json.dumps(records,ensure_ascii=False))
def compile_target(target):
    case=HERE/target;r=json.loads((case/'inventory.json').read_text(encoding='utf-8'));wt=Path(r['wt'])
    assert git(wt,'branch','--show-current').decode().strip()==r['branch']
    out=Path('D:/X3Export/cardbook-guard-'+target+'-20261112/client_build');assert not out.exists()
    cmd=[sys.executable,r'C:\ADHD_agent\KB\方法论\tools\x3_client_offline_compile.py','--root',str(wt),'--out',str(out)]
    p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=ENV,cwd=wt)
    output=p.stdout.decode('utf-8','replace');(case/'compile_wrapper.log').write_text(output,encoding='utf-8');assert p.returncode==0,output[-3000:]
    result=json.loads(next(s for s in output.splitlines() if s.startswith('{')));assert result['errors']==0
    assert hashlib.sha256((wt/FILE).read_bytes()).hexdigest()==r['sha256']
    result.update(command=cmd,cwd=str(wt),process_exit=p.returncode,sha256=r['sha256']);save(case/'compile_receipt.json',result)
    manifest=json.loads((case/'gui-evidence.json').read_text(encoding='utf-8'));manifest.update(targets={str(wt/FILE):r['sha256']},build={'status':'pass','exit_code':0,'path':result['log']});save(case/'gui-evidence.json',manifest)
    print(json.dumps({'target':target,**result},ensure_ascii=False))
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser();p.add_argument('phase',choices=['prepare','compile']);p.add_argument('--target',choices=['dev','master']);args=p.parse_args()
    prepare() if args.phase=='prepare' else compile_target(args.target)
