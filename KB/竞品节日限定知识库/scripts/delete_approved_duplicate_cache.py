"""Execute only the explicitly authorized 896-copy proposal with fresh per-target checks."""
import argparse,hashlib,json,os,shutil,sys
from datetime import datetime
from pathlib import Path
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
import disk_cleanup as cleanup
ROOT=Path(__file__).resolve().parent.parent;CASE=ROOT/'美术资产/LA_真机展示/原客户端续取证'
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
SCOPE=Path(r'D:\gamelab_cache\la_device_presentation_20261117\original_continue\results')
EXPECTED='b3e63aebc43e8e4e950518271bfbdea8a1b38776f31bd99427ef8f2cc53c1075'
ap=argparse.ArgumentParser();ap.add_argument('--execute',action='store_true');ap.add_argument('--authorization',required=True);a=ap.parse_args()
manifest=CASE/'重复回收缓存_保留删除清单.json';raw=manifest.read_bytes();assert hashlib.sha256(raw).hexdigest()==EXPECTED
plan=json.loads(raw);assert Path(plan['scope'])==SCOPE and len(plan['keep_dirs'])==42 and len(plan['delete_dirs'])==896
scope=SCOPE.resolve(strict=True);kept={Path(p).resolve(strict=True) for p in plan['keep_dirs']}
assert len(kept)==42 and all(p.is_relative_to(scope) for p in kept)
fresh=json.loads((CASE/'重复缓存896_当前只读复核_20261119.json').read_text(encoding='utf-8'))
assert fresh['source_manifest_sha256']==EXPECTED
assert (datetime.now().astimezone()-datetime.fromisoformat(fresh['at'])).total_seconds()<1800
fresh_paths={Path(e['path']) for e in fresh['proposed_delete_dirs']}
references=set()
def walk(v):
    if isinstance(v,str) and v.lower().startswith('d:'):
        try:p=Path(v).resolve()
        except (OSError,ValueError):return
        if p.is_relative_to(scope):references.add(p)
    elif isinstance(v,dict):
        for k,x in v.items():walk(k);walk(x)
    elif isinstance(v,list):
        for x in v:walk(x)
files=[CACHE/'native_appearance_overlays.json',ROOT/'美术资产/八款游戏皮肤索引.json',ROOT/'美术资产/资产索引.json']+list(CASE.glob('原客户端实拍_*.json'))+list(CASE.glob('原客户端截图_*.json'))
for p in files:walk(json.loads(p.read_text(encoding='utf-8')))
rules=cleanup.load_rules();owner=cleanup.Ctx(rules,live=False);owner._load_owner_files()
assert not owner.notes,owner.notes
digest_cache={}
def digest(p):
    st=p.stat();key=(str(p),st.st_size,st.st_mtime_ns)
    if key not in digest_cache:
        h=hashlib.sha256()
        with p.open('rb') as f:
            for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
        assert p.stat().st_mtime_ns==st.st_mtime_ns,'file changed while hashing'
        digest_cache[key]=h.hexdigest()
    return digest_cache[key]
def ensure_plain(p):
    assert p.is_absolute() and p.resolve(strict=True).is_relative_to(scope)
    for node in [p,*p.parents]:
        assert not cleanup.is_reparse(os.lstat(node)),str(node)+' changed to reparse point'
        if node==scope:break
    meta=cleanup.walk_meta(str(p));assert not meta['reparse'] and not meta['errors'],'links or unreadable files appeared'
    return meta
original_hashes={}
for original in kept:
    ensure_plain(original)
    original_hashes[str(original)]={str(p.relative_to(original)):digest(p) for p in original.rglob('*') if p.is_file()}
stamp=datetime.now().astimezone();before=shutil.disk_usage('D:/').free
tag=stamp.strftime('%Y%m%d_%H%M%S');receipt=CASE/('重复缓存896_删除回执_'+tag+'.json');journal=receipt.with_suffix('.jsonl')
done=[];skipped=[];logs=[]
for entry in plan['delete_dirs']:
    target=Path(entry['path']);original=Path(entry['verified_identical_to_kept'])
    try:
        assert target in fresh_paths,'not in fresh safe proposal'
        assert target.is_absolute() and original.resolve(strict=True) in kept
        meta=ensure_plain(target);resolved=target.resolve(strict=True)
        assert resolved!=scope and all(not resolved.is_relative_to(k) and not k.is_relative_to(resolved) for k in kept)
        assert not any(p.is_relative_to(resolved) for p in references),'current reference appeared'
        assert not any(cleanup.inside(str(resolved),p) or cleanup.inside(p,str(resolved)) for p in owner.mentions),'shared Unity ownership collision'
        expected={f['relative_path'].replace('\\','/'):f for f in entry['file_sha_proof']}
        actual={p.relative_to(target).as_posix():p for p in target.rglob('*') if p.is_file()}
        assert actual.keys()==expected.keys() and len(actual)==entry['file_count']
        stats={}
        for rel,p in actual.items():
            q=original/rel;proof=expected[rel]
            assert p.resolve().is_relative_to(resolved) and q.resolve().is_relative_to(original.resolve())
            assert digest(p)==digest(q)==proof['sha256']==proof['kept_original_sha256'],'content SHA changed'
            st=p.stat();stats[p]=(st.st_size,st.st_mtime_ns)
        assert sum(s[0] for s in stats.values())==entry['bytes']==meta['bytes']
        assert all((p.stat().st_size,p.stat().st_mtime_ns)==st for p,st in stats.items()),'file changed after hashing'
        assert hashlib.sha256(manifest.read_bytes()).hexdigest()==EXPECTED,'authorization manifest changed'
        if a.execute:cleanup.safe_delete(str(target),rules,logs)
        assert not a.execute or not target.exists(),'target remains'
        item={'path':str(target),'bytes':entry['bytes'],'files':len(actual),'result':'deleted' if a.execute else 'dry_run'};done.append(item)
    except (AssertionError,OSError,cleanup.Refuse) as e:
        item={'path':str(target),'result':'skipped','reason':str(e)};skipped.append(item)
    with journal.open('a',encoding='utf-8') as f:f.write(json.dumps(item,ensure_ascii=False)+'\n')
    if len(done)%200==0:print(json.dumps({'processed':len(done)+len(skipped),'deleted':len(done) if a.execute else 0,'skipped':len(skipped)}),flush=True)
for path,proof in original_hashes.items():
    p=Path(path);assert p.is_dir() and {str(f.relative_to(p)):digest(f) for f in p.rglob('*') if f.is_file()}==proof,'original changed: '+path
after=shutil.disk_usage('D:/').free
data={'started_at':stamp.isoformat(),'finished_at':datetime.now().astimezone().isoformat(),'authorization':a.authorization,'execute':a.execute,'scope':str(scope),'manifest_sha256':EXPECTED,'deleted_dirs':len(done) if a.execute else 0,'skipped_dirs':len(skipped),'deleted_files':sum(r['files'] for r in done) if a.execute else 0,'deleted_logical_bytes':sum(r['bytes'] for r in done) if a.execute else 0,'d_free_before_bytes':before,'d_free_after_bytes':after,'observed_free_delta_bytes':after-before,'original_dirs_preserved':42,'original_content_after_check':'PASS','deleted':done,'skipped':skipped,'safe_delete_log':logs,'journal':str(journal)}
receipt.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
receipt.with_suffix('.md').write_text(f"# 896副本删除回执\n\n授权：{a.authorization}\n\n实删{data['deleted_dirs']}目录/{data['deleted_files']}文件；跳过{len(skipped)}目录。42份原件逐文件复核保留PASS。\n\nD盘：{before/2**30:.3f} → {after/2**30:.3f} GiB；观测净释放{(after-before)/2**30:.3f} GiB，实际删文件逻辑体积{data['deleted_logical_bytes']/2**30:.3f} GiB。净余量受其他进程同时写盘影响。\n\n[逐项结果与跳过原因]({receipt.name})。删除调用既有disk_cleanup.safe_delete，逐项复核SHA、引用、边界和链接，未改其他路径。\n",encoding='utf-8')
print(json.dumps({'receipt':str(receipt),'deleted_dirs':data['deleted_dirs'],'skipped_dirs':len(skipped),'originals':42,'before_gib':round(before/2**30,3),'after_gib':round(after/2**30,3),'observed_reclaimed_gib':round((after-before)/2**30,3)},ensure_ascii=False))
