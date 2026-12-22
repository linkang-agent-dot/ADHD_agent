"""Prepare an exact D Library proposal only. Latest raw-frame deletion authorization does not cover this cache."""
import os,json,stat,hashlib,shutil
from pathlib import Path
from datetime import datetime
D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');project=D/'UnityProjectOriginalPreroll';cache=project/'Library';assert cache.is_dir() and cache.resolve().is_relative_to(D.resolve())
rows=[];links=[]
for parent,dirs,files in os.walk(cache,followlinks=False):
    dirs[:]=[x for x in dirs if not (Path(parent)/x).is_junction() and not (Path(parent)/x).is_symlink()]
    for name in files:
        p=Path(parent)/name;s=p.lstat()
        if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:links.append(str(p));continue
        assert p.resolve().is_relative_to(cache.resolve());rows.append({'path':str(p),'bytes':s.st_size,'inode':s.st_ino,'mtime_ns':s.st_mtime_ns,'links':s.st_nlink})
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();apk=project/'outputs_r2/LwCityOriginal.apk';assert sha(apk)=='371f515e5c34c69786626c7501cd92e9e662584137c9483e16ae1790ffa9df51'
proposal={'at':datetime.now().astimezone().isoformat(),'read_only_proposal':True,'approval':'NOT_RECEIVED','delete_executed':False,'target':str(cache),'files':rows,'reparse_files_not_proposed':links,
          'logical_GiB':round(sum(r['bytes'] for r in rows)/2**30,4),'not_guaranteed_reclaim_GiB':True,
          'retain':[str(project/x) for x in ['Assets','Packages','ProjectSettings','outputs','outputs_r2']]+[str(D/'原生束缓存'),str(D/'原作业旧PNG恢复_16024'),str(D/'余19原workspace续查')],
          'APK_SHA256':sha(apk),'reason':'Private build completed and APK/native checks passed. Only rebuildable Library cache proposed; raw-frame-only authorization not expanded.',
          'disk_free_GiB':{x:round(shutil.disk_usage(x+':/').free/2**30,3) for x in ['C','D','E']}}
out=D/'缓存清理提案_待leader批准';out.mkdir(exist_ok=True);p=out/'D私有Library_精确清单.json';p.write_text(json.dumps(proposal,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'proposal':str(p),'target':str(cache),'files':len(rows),'logical_GiB':proposal['logical_GiB'],'free':proposal['disk_free_GiB'],'deleted':False},ensure_ascii=False))
