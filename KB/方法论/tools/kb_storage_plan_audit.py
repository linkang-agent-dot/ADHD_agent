"""Read-only KB size/recent-mtime/intermediate/cold-storage proposal inventory.

No deletions, moves, repository changes or permission changes. FINAL/source
assets, protected knowledge/skills/dispatch and active cases are never proposed
for deletion. Cold storage is preservation via a future approved junction move.
"""
import argparse
import collections
import ctypes
import datetime as dt
import json
import os
from pathlib import Path
import re
import shutil
import stat
import time

PROTECTED_TOP={'codexmemory','codexdispatch','skills','.agents','.claude','.cursor'}
PROTECTED_CASE=re.compile(r'(?i)(4078|20261123|11月黑五|节日集卡册搬运|联盟总动员|钓鱼|勋章回收|T3658|T3712)')
PROTECTED_ART=re.compile(r'(?i)(final|成品|交付|已定稿|最终|sources?|native_inputs|original|原始|原图|素材)')
FRAME=re.compile(r'(?i)^(?:frame|f)?[_-]?\d{3,}\.(?:png|jpe?g)$')
FRAME_DIR=re.compile(r'(?i)(frames?|(^|[_-])raw([_-]|$)|拆帧|review_out)')


def allocation_inventory(roots):
    """Estimate source allocation released if every selected link is relocated.

    Reads metadata only. Destination budget conservatively uses logical bytes;
    external hardlinks are excluded from reclaimable source bytes.
    """
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    get_size=kernel.GetCompressedFileSizeW
    get_size.argtypes=[ctypes.c_wchar_p,ctypes.POINTER(ctypes.c_ulong)]
    get_size.restype=ctypes.c_ulong
    objects={};rows=[];errors=[];links=[]
    for supplied in roots:
        root=Path(supplied).resolve(strict=True)
        count=logical=allocated=0
        stack=[root]
        while stack:
            folder=stack.pop()
            with os.scandir(folder) as entries:
                for entry in entries:
                    try:
                        st=Path(entry.path).lstat()
                        if entry.is_symlink() or stat.S_ISDIR(st.st_mode) and st.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                            links.append(entry.path);continue
                        if stat.S_ISDIR(st.st_mode):stack.append(Path(entry.path));continue
                        if not stat.S_ISREG(st.st_mode):continue
                        high=ctypes.c_ulong(0);ctypes.set_last_error(0)
                        low=get_size('\\\\?\\'+str(Path(entry.path).absolute()),ctypes.byref(high))
                        err=ctypes.get_last_error()
                        if low==0xffffffff and err:raise ctypes.WinError(err)
                        size=(high.value<<32)|low
                        count+=1;logical+=st.st_size;allocated+=size
                        identity=(st.st_dev,st.st_ino)
                        obj=objects.setdefault(identity,{'allocated':size,'links':st.st_nlink,'selected':0,'example':entry.path})
                        obj['selected']+=1
                    except OSError as ex:errors.append({'path':entry.path,'error':str(ex)})
        rows.append({'path':str(root),'files':count,'logical_copy_budget_bytes':logical,'path_allocated_bytes':allocated})
    return {'at':dt.datetime.now().astimezone().isoformat(),'readonly':True,'roots':rows,
            'unique_objects':len(objects),'source_reclaimable_allocated_bytes':sum(o['allocated'] for o in objects.values() if o['selected']>=o['links']),
            'external_hardlinked_objects':[o for o in objects.values() if o['selected']<o['links']],
            'skipped_links':links,'errors':errors,'destination_budget_bytes':sum(r['logical_copy_budget_bytes'] for r in rows)}


def case_key(root, path):
    rel=path.relative_to(root);parts=rel.parts
    if len(parts)<2:return str(root)
    if parts[0]=='KB':
        depth=3
        if len(parts)>3 and parts[2].lower()=='x3':depth=4
        return str(root.joinpath(*parts[:min(depth,len(parts)-1)]))
    if parts[0]=='GRFal返图台账':return str(root.joinpath(*parts[:2]))
    return str(root/parts[0])


def protected(root, path):
    parts=path.relative_to(root).parts
    return (parts and parts[0].lower() in PROTECTED_TOP) or ('KB' in parts and '竞品节日限定知识库' in parts) or bool(PROTECTED_CASE.search(str(path)))


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',required=True)
    ap.add_argument('--output',required=True);ap.add_argument('--frame-days',type=int,default=3)
    ap.add_argument('--allocation-root',action='append',help='Optional metadata-only physical allocation audit; skips full inventory')
    ap.add_argument('--cold-days',type=int,default=60);a=ap.parse_args()
    if a.allocation_root:
        result=allocation_inventory(a.allocation_root)
        Path(a.output).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps(result,ensure_ascii=False),flush=True)
        return
    root=Path(a.root);now=time.time();recent_cut=now-7*86400;frame_cut=now-a.frame_days*86400;cold_cut=now-a.cold_days*86400
    summaries=[];recent=collections.defaultdict(lambda:[0,0,0]);cases={};frames=[];errors=[];links=[];filecount=0
    def walk(folder,depth):
        nonlocal filecount
        total=count=0;newest=0
        try:
            with os.scandir(folder) as entries:
                for e in entries:
                    try:
                        s=e.stat(follow_symlinks=False);p=Path(e.path)
                        if e.is_symlink() or stat.S_ISDIR(s.st_mode) and s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                            links.append(str(p));continue
                        if stat.S_ISDIR(s.st_mode):
                            size,n,t=walk(p,depth+1);total+=size;count+=n;newest=max(newest,t);continue
                        if not stat.S_ISREG(s.st_mode):continue
                        filecount+=1;total+=s.st_size;count+=1;newest=max(newest,s.st_mtime)
                        # .git remains measured, but not mixed into user-content cases.
                        rel=p.relative_to(root)
                        if '.git' in rel.parts:continue
                        key=case_key(root,p);case=cases.setdefault(key,{'path':key,'bytes':0,'files':0,'newest':0,'videos':[],'protected':protected(root,p)})
                        case['bytes']+=s.st_size;case['files']+=1;case['newest']=max(case['newest'],s.st_mtime);case['protected']|=protected(root,p)
                        if recent_cut<=s.st_mtime<=now:
                            recent[key][0]+=s.st_size;recent[key][1]+=1;recent[key][2]=max(recent[key][2],s.st_mtime)
                        if p.suffix.lower() in {'.mp4','.mov','.webm'} and s.st_size>=2**20 and len(case['videos'])<30:
                            case['videos'].append(str(p))
                        if FRAME.fullmatch(p.name) and FRAME_DIR.search(str(p.parent)) and s.st_mtime<frame_cut and not protected(root,p) and not PROTECTED_ART.search(str(p)):
                            frames.append({'path':str(p),'case':key,'bytes':s.st_size,'mtime_ns':s.st_mtime_ns})
                    except OSError as ex:
                        if len(errors)<100:errors.append({'path':e.path,'error':str(ex)})
        except OSError as ex:
            if len(errors)<100:errors.append({'path':str(folder),'error':str(ex)})
        if depth<=3:summaries.append({'path':str(folder),'depth':depth,'bytes':total,'files':count,'newest':newest})
        return total,count,newest
    walk(root,0)
    frame_proposal=[];held_frames=[]
    for row in frames:
        case=cases[row['case']]
        # A file age alone never releases an active case, or proves video finished.
        if not case['protected'] and case['newest']<frame_cut and case['videos']:
            row['video_reference_candidates']=case['videos'];frame_proposal.append(row)
        else:held_frames.append(row)
    def cold_root_is_case(path):
        p=Path(path);parts=p.relative_to(root).parts
        if not p.is_dir():return False
        if parts[0]=='GRFal返图台账':return len(parts)==2
        if parts[0]!='KB' or len(parts)<3:return False
        return len(parts)>=4 if parts[2].lower()=='x3' else True
    cold=[c for c in cases.values() if not c['protected'] and c['newest']<cold_cut and c['bytes']>=50*2**20
          and cold_root_is_case(c['path'])]
    result={'at':dt.datetime.now().astimezone().isoformat(),'readonly':True,'root':str(root),'size_basis':'logical; mtime footprint is not net growth',
            'files':filecount,'directories':sorted(summaries,key=lambda r:-r['bytes']),
            'recent7_top20':[{'path':k,'bytes':v[0],'files':v[1],'newest':v[2]} for k,v in sorted(recent.items(),key=lambda kv:-kv[1][0])[:20]],
            'frame_delete_proposal':frame_proposal,'frame_proposal_bytes':sum(r['bytes'] for r in frame_proposal),
            'frame_held':held_frames,'cold_storage_candidates':sorted(cold,key=lambda r:-r['bytes']),
            'protected_cases':[c for c in cases.values() if c['protected']], 'errors':errors,'links_skipped':links,
            'free_GiB':{d:shutil.disk_usage(d+':\\').free/2**30 for d in 'CDE'}}
    out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'report':str(out),'files':filecount,'frames_GiB':result['frame_proposal_bytes']/2**30,
                      'cold_candidates':len(cold),'cold_logical_GiB':sum(c['bytes'] for c in cold)/2**30,'errors':len(errors)},ensure_ascii=False),flush=True)


if __name__=='__main__':main()
