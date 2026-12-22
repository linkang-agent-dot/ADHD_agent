import argparse,hashlib,json,os,subprocess,sys
from datetime import datetime
from pathlib import Path
import runtime_session2 as prev
sr=prev.sr
ROOT=Path(os.environ.get('SEA_RUNTIME_ROOT','D:/SeaCombinedRuntime_20261120_1555'))
FILES=prev.FILES+['client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs','client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab']
sr.ROOT=ROOT;sr.FILES=FILES
def save(n,o):sr.save(n,o)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('mode',choices=['claim','call','apply','restore','release']);a.add_argument('--code');a.add_argument('--name',default='call');args=a.parse_args()
    if args.mode=='claim':
        owner=json.loads(sr.OWNER.read_text(encoding='utf-8-sig'));assert owner['current_owner']=='leader' and not owner['live_written'] and not owner['recording'];assert not (ROOT/'baseline.json').exists()
        ROOT.mkdir(parents=True);(ROOT/'owner-before.json').write_bytes(sr.OWNER.read_bytes())
        for n,g in [('status-before.bin',('status','--porcelain=v1','-z','--untracked-files=all')),('index-before.bin',('ls-files','-s','-z')),('head-before.txt',('rev-parse','HEAD'))]:(ROOT/n).write_bytes(sr.git(*g))
        hashes={}
        for rel in FILES:
            raw=(sr.REPO/rel).read_bytes();hashes[rel]=hashlib.sha256(raw).hexdigest()
            for stage in ['original','staged']:
                p=ROOT/stage/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
        assert (ROOT/'staged'/FILES[4]).read_bytes()==(Path('D:/X3Worktrees/cardbook-handbook-prefab-master-20261120')/FILES[4]).read_bytes(),'main already has no obsolete three-line binding; require exact final handbook source'
        specs=[('entry','D:/X3Worktrees/cardbook-sea-entry-master-20261120','277e60170f78f37bee7d3eb047afdad890ed7ebb','c24fd61b3bbd3f6b9362662112458d5763386f68',FILES[:4]),('handbook','D:/X3Worktrees/cardbook-handbook-prefab-master-20261120','HEAD~1','HEAD',FILES[5:])]
        for tag,wt,base,head,paths in specs:
            patch=subprocess.check_output(['git','-C',wt,'diff',base,head,'--',*paths]);dest=ROOT/(tag+'.patch');dest.write_bytes(patch)
            for check in [True,False]:subprocess.run(['git','apply']+(['--check'] if check else [])+['--ignore-space-change',str(dest)],cwd=ROOT/'staged',check=True,capture_output=True)
            for rel in paths:assert (ROOT/'staged'/rel).read_text(encoding='utf-8-sig')==(Path(wt)/rel).read_text(encoding='utf-8-sig'),rel
        log=Path(os.environ['LOCALAPPDATA'])/'Unity/Editor/Editor.log';save('baseline.json',{'at':datetime.now().isoformat(),'files':hashes,'log_path':str(log),'log_offset':log.stat().st_size,'authority':os.environ.get('SEA_RUNTIME_AUTHORITY','leader15:03 four-C# + handbook17/remove3 continuous full-chain authorization')})
        for n in ['baseline.cs','play.cs','player_state.cs','hold.cs','stop.cs','restore_editor.cs','version-restore.cs','version.cs','prepare_flow.cs']:
            (ROOT/n).write_text((prev.ROOT/n).read_text(encoding='utf-8').replace(prev.ROOT.as_posix(),ROOT.as_posix()),encoding='utf-8')
        assets=json.dumps([p.removeprefix('client/') for p in FILES])
        code='if(UnityEditor.EditorApplication.isPlaying)return "ERROR still Play";if(System.AppDomain.CurrentDomain.GetData("sea_entry_refresh_hold") is bool held&&held){UnityEditor.AssetDatabase.AllowAutoRefresh();System.AppDomain.CurrentDomain.SetData("sea_entry_refresh_hold",false);}var paths=Newtonsoft.Json.JsonConvert.DeserializeObject<string[]>(@"'+assets.replace('"','""')+'");foreach(var path in paths)UnityEditor.AssetDatabase.ImportAsset(path,UnityEditor.ImportAssetOptions.ForceUpdate|UnityEditor.ImportAssetOptions.ForceSynchronousImport);UnityEditor.AssetDatabase.Refresh(UnityEditor.ImportAssetOptions.ForceSynchronousImport);UnityEditor.Compilation.CompilationPipeline.RequestScriptCompilation();return "six exact files imported; compilation requested";'
        (ROOT/'import.cs').write_text(code,encoding='utf-8')
        owner.update(current_owner=sr.SID,state='sea_original_and_independent_festival_full_recording',at=datetime.now().isoformat(),authority=os.environ.get('SEA_RUNTIME_AUTHORITY','leader15:03 delayed preauthorization; idle owner leader reconfirmed'),backup=str(ROOT/'original'),evidence=str(ROOT),recording=False,live_written=False);sr.OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8');print('claimed; six original files backed up; both MR stages exact')
    elif args.mode=='call':print(sr.call(Path(args.code).read_text(encoding='utf-8'),args.name),flush=True)
    elif args.mode in ['apply','restore']:
        restore=args.mode=='restore'
        b=json.loads((ROOT/'editor-before-private.json').read_text(encoding='utf-8'));assert not b['play'] and not b['compiling'] and not b['sceneDirty']
        owner=json.loads(sr.OWNER.read_text(encoding='utf-8'));assert owner['current_owner']==sr.SID
        assert sr.git('rev-parse','HEAD')==(ROOT/'head-before.txt').read_bytes();assert sr.git('ls-files','-s','-z')==(ROOT/'index-before.bin').read_bytes()
        expected=json.loads((ROOT/('overlay.json' if restore else 'baseline.json')).read_text(encoding='utf-8'))['files']
        for rel in FILES:assert hashlib.sha256((sr.REPO/rel).read_bytes()).hexdigest()==expected[rel],rel
        print(sr.call((ROOT/'hold.cs').read_text(encoding='utf-8'),'hold-restore' if restore else 'hold-overlay'),flush=True)
        for rel in FILES:(sr.REPO/rel).write_bytes((ROOT/('original' if restore else 'staged')/rel).read_bytes())
        if restore:
            checks={'files_exact':all((sr.REPO/p).read_bytes()==(ROOT/'original'/p).read_bytes() for p in FILES),'head_exact':True,'index_exact':True,'status_exact':sr.git('status','--porcelain=v1','-z','--untracked-files=all')==(ROOT/'status-before.bin').read_bytes()};save('restore-files.json',checks);assert all(checks.values()),checks
        else:save('overlay.json',{'files':{rel:hashlib.sha256((sr.REPO/rel).read_bytes()).hexdigest() for rel in FILES}})
        owner['live_written']=not restore;sr.OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
        print(sr.call((ROOT/'import.cs').read_text(encoding='utf-8'),'import-original' if restore else 'import-overlay'),flush=True)
    else:
        receipt=json.loads((ROOT/'最终还原回执.json').read_text(encoding='utf-8'));assert all(receipt['checks'].values())
        owner=json.loads(sr.OWNER.read_text(encoding='utf-8'));assert owner['current_owner']==sr.SID;owner.update(current_owner='leader',state='combined_sea_festival_runtime_restored',recording=False,live_written=False,at=datetime.now().isoformat(),receipt=str(ROOT/'最终还原回执.json'));sr.OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8');print('released leader')
