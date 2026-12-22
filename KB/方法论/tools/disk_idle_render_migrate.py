"""22:43 approved idle D render directories -> E, retaining D junction paths.

Default is a read-only plan. Source is removed only after all unique file
bytes are SHA-verified at destination, metadata is rechecked, and D alias works.
"""
import argparse,collections,concurrent.futures,datetime as dt,hashlib,json,os,shutil,stat,sys,time
from pathlib import Path
import disk_cleanup as engine
from disk_specialist_approved_cleanup import processes
from disk_ffmpeg_hardlink_dedupe import locked

HOME=Path(r'D:\CompetitorRender');DEST=Path(r'E:\CompetitorRender_fromD');OUT=Path(r'D:\CodexEvidence\DiskCleanup_01a1f7eb')
NAMES=['DCityFX_01a1f788_20261120','LWCity_20261119','SSCity_01a1f316_20261120','LA_20261117','DW_20261117','LWCityHalf_01a1f316_20261119']
REPARSE=stat.FILE_ATTRIBUTE_REPARSE_POINT
def free():return {d:round(shutil.disk_usage(d+':\\').free/2**30,4) for d in 'CDE'}
def clean_path(p):
    assert p.is_absolute() and p.resolve()==p.absolute(),str(p)
    for q in [p,*p.parents]:
        if q.exists():assert not q.lstat().st_file_attributes & REPARSE,'junction '+str(q)
def scan(root):
    clean_path(root);files={};dirs=[];newest=0;stack=[root]
    while stack:
        p=stack.pop();s=p.lstat();assert not s.st_file_attributes & REPARSE,'source contains junction '+str(p)
        assert p.name!='.git','Git/worktree inside source'
        newest=max(newest,s.st_mtime)
        rel=p.relative_to(root).as_posix()
        if stat.S_ISDIR(s.st_mode):dirs.append(rel);stack.extend(p.iterdir())
        else:files[rel]=(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_nlink)
    return files,dirs,newest
def digest_file(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while b:=f.read(4*1024*1024):h.update(b)
    return h.hexdigest()
def refs(root):return [{'pid':pid,'name':name} for pid,name,cmd in processes() if engine.norm(str(root)) in cmd]
def notify(status,msg):
    rc,out,err=engine.run([sys.executable,'-X','utf8',r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session','01a1f7eb-1d55-7731-937f-cadfe60351f4','--status',status,'--msg',msg],timeout=30)
    assert rc==0,out+err
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--execute',action='store_true');a=ap.parse_args()
    clean_path(HOME);clean_path(DEST.parent);assert DEST.parent==Path('E:/')
    if DEST.exists():clean_path(DEST)
    OUT.mkdir(parents=True,exist_ok=True);stamp=dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'_'+str(os.getpid());output=OUT/('D闲置目录迁E_'+stamp+'.json')
    result={'at':dt.datetime.now().astimezone().isoformat(),'execute':a.execute,'authority':'Leader2026-11-20 22:43 permits idle large D folders moved toE; D>=10 target, keep E>5','before':free(),'items':[],'D_data_reclaimed_estimate':0,'E_unique_bytes_copied':0,'global_deleted_content_bytes':0,'log':[]}
    def save():output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    save();rules=engine.load_rules(str(Path(__file__).with_name('disk_cleanup_specialist_rules.py')))
    rc,wt,err=engine.git(rules.X3_REPO,'worktree','list','--porcelain');assert rc==0,err
    worktrees=[engine.norm(v[9:]) for v in wt.splitlines() if v.startswith('worktree ')]
    for name in NAMES:
        src=HOME/name;dst=DEST/name;row={'source':str(src),'destination':str(dst),'status':'checking'};result['items'].append(row);save()
        stage=DEST/('.moving_'+name+'_'+stamp);park=HOME/(name+'.migration_hold_'+stamp)
        try:
            assert src.parent==HOME and dst.parent==DEST and name in NAMES
            if not src.exists():row['status']='already_absent';save();continue
            if src.lstat().st_file_attributes & REPARSE:row['status']='already_reparse_no_action';save();continue
            assert not dst.exists() and not os.path.lexists(stage) and not os.path.lexists(park),'destination/temporary path already exists'
            assert not any(engine.inside(v,str(src)) for v in worktrees),'registered worktree'
            files,dirs,newest=scan(src);assert time.time()-newest>=1800,'source written within30min';busy=refs(src);assert not busy,'source referenced by process '+str(busy)
            groups=collections.defaultdict(list)
            for rel,s in files.items():groups[(s[0],s[1])].append(rel)
            unique=sum(files[v[0]][2] for v in groups.values());reclaim=sum(files[v[0]][2] for v in groups.values() if len(v)==files[v[0]][4])
            row.update(files=len(files),unique_files=len(groups),logical_bytes=sum(s[2] for s in files.values()),unique_bytes=unique,reclaimable_D_bytes=reclaim,newest_iso=dt.datetime.fromtimestamp(newest).astimezone().isoformat(),occupied=busy,status='ready');save()
            print('READY '+name+' Ddata='+str(round(reclaim/2**30,4))+'GiB',flush=True)
            if not a.execute:continue
            assert shutil.disk_usage('E:\\').free-unique>=int(5.5*2**30),'insufficient E reserve after copy'
            DEST.mkdir(exist_ok=True);clean_path(DEST);stage.mkdir()
            for rel in dirs:(stage/rel).mkdir(parents=True,exist_ok=True)
            def copy_group(members):
                first=members[0];source=src/first;target=stage/first;h=hashlib.sha256()
                with locked(source,True) as inp,target.open('xb') as out:
                    while b:=inp.read(4*1024*1024):h.update(b);out.write(b)
                shutil.copystat(source,target,follow_symlinks=False)
                expected=h.hexdigest();assert digest_file(target)==expected,'destination SHA mismatch '+first
                for rel in members[1:]:os.link(target,stage/rel)
                return {'members':members,'sha256':expected,'bytes':files[first][2],'source_identity':files[first][:2]}
            row['status']='copying_and_verifying';save()
            manifests=[]
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
                for i,entry in enumerate(pool.map(copy_group,list(groups.values()))):
                    manifests.append(entry)
                    if i and i%1000==0:print(name+' verified_unique_files='+str(i),flush=True)
            for rel in sorted(dirs,key=lambda v:v.count('/'),reverse=True):shutil.copystat(src/rel,stage/rel,follow_symlinks=False)
            after,afterdirs,aftertime=scan(src);assert after==files and sorted(afterdirs)==sorted(dirs),'source changed during copy';assert time.time()-aftertime>=1800,'source recently changed';assert not refs(src),'process appeared during copy'
            copied,copieddirs,_=scan(stage);assert set(copied)==set(files) and sorted(copieddirs)==sorted(dirs),'destination paths differ'
            for entry in manifests:
                first=stage/entry['members'][0]
                assert all(os.path.samefile(first,stage/rel) for rel in entry['members']),'internal hardlink relationship lost'
            manifest_path=OUT/('迁移逐文件SHA_'+name+'_'+stamp+'.json');manifest_path.write_text(json.dumps(manifests,ensure_ascii=False,indent=1),encoding='utf-8')
            row.update(status='copy_verified',manifest=str(manifest_path),before_commit_free=free());save()
            assert shutil.disk_usage('E:\\').free>=int(5.5*2**30),'E reserve fell during copy'
            os.rename(stage,dst);os.rename(src,park);row.update(status='source_parked',parking=str(park));save()
            rc,out,err=engine.run(['cmd','/c','mklink','/J',str(src),str(dst)],timeout=30)
            if rc!=0:
                if not os.path.lexists(src):os.rename(park,src)
                raise RuntimeError('junction creation failed: '+out+err)
            assert src.lstat().st_file_attributes & REPARSE and src.resolve()==dst.resolve(),'D alias not pointing to verified E target'
            row['status']='alias_verified';save()
            # Delete ONLY the already verified parked D copy. Source path is
            # now a junction and is never passed to recursive deletion.
            clean_path(park);assert park.parent==HOME and park.name==name+'.migration_hold_'+stamp
            local=engine.load_rules(str(Path(__file__).with_name('disk_cleanup_specialist_rules.py')));local.PROTECT=dict(local.PROTECT);local.PROTECT['never_touch']=[v for v in local.PROTECT['never_touch'] if engine.norm(v)!=engine.norm(str(HOME))];local.DELETE_ALLOWED_ROOTS=[str(park)]
            engine.safe_delete(str(park),local,result['log']);assert not park.exists();assert src.is_dir() and dst.is_dir()
            row.update(status='migrated',after_free=free(),internal_hardlink_groups_preserved=True,all_unique_file_SHA256='PASS',D_junction_target=str(src.resolve()));result['D_data_reclaimed_estimate']+=reclaim;result['E_unique_bytes_copied']+=unique;save()
            notify('已提交',f"22:43授权迁移{name}：{len(files)}路径/{len(groups)}唯一文件全部源到目标SHA校验PASS，内部硬链组保持；旧D副本仅在D junction指向E验证后删除，原D访问路径保留。D腾出数据估计{reclaim/2**30:.4f}GiB，E占用估计{unique/2**30:.4f}GiB；C/D/E={row['after_free']}；证据={output}")
            print('MIGRATED '+name+' '+str(row['after_free']),flush=True)
        except Exception as e:
            row.update(status='blocked',error=str(e),after_free=free());save()
            notify('阻塞',f"闲置迁移{src}停止：{e}；保留源/目标/parking供恢复，不继续删除；证据={output}；C/D/E={free()}")
            print('BLOCKED '+name+' '+str(e),flush=True)
            break
    result.update(after=free(),finished=dt.datetime.now().astimezone().isoformat());save();print(json.dumps({'receipt':str(output),'D_freed_GiB_estimate':round(result['D_data_reclaimed_estimate']/2**30,4),'E_used_GiB_estimate':round(result['E_unique_bytes_copied']/2**30,4),'free':result['after'],'states':[r['status'] for r in result['items']]},ensure_ascii=False),flush=True)
    return 1 if any(r['status']=='blocked' for r in result['items']) else 0
if __name__=='__main__':raise SystemExit(main())
