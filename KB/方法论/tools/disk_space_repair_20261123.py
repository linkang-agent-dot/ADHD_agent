"""User09:46 space repair: one obsolete installer temp and lossless fixed cold-data relocations.

Default previews. No source deletion before full SHA verification and alias validation.
Keeps D above5.2GiB; never touches live DBs, repositories, worktrees or uv cache.
"""
import argparse, collections, datetime as dt, hashlib, json, os, shutil, stat, subprocess, time
from pathlib import Path
from disk_ffmpeg_hardlink_dedupe import locked, no_links
from disk_specialist_approved_cleanup import processes
from disk_render_build_cache_cleanup import inventory, report, free

OUT=Path(r'D:\CodexEvidence\DiskCleanup_01a1f7eb')
DEST=Path(r'D:\DiskSpaceRelocation_20261123')
TEMP=Path(r'C:\Users\linkang\AppData\Local\Temp\et1joa5n')
SOURCES=[(Path(r'C:\Users\linkang\.codex\sessions\2026\11')/d, DEST/'CodexSessions'/'2026'/'11'/d) for d in ('11','12','13','14','16','17')]
SOURCES.append((Path(r'E:\KB_录屏过程稿_fromD\产出-数值设计\X3_8-10月节日需求'),DEST/'KBRecordings'/'X3_8-10月节日需求'))
SOURCES.append((Path(r'C:\Users\linkang\.cache\whisper'),DEST/'ModelCache'/'whisper'))

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while b:=f.read(4*1024*1024):h.update(b)
    return h.hexdigest()

def files(root):
    out={};stack=[root]
    while stack:
        p=stack.pop();s=p.lstat();assert not s.st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT
        assert p.name!='.git'
        if stat.S_ISDIR(s.st_mode):stack.extend(p.iterdir())
        else:out[str(p.relative_to(root))]=[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_nlink]
    return out

def unoccupied(p):
    assert not any(str(p).lower() in cmd for _,_,cmd in processes()),'process reference '+str(p)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--execute',action='store_true');args=ap.parse_args()
    stamp=dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f');receipt=OUT/('三盘空间修复_'+stamp+'.json')
    r={'at':dt.datetime.now().astimezone().isoformat(),'execute':args.execute,'authority':'User2026-11-23 修一下空间; preserve data via reversible exact-path relocation; obsolete installer unpack temp only','before':free(),'items':[],'deleted_temp_bytes':0}
    def save():receipt.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
    save()
    if TEMP.exists():
        no_links(TEMP);m=inventory(TEMP)
        assert not m['links'] and not m['git_found'] and time.time()-m['newest']>=48*3600
        assert (TEMP/'Microsoft.Build.C3E6F06BFBD91A4E4D0E').exists(),'not verified VS installer unpack directory'
        unoccupied(TEMP)
        for name in files(TEMP):
            with locked(TEMP/name,True):pass
        row={'path':str(TEMP),'kind':'obsolete VS installer unpack','bytes':m['reclaimable_data_bytes'],'status':'preview'};r['items'].append(row);save()
        if args.execute:
            assert TEMP.resolve()==TEMP.absolute() and TEMP.parent==Path(os.environ['LOCALAPPDATA'])/'Temp'
            shutil.rmtree(TEMP);assert not TEMP.exists();r['deleted_temp_bytes']=m['reclaimable_data_bytes'];row['status']='deleted';row['after']=free();save()
            report('已提交',f"空间修复：删11-17后无写入的VS安装解包临时目录{TEMP}，178文件逐一独占探针通过、无进程/链接/Git；释放估计{m['reclaimable_data_bytes']/2**30:.4f}GiB；C/D/E={row['after']}；证据={receipt}")
    for src,dst in SOURCES:
        if src.is_junction():
            assert src.resolve()==dst.resolve();continue
        no_links(src);unoccupied(src);before=files(src)
        assert time.time()-max(v[3]/1e9 for v in before.values())>=48*3600,'recent source'
        unique={tuple(v[:2]):v[2] for v in before.values()};need=sum(unique.values())
        resumed_copy=dst.exists()
        assert shutil.disk_usage('D:\\').free-(0 if resumed_copy else need)>=5.2*2**30,'D reserve would fall below5.2GiB'
        assert dst.is_relative_to(DEST)
        if resumed_copy:
            no_links(dst);assert set(files(dst))==set(before),'existing target inventory mismatch'
        row={'source':str(src),'destination':str(dst),'files':len(before),'unique_bytes':need,'source_snapshot':before,'status':'preview'};r['items'].append(row);save()
        if not args.execute:continue
        stage=dst if resumed_copy else dst.with_name(dst.name+'.copying_'+stamp);park=src.with_name(src.name+'.verified_park_'+stamp)
        assert not park.exists();dst.parent.mkdir(parents=True,exist_ok=True)
        if not resumed_copy:
            assert not stage.exists();stage.mkdir()
        hashes={};keepers={};handles=[]
        try:
            # Probe exclusivity first; then deny writers while allowing our copy/SHA readers.
            for rel,meta in before.items():
                with locked(src/rel,True):pass
                handles.append(locked(src/rel,False))
            for rel,meta in before.items():
                source=src/rel;target=stage/rel;target.parent.mkdir(parents=True,exist_ok=True);key=tuple(meta[:2])
                if not resumed_copy:
                    if key in keepers:os.link(keepers[key],target)
                    else:shutil.copy2(source,target);keepers[key]=target
                hashes[rel]=sha(source);assert sha(target)==hashes[rel]
            assert files(src)==before,'source changed during copy';unoccupied(src)
            assert shutil.disk_usage('D:\\').free>=5.2*2**30
            row['all_file_sha256']=hashes;row['SHA256']='PASS';row['status']='copied_verified';save()
            # Windows forbids renaming a directory while any child handle is held,
            # even with FILE_SHARE_DELETE. Release our read locks and recheck.
            for f in handles:f.close()
            handles.clear();assert files(src)==before
            if not resumed_copy:stage.rename(dst)
            src.rename(park)
            command="New-Item -ItemType Junction -Path '"+str(src).replace("'","''")+"' -Target '"+str(dst).replace("'","''")+"' | Out-Null"
            q=subprocess.run(['pwsh','-NoProfile','-NonInteractive','-Command',command],capture_output=True,encoding='utf-8',errors='replace',creationflags=subprocess.CREATE_NO_WINDOW)
            if q.returncode or not src.is_junction() or src.resolve()!=dst.resolve():
                if src.is_junction():os.rmdir(src)
                park.rename(src)
                raise RuntimeError('junction failed; original restored: '+q.stderr)
            assert all((src/rel).stat().st_size==meta[2] for rel,meta in before.items())
            row['alias']='PASS';row['status']='alias_verified';save()
        finally:
            for f in handles:f.close()
        # Exact parked original only, after source/target SHA and alias checks.
        assert park.parent==src.parent and park.name==src.name+'.verified_park_'+stamp and park.resolve()==park.absolute()
        assert files(park)==before
        shutil.rmtree(park);assert not park.exists()
        row.update(status='relocated',after=free());save()
        report('已提交',f"空间修复无损迁移{src}到{dst}，{len(before)}文件逐项SHA/源未变/原路径junction验证PASS，才删除原盘校验副本；源盘腾出估计{need/2**30:.4f}GiB（迁移非总删除）；C/D/E={row['after']}；证据={receipt}")
    r.update(after=free(),finished=dt.datetime.now().astimezone().isoformat());save()
    print(json.dumps({'receipt':str(receipt),'free':r['after'],'deleted_temp_GiB':r['deleted_temp_bytes']/2**30,'relocated':sum(x['status']=='relocated' for x in r['items'])},ensure_ascii=False))

if __name__=='__main__':main()
