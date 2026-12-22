import argparse,hashlib,json,os,subprocess,sys
from datetime import datetime
from pathlib import Path
PREV=Path(__file__).parents[1]/'海域藏品入口修复_1345'
sys.path.insert(0,str(PREV))
import session_runtime as sr
ROOT=Path('D:/SeaOriginalRuntime_20261120_1524')
FILES=['client/Assets/Scripts/UI/Player/UIPlayerInfo.cs','client/Assets/Scripts/UI/CardBook/UICardBookEntrance.cs','client/Assets/Scripts/UI/CardBook/CardGroupItem.cs','client/Assets/Scripts/UI/CardBook/UICardBook.cs']
sr.ROOT=ROOT;sr.FILES=FILES
def save(name,obj):sr.save(name,obj)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['claim','probe','apply','call','restore','release']);ap.add_argument('--code');ap.add_argument('--name',default='call');a=ap.parse_args()
    if a.mode=='claim':
        ROOT.mkdir(parents=True,exist_ok=True);assert not (ROOT/'baseline.json').exists()
        owner=json.loads(sr.OWNER.read_text(encoding='utf-8-sig'));print('previous_owner='+str(owner.get('current_owner')),flush=True);assert str(owner.get('current_owner')).startswith('leader')
        (ROOT/'owner-before.json').write_bytes(sr.OWNER.read_bytes())
        for n,args in [('status-before.bin',('status','--porcelain=v1','-z','--untracked-files=all')),('index-before.bin',('ls-files','-s','-z')),('head-before.txt',('rev-parse','HEAD'))]:(ROOT/n).write_bytes(sr.git(*args))
        hashes={}
        for rel in FILES:
            raw=(sr.REPO/rel).read_bytes();hashes[rel]=hashlib.sha256(raw).hexdigest()
            for stage in ['original','staged']:
                p=ROOT/stage/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
        log=Path(os.environ['LOCALAPPDATA'])/'Unity/Editor/Editor.log';save('baseline.json',{'files':hashes,'log_path':str(log),'log_offset':log.stat().st_size,'at':datetime.now().isoformat(),'authority':'user direct: 你直接跑实机就行; new four-C# scope confirmed'})
        patch=subprocess.check_output(['git','-C','D:/X3Worktrees/cardbook-sea-entry-master-20261120','diff','277e60170f78f37bee7d3eb047afdad890ed7ebb','c24fd61b3bbd3f6b9362662112458d5763386f68','--',*FILES]);(ROOT/'authorized.patch').write_bytes(patch)
        for check in [True,False]:
            cmd=['git','apply']+(['--check'] if check else [])+['--ignore-space-change',str(ROOT/'authorized.patch')]
            subprocess.run(cmd,cwd=ROOT/'staged',check=True,capture_output=True)
        for rel in FILES:assert (ROOT/'staged'/rel).read_text(encoding='utf-8-sig')==(Path('D:/X3Worktrees/cardbook-sea-entry-master-20261120')/rel).read_text(encoding='utf-8-sig'),rel
        for name in ['baseline.cs','play.cs','player_state.cs','hold.cs','stop.cs','restore_editor.cs','version-restore.cs','request_restore_compile.cs','prepare_flow.cs']:
            text=(Path('D:/SeaEntryRuntime_20261120_1412')/name).read_text(encoding='utf-8');(ROOT/name).write_text(text.replace('D:/SeaEntryRuntime_20261120_1412',ROOT.as_posix()),encoding='utf-8')
        owner.update(current_owner=sr.SID,state='sea_original_blackfriday_runtime',recording=False,live_written=False,authority='用户最新直接授权4文件实机：你直接跑实机就行',at=datetime.now().isoformat(),backup=str(ROOT/'original'),evidence=str(ROOT));sr.OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
        print('claimed; exact four-source stage prepared; main untouched')
    elif a.mode=='probe':print(sr.call((ROOT/'baseline.cs').read_text(encoding='utf-8'),'editor-before'))
    elif a.mode=='call':print(sr.call(Path(a.code).read_text(encoding='utf-8'),a.name))
    elif a.mode=='apply':
        b=json.loads((ROOT/'editor-before-private.json').read_text(encoding='utf-8'));assert not b['play'] and not b['compiling'] and not b['sceneDirty']
        for p in FILES:assert (sr.REPO/p).read_bytes()==(ROOT/'original'/p).read_bytes()
        print(sr.call((ROOT/'hold.cs').read_text(encoding='utf-8'),'hold'),flush=True)
        for p in FILES:(sr.REPO/p).write_bytes((ROOT/'staged'/p).read_bytes())
        save('overlay.json',{'files':{p:hashlib.sha256((sr.REPO/p).read_bytes()).hexdigest() for p in FILES}})
        print(sr.call((ROOT/'import.cs').read_text(encoding='utf-8'),'import-overlay'),flush=True)
    elif a.mode=='restore':
        assert sr.git('rev-parse','HEAD')==(ROOT/'head-before.txt').read_bytes();assert sr.git('ls-files','-s','-z')==(ROOT/'index-before.bin').read_bytes()
        overlay=json.loads((ROOT/'overlay.json').read_text(encoding='utf-8'))
        for p in FILES:assert hashlib.sha256((sr.REPO/p).read_bytes()).hexdigest()==overlay['files'][p]
        print(sr.call((ROOT/'hold.cs').read_text(encoding='utf-8'),'hold-restore'),flush=True)
        for p in FILES:(sr.REPO/p).write_bytes((ROOT/'original'/p).read_bytes())
        r={'files_exact':all((sr.REPO/p).read_bytes()==(ROOT/'original'/p).read_bytes() for p in FILES),'status_exact':sr.git('status','--porcelain=v1','-z','--untracked-files=all')==(ROOT/'status-before.bin').read_bytes(),'head_exact':True,'index_exact':True};save('restore-files.json',r);assert all(r.values()),r
        print(sr.call((ROOT/'import.cs').read_text(encoding='utf-8'),'import-original'),flush=True)
    else:
        r=json.loads((ROOT/'editor-restored-private.json').read_text(encoding='utf-8'));assert not r['helperPresent'] and not r['play'] and not r['compiling'] and not r['sceneDirty'];assert r['mvid']==json.loads((ROOT/'editor-before-private.json').read_text(encoding='utf-8'))['mvid']
        owner=json.loads(sr.OWNER.read_text(encoding='utf-8'));assert owner['current_owner']==sr.SID;owner.update(current_owner='leader',state='blackfriday_original_ui_restored',recording=False,live_written=False,receipt=str(ROOT/'最终还原回执.json'),at=datetime.now().isoformat());sr.OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8');print('released leader')
