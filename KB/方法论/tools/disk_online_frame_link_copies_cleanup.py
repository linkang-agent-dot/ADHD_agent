"""09:24 exact same-object online PNG encoding copies; fixed plan, default dry-run."""
import argparse, collections, datetime as dt, json
from pathlib import Path
from disk_render_emergency_cleanup import census, free
from disk_ffmpeg_hardlink_dedupe import locked, no_links
from disk_specialist_approved_cleanup import processes
from disk_render_build_cache_cleanup import report

OUT=Path(r'D:\CodexEvidence\DiskCleanup_01a1f7eb')
ROOTS=[Path(r'D:\CompetitorRender\LWLight_01a1f6a7_20261120'),Path(r'D:\CompetitorRender\SSHard15_01a1f6a7_20261120')]

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--execute',action='store_true');args=ap.parse_args()
    plan=OUT/'D已上线原帧_剩余编码硬链接副本_计划_20261121_0924.json';d=json.loads(plan.read_text(encoding='utf-8'))
    counts=collections.Counter(tuple(x['identity'][:2]) for x in d['items'])
    rows=[x for x in d['items'] if counts[tuple(x['identity'][:2])]==x['nlink']]
    procs=processes();assert not any(str(root).lower() in cmd for root in ROOTS for _,_,cmd in procs),'root occupied'
    selected={x['path'] for x in rows}
    snapshot={str(p):[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns] for root in ROOTS for p,s in census(root)[0] if str(p) not in selected}
    r={'at':dt.datetime.now().astimezone().isoformat(),'execute':args.execute,'authority':'Leader09:24 exact online original/render frame object copies, same file ID/size/mtime as verified native leaves','source_plan':str(plan),'before':free(),'items':[],'released_bytes':0}
    receipt=OUT/('D已上线原帧_编码副本执行_'+dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.json')
    for row in rows:
        p=Path(row['path']);assert any(p.is_relative_to(root) for root in ROOTS) and p.suffix.lower()=='.png' and row['id'] in p.parts;no_links(p)
        result={**row,'status':'dry_run'};r['items'].append(result)
        if args.execute:
            with locked(p,True):
                s=p.lstat();assert [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns]==row['identity']
            current=p.lstat();assert (current.st_ino,current.st_size,current.st_mtime_ns)==(s.st_ino,s.st_size,s.st_mtime_ns)
            p.unlink();n=s.st_size if s.st_nlink==1 else 0;r['released_bytes']+=n;result.update(status='deleted',released_bytes=n)
        receipt.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
    observed={str(p):[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns] for root in ROOTS for p,s in census(root)[0] if str(p) in snapshot}
    assert observed==snapshot
    r.update(outside_selected='PASS',after=free());receipt.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
    if args.execute:report('已提交',f"09:24已上线编码原帧同NTFS对象副本清{len(rows)}路径，释放{r['released_bytes']/2**30:.4f}GiB，其他文件元数据PASS；零回收的外部共享对象继续保留；C/D/E={r['after']}；证据={receipt}")
    print(json.dumps({'receipt':str(receipt),'paths':len(rows),'released_GiB':r['released_bytes']/2**30,'free':r['after']},ensure_ascii=False))

if __name__=='__main__':main()
