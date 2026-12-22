"""03:55 approved published LW encode tools: inode-aware same-SHA hardlinks."""
import datetime as dt,json,os,sys,time
from pathlib import Path
from disk_ffmpeg_hardlink_dedupe import locked,digest,no_links,newest
from disk_render_emergency_cleanup import census,free
from disk_specialist_approved_cleanup import processes
import disk_cleanup as engine

OUT=Path(r'D:\CodexEvidence\DiskCleanup_01a1f7eb');ROOT=Path(r'E:\CompetitorRender\LWLight_01a1f6a7_20261120')
def main():
    plan=json.loads((OUT/'LW工具去重_已上线版本计划_20261121.json').read_text(encoding='utf-8'));groups=plan['groups'];assert len({r['sha256'] for r in groups})==1
    canonical=max(groups,key=lambda r:r['outside_selected_links']);keeper=Path(canonical['paths'][0]);no_links(keeper)
    targets=[(Path(p),g) for g in groups if g is not canonical for p in g['paths']]
    snapshot={str(p):[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns] for p,s in census(ROOT)[0] if p not in {t[0] for t in targets}}
    stamp=dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'_'+str(os.getpid());out=OUT/('LW已上线重复工具硬链_'+stamp+'.json');result={'at':dt.datetime.now().astimezone().isoformat(),'authority':'Leader03:55 permits duplicate encode tools for exact online versions','source_plan':'LW工具去重_已上线版本计划_20261121.json','keeper':str(keeper),'items':[],'released_bytes':0,'before':free()}
    def save():out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    with locked(keeper,False) as kf:
        assert digest(kf)==canonical['sha256']
        for p,g in targets:
            row={'path':str(p)};result['items'].append(row);tmp=p.with_name('ffmpeg.exe.hardlink_'+stamp)
            try:
                assert p.is_relative_to(ROOT) and p.name=='ffmpeg.exe' and p.parent.name=='tools' and p.parent.parent.parent.name=='encode_inputs';no_links(p)
                if os.path.samefile(p,keeper):row['status']='already_linked';continue
                assert time.time()-newest(p.parent.parent)>=1800,'recent encode input'
                assert not any(str(p.parent.parent).lower() in cmd for pid,name,cmd in processes()),'process references encode input'
                with locked(p,True):
                    s=p.lstat();assert [s.st_dev,s.st_ino]==g['identity'] and s.st_size==g['bytes'] and s.st_mtime_ns==g['mtime_ns'],'original verified object changed'
                current=p.lstat();assert (current.st_dev,current.st_ino,current.st_size,current.st_mtime_ns)==(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
                os.link(keeper,tmp);os.replace(tmp,p);assert os.path.samefile(p,keeper)
                n=s.st_size if s.st_nlink==1 else 0;result['released_bytes']+=n;row.update(status='linked',released_bytes=n)
            except Exception as e:row.update(status='preserved',reason=str(e))
            finally:
                if tmp.exists():tmp.unlink()
                save()
        kf.seek(0);assert digest(kf)==canonical['sha256']
    after={str(p):[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns] for p,s in census(ROOT)[0] if str(p) in snapshot};assert after==snapshot,'files outside selected tool paths changed'
    result.update(verified=True,outside_selected_tool_metadata='PASS',after=free());save()
    msg=f"03:55已批LW重复工具：{sum(r['status']=='linked' for r in result['items'])}路径改同SHA硬链接，原路径和字节保留；NTFS实际可回收数据估计{result['released_bytes']/2**30:.4f}GiB，其他非工具文件元数据PASS；C/D/E={result['after']}；证据={out}"
    rc,stdout,err=engine.run([sys.executable,'-X','utf8',r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session','01a1f7eb-1d55-7731-937f-cadfe60351f4','--status','已提交','--msg',msg],timeout=30);assert rc==0,stdout+err
    print(json.dumps({'receipt':str(out),'linked':sum(r['status']=='linked' for r in result['items']),'released_GiB':result['released_bytes']/2**30,'free':result['after']},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
