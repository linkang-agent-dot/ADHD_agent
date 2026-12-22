"""Read-only reachable Git blob-size and binary-ignore audit, writes --output-dir.

No fetch/GC/prune/history rewriting. Historical path presence is reported
separately from equality to the current index; large working files are not read.
"""
import argparse
import collections
import datetime as dt
import json
import os
from pathlib import Path
import re
import subprocess

ENV=dict(os.environ,GIT_OPTIONAL_LOCKS='0',GIT_NO_LAZY_FETCH='1',GIT_TERMINAL_PROMPT='0')
BINARY={'.mp4','.mov','.webm','.gif','.png','.jpg','.jpeg','.zip','.7z','.rar','.fbx','.glb','.blend','.unitypackage','.apk','.pdf','.pptx','.docx','.xlsx','.wav','.mp3','.dll','.exe'}


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--repo',required=True)
    ap.add_argument('--output-dir',required=True);ap.add_argument('--top',type=int,default=50)
    a=ap.parse_args();root=Path(a.repo);out=Path(a.output_dir);out.mkdir(parents=True,exist_ok=True)
    def git(args,**kw):
        r=subprocess.run(['git','-c','core.quotePath=false','-C',str(root),*args],env=ENV,timeout=600,**kw)
        if r.returncode:raise RuntimeError(str(args)+' exit '+str(r.returncode))
        return r
    rev=out/'reachable_objects.txt'
    with rev.open('wb') as fh:git(['rev-list','--objects','--all'],stdout=fh)
    print('rev-list complete',rev.stat().st_size,flush=True)
    checked=out/'object_sizes.txt'
    with rev.open('rb') as src,checked.open('wb') as dst:
        git(['cat-file','--batch-check=%(objectname) %(objecttype) %(objectsize) %(rest)'],stdin=src,stdout=dst)
    print('batch-check complete',checked.stat().st_size,flush=True)
    blobs=[];types=collections.Counter();extensions=collections.defaultdict(lambda:[0,0])
    with checked.open(encoding='utf-8',errors='replace') as fh:
        for line in fh:
            parts=line.rstrip('\n').split(' ',3)
            if len(parts)<3:continue
            oid,kind,size=parts[:3]
            if not size.isdecimal():continue
            types[kind]+=1
            if kind!='blob':continue
            path=parts[3] if len(parts)==4 else ''
            row={'oid':oid,'logical_bytes':int(size),'historical_path_hint':path}
            objectfile=root/'.git'/'objects'/oid[:2]/oid[2:]
            row['loose_file_bytes']=objectfile.stat().st_size if objectfile.is_file() else None
            blobs.append(row);ext=Path(path).suffix.lower();extensions[ext][0]+=int(size);extensions[ext][1]+=1
    blobs.sort(key=lambda r:-r['logical_bytes'])
    # One index snapshot maps paths without hashing GBs of current media.
    index=git(['ls-files','--stage','-z'],capture_output=True).stdout
    current={}
    for record in index.split(b'\0'):
        if not record or b'\t' not in record:continue
        header,path=record.split(b'\t',1);fields=header.decode().split()
        if len(fields)==3 and fields[2]=='0':current[path.decode('utf-8','replace')]=fields[1]
    top=blobs[:a.top]
    for row in top:
        rel=row['historical_path_hint'];p=root/rel
        row['working_path_exists']=p.is_file() if rel else False
        row['working_file_bytes']=p.stat().st_size if row['working_path_exists'] else None
        row['index_oid']=current.get(rel)
        row['same_as_current_index']=current.get(rel)==row['oid']
    large_paths=[]
    for rel,oid in current.items():
        if Path(rel).suffix.lower() not in BINARY:continue
        p=root/rel
        try:
            s=p.lstat()
            if s.st_size>=10*2**20:large_paths.append({'path':rel,'bytes':s.st_size,'oid':oid})
        except OSError:continue
    # --no-index distinguishes ignored patterns from files already tracked.
    if large_paths:
        payload=b'\0'.join(r['path'].encode('utf-8') for r in large_paths)+b'\0'
        ignored=subprocess.run(['git','-C',str(root),'check-ignore','--no-index','-z','--stdin'],input=payload,
                               capture_output=True,env=ENV,timeout=120)
        if ignored.returncode not in (0,1):raise RuntimeError('check-ignore failed')
        hits={x.decode('utf-8','replace') for x in ignored.stdout.split(b'\0') if x}
        for r in large_paths:r['matches_ignore_now']=r['path'] in hits
    result={'at':dt.datetime.now().astimezone().isoformat(),'readonly':True,'repo':str(root),
            'object_type_counts':dict(types),'reachable_blob_logical_bytes':sum(r['logical_bytes'] for r in blobs),
            'reachable_blob_loose_file_bytes':sum(r['loose_file_bytes'] or 0 for r in blobs),
            'top_blobs':top,'extension_totals':[{'extension':e,'logical_bytes':v[0],'objects':v[1]} for e,v in sorted(extensions.items(),key=lambda kv:-kv[1][0])],
            'tracked_binary_files_over10MiB':sorted(large_paths,key=lambda r:-r['bytes']),
            'top_50_index_presence_is_not_uncommitted_byte_equality':True}
    (out/'history_blob_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'report':str(out/'history_blob_audit.json'),'types':dict(types),'reachable_blob_raw_GiB':result['reachable_blob_logical_bytes']/2**30,
                      'reachable_loose_file_GiB':result['reachable_blob_loose_file_bytes']/2**30,'top_count':len(top)},ensure_ascii=False),flush=True)


if __name__=='__main__':main()
