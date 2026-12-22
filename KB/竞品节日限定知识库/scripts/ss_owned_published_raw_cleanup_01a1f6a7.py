"""User-forwarded14:49 authorization: own SS40 published raw frames/ZIP only; preserve final media/source."""
import argparse,hashlib,importlib.util,json,stat,sys,time,shutil
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('--execute',action='store_true');args=ap.parse_args()
TOOLS=Path('C:/ADHD_agent/KB/方法论/tools');sys.path.insert(0,str(TOOLS))
spec=importlib.util.spec_from_file_location('_published_raw_rules',TOOLS/'disk_render_emergency_cleanup.py');rules=importlib.util.module_from_spec(spec);spec.loader.exec_module(rules)
ROOT=Path('E:/CompetitorRender/SS_01a1f6a7_20261120')
A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_01a1f6a7'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
own=set(read(A/'40款_状态汇总.json')['all40_ids']);assert len(own)==40
assert ROOT.is_dir() and ROOT.resolve()==ROOT.absolute()
for p in [ROOT,*ROOT.parents]:assert not p.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
out=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/SS已上线原帧清理')/datetime.now().strftime('%Y%m%d_%H%M%S_%f');out.mkdir(parents=True)
before=rules.free();ids,bindings,proof=rules.index();allowed=own&set(ids['SS']);bindings=[b for b in bindings if b['id'] in allowed]
assert allowed==own and {b['id'] for b in bindings}==own,'All40 exact published versions must be bound before cleanup'
(out/'上线依据.json').write_text(json.dumps({'approved_and_published_own_ids':sorted(allowed),'own40':sorted(own),'proofs':proof,'bindings':bindings},ensure_ascii=False,indent=2),encoding='utf-8')
procs=rules.processes();busy=[{'pid':pid,'name':name,'command':cmd} for pid,name,cmd in procs if str(ROOT).lower() in cmd.lower()]
assert not busy, 'Own SS root has active process; do not clean while writing'
files,links=rules.census(ROOT);selected={};retained={}
for p,s in files:
    assert p.resolve().is_relative_to(ROOT)
    item=rules.classify(p,ROOT,allowed,bindings,'E')
    if item and time.time()-s.st_mtime>=1800:
        assert item['id'] in own and item['id'] in allowed and item.get('binding')
        assert item['kind'] in ['png_sequence','raw_zip']
        selected[str(p)]={**item,'bytes':s.st_size,'inode':s.st_ino,'mtime_ns':s.st_mtime_ns,'links':s.st_nlink}
    else:retained[str(p)]=[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns]
plan={'at':datetime.now().astimezone().isoformat(),'authorization':'User-forwarded leader14:49: SS40 approved; only own exact published versions raw frames/PNG ZIP on E may be removed; preserve GIF/MP4/manifests/JSON/contact/source bundles; archive on D if needed',
      'root':str(ROOT),'execute':args.execute,'eligible_own_online_ids':sorted(allowed),'delete_ids':sorted({r['id'] for r in selected.values()}),
      'files':selected,'retained_files':len(retained),'retained_file_snapshot':'保留文件属性.json','links_before':links,'before_free_GiB':before,
      'not_authorized_by_this_run':['Unity Library/Temp build caches','tools/wheels/APKs','any other owner root','any source bundle','unpublished or unapproved raw files'],
      'files_written_to_E':False}
(out/'执行前清单.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
(out/'保留文件属性.json').write_text(json.dumps(retained,ensure_ascii=False),encoding='utf-8')
deleted=[];failures=[];released=0
if args.execute:
    with (out/'已删除逐文件.jsonl').open('w',encoding='utf-8') as journal:
        for path,row in selected.items():
            p=Path(path)
            try:
                current=p.lstat();assert p.resolve().is_relative_to(ROOT) and not current.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
                assert (current.st_ino,current.st_size,current.st_mtime_ns)==(row['inode'],row['bytes'],row['mtime_ns'])
                # Delete only these exact leaves, never directories or shell-expanded paths.
                p.unlink();released+=current.st_size if current.st_nlink==1 else 0
                deleted.append({'path':path,'id':row['id'],'kind':row['kind'],'bytes':row['bytes']});journal.write(json.dumps(deleted[-1],ensure_ascii=False)+'\n');journal.flush()
            except Exception as ex:failures.append({'path':path,'error':str(ex)})
after_files,after_links=rules.census(ROOT);observed={str(p):[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns] for p,s in after_files}
changed=[p for p,v in retained.items() if observed.get(p)!=v]
assert not changed and links==after_links,'Retained files or links changed; inspect before declaring completion'
result={'at':datetime.now().astimezone().isoformat(),'execute':args.execute,'root':str(ROOT),'deleted_files':len(deleted),'deleted_ids':sorted({r['id'] for r in deleted}),
        'deleted_logical_GiB':round(sum(r['bytes'] for r in deleted)/2**30,6),'released_content_GiB_estimate':round(released/2**30,6),
        'before_free_GiB':before,'after_free_GiB':rules.free(),'retained_files_verified_unchanged':len(retained),'retained_links_unchanged':True,
        'failures':failures,'current_missing_raw_files_may_have_prior_authorized_cleanup_receipts':True,'files_written_to_E':False,'directories_deleted':False,
        'receipt':str(out/'执行回执.json')}
(out/'执行回执.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
