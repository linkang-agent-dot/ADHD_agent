"""Only the two exact archives approved by leader18:47; default read-only."""
import argparse, collections, datetime as dt, json, os, shutil, stat, subprocess, sys, time
from pathlib import Path
import disk_cleanup as engine
from disk_specialist_approved_cleanup import processes, sentinel
from disk_ffmpeg_hardlink_dedupe import locked

HERE=Path(__file__).parent
OUT=Path(r'C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口')
TARGETS=[r'D:\CodexEvidence\AutoCleanupRecovery',r'D:\_claude_archive']
KEEP=[r'D:\X3MainInflightPatch_01a1a18e_20261105_1231',r'D:\X3InflightPatchScratch_01a1a18e_20261105_1231',r'D:\X3MainFreeze_01a1a18e_20261105_1648',r'D:\X3MainRollbackFixture_01a1a18e_20261105_1405',r'D:\X3MainRollbackFixture_01a1a18e_20261105_1415_v2',r'D:\X3MainRollbackFixture_01a1a18e_20261105_1440_v3',r'E:\x3-lfs-store',r'C:\x3-project',r'D:\x3wt_parked']
def free():return {d:round(shutil.disk_usage(d+':\\').free/2**30,4) for d in 'CDE'}
def inspect(name):
    root=Path(name)
    assert name in TARGETS and root.is_absolute() and root.anchor=='D:\\'
    for p in [root,*root.parents]:
        if p.exists():assert not p.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT,str(p)
    assert root.resolve()==root.absolute()
    row={'path':name,'exists':root.exists(),'status':'absent','files':0,'logical_bytes':0,'reclaimable_data_bytes':0,'newest':0,'links':[]}
    if not root.exists():return row
    counts=collections.Counter(); ids={}; stack=[root]
    while stack:
        p=stack.pop(); s=p.lstat()
        if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            row['links'].append({'path':str(p),'target_before':sentinel(os.path.realpath(p))});continue
        if stat.S_ISDIR(s.st_mode):stack.extend(p.iterdir());continue
        row['files']+=1;row['logical_bytes']+=s.st_size;row['newest']=max(row['newest'],s.st_mtime)
        key=(s.st_dev,s.st_ino);counts[key]+=1;ids[key]=(s.st_nlink,s.st_size)
        # Deny existing readers/writers, mapped executables and open evidence.
        with locked(p,True):pass
    row['reclaimable_data_bytes']=sum(size for k,(n,size) in ids.items() if counts[k]==n)
    row['newest_iso']=dt.datetime.fromtimestamp(row['newest']).astimezone().isoformat()
    row['occupied']=[{'pid':pid,'name':n} for pid,n,cmd in processes() if engine.norm(name) in cmd]
    row['status']='ready'
    if row['occupied']:row['status']='skip_occupied'
    if time.time()-row['newest']<1800:row['status']='skip_recent_write'
    return row
def report(status,msg):
    r=subprocess.run([sys.executable,'-X','utf8',r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session','01a1f7eb-1d55-7731-937f-cadfe60351f4','--status',status,'--msg',msg],capture_output=True,encoding='utf-8',errors='replace',creationflags=subprocess.CREATE_NO_WINDOW)
    if r.returncode:raise RuntimeError(r.stdout+r.stderr)
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--execute',action='store_true');args=ap.parse_args()
    if args.execute:
        print(json.dumps({'status':'CANCELED','authority':'Leader18:57 confirmed both roots deleted directly by leader; old22:40 dispatch void','deleted_by_this_run':0},ensure_ascii=False))
        return 0
    rules=engine.load_rules(str(HERE/'disk_cleanup_specialist_rules.py'))
    # Instance-only narrow exception; scheduled/global protections remain intact.
    rules.PROTECT=dict(rules.PROTECT)
    rules.PROTECT['never_touch']=[p for p in rules.PROTECT['never_touch'] if engine.norm(p) not in {engine.norm(t) for t in TARGETS}]
    rc,wt,err=engine.git(rules.X3_REPO,'worktree','list','--porcelain');assert rc==0,err
    registered=[engine.norm(line[9:]) for line in wt.splitlines() if line.startswith('worktree ')]
    receipt={'at':dt.datetime.now().astimezone().isoformat(),'execute':args.execute,'authority':'Leader18:47 user approved both exact archive roots; Nov5 rollback roots not approved','before':free(),'protected_before':[sentinel(p) for p in KEEP],'items':[],'log':[],'released_bytes':0}
    output=OUT/('已批恢复与会话归档_'+dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'_'+str(os.getpid())+'.json')
    def save():output.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    save()
    for name in TARGETS:
        row={'path':name,'status':'not_started'};receipt['items'].append(row)
        try:
            assert not any(engine.inside(w,name) for w in registered),'registered worktree inside approved root'
            row.update(inspect(name));save()
            if args.execute and row['status']=='ready':
                row['before_free']=free()
                engine.safe_delete(name,rules,receipt['log'])
                assert not os.path.lexists(name)
                row['links_after']=[sentinel(q['target_before']['path']) for q in row['links']]
                assert row['links_after']==[q['target_before'] for q in row['links']],'junction target changed'
                assert receipt['protected_before']==[sentinel(p) for p in KEEP],'protected root changed'
                row.update(status='deleted',after_free=free())
                receipt['released_bytes']+=row['reclaimable_data_bytes'];save()
                report('已提交',f"已批归档删除{name}：{row['files']}文件，逻辑{row['logical_bytes']/2**30:.4f}GiB，NTFS可回收数据估计{row['reclaimable_data_bytes']/2**30:.4f}GiB；先拆{len(row['links'])}个junction/symlink、外部目标及11-05根未变。C/D/E={row['after_free']}；证据={output}；继续下一组/30分钟巡检。")
            elif args.execute:
                report('阻塞' if row['status'].startswith('skip') else '已提交',f"已批归档{name}本次状态{row['status']}，未删除；证据={output}；C/D/E={free()}")
        except Exception as e:
            row.update(status='blocked',error=str(e));save()
            report('阻塞',f"已批归档{name}复核/清理停止：{e}；不扩大范围；证据={output}；C/D/E={free()}")
        finally:save()
    receipt['protected_after']=[sentinel(p) for p in KEEP]
    receipt['protected_check']='PASS' if receipt['protected_after']==receipt['protected_before'] else 'FAIL'
    receipt['after']=free();save()
    print(json.dumps({'receipt':str(output),'items':[{k:r.get(k) for k in ('path','status','files','reclaimable_data_bytes','error')} for r in receipt['items']],'released_GiB':receipt['released_bytes']/2**30,'free':receipt['after'],'protected_check':receipt['protected_check']},ensure_ascii=False),flush=True)
    assert receipt['protected_check']=='PASS'
    return 0 if all(r['status'] in ('deleted','absent','ready') for r in receipt['items']) else 1
if __name__=='__main__':raise SystemExit(main())
