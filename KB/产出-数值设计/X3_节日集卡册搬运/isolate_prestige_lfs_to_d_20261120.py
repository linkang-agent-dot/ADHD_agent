"""Route only this session's worktrees to D. No shared-cache deletion, migration, or main-repo config writes."""
from pathlib import Path
import subprocess,json,hashlib,shutil
from datetime import datetime
out=Path(__file__).parent/'续册开发_20261120/E盘停写_20261120';out.mkdir(exist_ok=True)
main=Path(r'C:\x3-project');common=main/'.git/config';before=common.read_bytes()
cache=Path(r'D:\x3-lfs-cardbook-20261120');cache.mkdir(exist_ok=True)
result={}
for name in ['cardbook-prestige-20261120','cardbook-prestige-master-20261120']:
    w=Path(r'D:\X3Worktrees')/name
    def git(*a):return subprocess.check_output(['git','-C',str(w),*a]).decode('utf-8').strip()
    assert git('config','--get','extensions.worktreeConfig')=='true'
    branch=git('branch','--show-current');assert branch=='feature/'+name
    old=git('config','--show-origin','--get','lfs.storage')
    cfg=Path(git('rev-parse','--absolute-git-dir'))/'config.worktree'
    backup=out/(name+'-config.worktree.before')
    # Preserve the original scoped config once, without exposing config contents in reports.
    if cfg.is_file() and not backup.exists():shutil.copyfile(cfg,backup)
    subprocess.run(['git','-C',str(w),'config','--worktree','lfs.storage',cache.as_posix()],check=True)
    new=git('config','--show-origin','--get','lfs.storage')
    assert new.split('\t')[-1]==cache.as_posix()
    assert 'config.worktree' in new
    result[name]={'branch':branch,'before':old,'after':new,'scope':'worktree only'}
assert common.read_bytes()==before,'Shared repository config unexpectedly changed'
main_storage=subprocess.check_output(['git','-C',str(main),'config','--get','lfs.storage'],text=True).strip()
assert main_storage.replace('\\','/').lower()=='e:/x3-lfs-store'
report={'at':datetime.now().isoformat(),'E_active_render_export_directories':[],'E_active_render_export_bytes':0,
 'E_own_cleanup_candidates':[],'E_shared_lfs_store':'E:/x3-lfs-store','shared_lfs_store_deleted_or_moved':False,
 'new_own_lfs_cache':str(cache),'worktrees':result,'main_lfs_storage_unchanged':main_storage,'shared_config_sha256':hashlib.sha256(before).hexdigest(),
 'disk_free_bytes':{d:shutil.disk_usage(d+':/').free for d in ['D','E']},
 'note':'No current session renderer/exporter process found. Existing runtime/export/build outputs are on D. No E files deleted or moved. Old E-owned competitors shown in inventory belong to other UUIDs, not this session.'}
(out/'停写与缓存隔离回执.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
