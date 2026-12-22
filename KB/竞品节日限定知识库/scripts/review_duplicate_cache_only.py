"""Read-only refresh of the existing 896-duplicate proposal; never delete or move anything."""
import hashlib,json,shutil
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;CASE=ROOT/'美术资产/LA_真机展示/原客户端续取证';CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
manifest=CASE/'重复回收缓存_保留删除清单.json';raw=manifest.read_bytes();plan=json.loads(raw)
scope=Path(plan['scope']).resolve(strict=True);kept=[Path(p).resolve(strict=True) for p in plan['keep_dirs']]
assert all(p.is_relative_to(scope) for p in kept) and len(kept)==42
active_files=[CACHE/'native_appearance_overlays.json',ROOT/'美术资产/八款游戏皮肤索引.json',ROOT/'美术资产/资产索引.json']+list(CASE.glob('原客户端实拍_*.json'))+list(CASE.glob('原客户端截图_*.json'))
references=set()
def walk(value):
    if isinstance(value,str) and value.lower().startswith('d:'):
        try:p=Path(value).resolve()
        except (OSError,ValueError):return
        if p.is_relative_to(scope):references.add(p)
    elif isinstance(value,dict):
        for k,v in value.items():walk(k);walk(v)
    elif isinstance(value,list):
        for v in value:walk(v)
for p in active_files:
    assert p.is_file(),p
    walk(json.loads(p.read_text(encoding='utf-8')))
cache={}
def digest(p):
    stat=p.stat();key=(str(p),stat.st_size,stat.st_mtime_ns)
    if key not in cache:cache[key]=hashlib.sha256(p.read_bytes()).hexdigest()
    return cache[key]
approved=[];blocked=[];inode_groups={};files_checked=0
for entry in plan['delete_dirs']:
    target=Path(entry['path']);original=Path(entry['verified_identical_to_kept'])
    try:
        target=target.resolve(strict=True);original=original.resolve(strict=True)
        assert target.is_relative_to(scope) and original in kept and target!=original
        assert not target.is_symlink() and not target.is_junction()
        assert not any(k.is_relative_to(target) or target.is_relative_to(k) for k in kept)
        hits=[str(p) for p in references if p.is_relative_to(target)];assert not hits,'current reference: '+str(hits[:2])
        actual={str(p.relative_to(target)).replace('\\','/') for p in target.rglob('*') if p.is_file()}
        expected={f['relative_path'].replace('\\','/') for f in entry['file_sha_proof']};assert actual==expected
        size=0;pending=[]
        for f in entry['file_sha_proof']:
            p=target/f['relative_path'];q=original/f['relative_path'];assert not p.is_symlink()
            assert digest(p)==digest(q)==f['sha256']==f['kept_original_sha256']
            stat=p.stat();size+=stat.st_size;files_checked+=1;pending.append((stat.st_dev,stat.st_ino,stat.st_nlink,stat.st_size))
        assert size==entry['bytes'] and len(actual)==entry['file_count']
        approved.append({'path':str(target),'keep_original':str(original),'files':len(actual),'bytes':size,'fresh_hash_match':True,'current_reference_collision':False})
        for dev,ino,links,size in pending:
            g=inode_groups.setdefault((dev,ino),{'links':links,'size':size,'selected':0});g['selected']+=1
    except (AssertionError,OSError) as error:blocked.append({'path':str(target),'reason':str(error)})
physical=sum(g['size'] for g in inode_groups.values() if g['selected']>=g['links'])
out=CASE/'重复缓存896_当前只读复核_20261119.json';data={'at':datetime.now().astimezone().isoformat(),'action':'read_only_no_deletion_performed','requires_explicit_user_approval':True,'source_manifest':str(manifest),'source_manifest_sha256':hashlib.sha256(raw).hexdigest(),'scope':str(scope),'keep_dirs':list(map(str,kept)),'proposed_delete_dirs':approved,'blocked':blocked,'files_freshly_checked':files_checked,'logical_bytes':sum(r['bytes'] for r in approved),'estimated_physical_reclaim_bytes':physical,'estimated_physical_reclaim_gib':physical/2**30,'current_active_files_checked':len(active_files),'current_references_in_scope':len(references),'d_free_gib':shutil.disk_usage('D:/').free/2**30,'before_any_approved_deletion':'Recheck unchanged manifest, current references, every byte hash and absolute scope; never remove original42 or other cache paths.'}
out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
md=CASE/'重复缓存896_保留删除清单_20261119.md'
md.write_text(f'''# 重复缓存保留/删除提案（未执行）

当前D盘余{data['d_free_gib']:.3f}GiB，低于5GiB，已停新渲染和取源下载。

| 处理 | 范围 | 数量 | 依据 |
|---|---|---:|---|
| 保留 | 原始job结果目录 | {len(kept)} | 全部原件保留，来源与内容未改 |
| 拟删除，须用户批准 | 已确认与对应原件逐文件相同的回收副本 | {len(approved)}目录/{files_checked}文件 | 本轮逐字节SHA重核、绝对路径在指定scope内、当前引用无碰撞 |
| 不处理 | 原资源GIF、MP4、原bundle、DW候选、其它缓存、项目仓 | 全部 | 不在此提案范围 |
| 阻止删除 | 内容变化、缺件、当前引用等 | {len(blocked)}目录 | 详见完整JSON |

预计释放{physical/2**30:.3f}GiB（检查hardlink计数后的物理估算）；只提出方案，尚未删除。

指定scope：`{scope}`。

[完整42份保留路径、逐项副本路径与字节数、阻止项及本轮校验](重复缓存896_当前只读复核_20261119.json)。原始逐文件SHA清单仍保留在[原清单](重复回收缓存_保留删除清单.json)，本轮source manifest SHA=`{data['source_manifest_sha256']}`。

依据用户此前“删除先确认”及“896份重复目录未获删除授权不删”的边界，只有明确批准后才执行；执行前再次重核，绝不删除42份原件。
''',encoding='utf-8')
print(json.dumps({'proposal':str(md),'keep':len(kept),'proposed_dirs':len(approved),'files':files_checked,'blocked':len(blocked),'physical_gib':round(physical/2**30,3),'deleted':0},ensure_ascii=False))
