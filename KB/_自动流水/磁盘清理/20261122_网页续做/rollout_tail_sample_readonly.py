"""Read-only stopped-rollout tail-event and LZNT1 sample inventory."""
from pathlib import Path
import os,stat,time,json,datetime,ctypes,ctypes.wintypes as w,collections
OUT=Path(r'C:\ADHD_agent\KB\_自动流水\磁盘清理\20261122_网页续做');ROOTS=[Path(r'C:\Users\linkang\.codex\sessions'),Path(r'D:\_codex_archive\sessions')]
N=ctypes.WinDLL('ntdll');N.RtlGetCompressionWorkSpaceSize.argtypes=[w.USHORT,ctypes.POINTER(w.ULONG),ctypes.POINTER(w.ULONG)];N.RtlGetCompressionWorkSpaceSize.restype=ctypes.c_long
N.RtlCompressBuffer.argtypes=[w.USHORT,ctypes.c_void_p,w.ULONG,ctypes.c_void_p,w.ULONG,w.ULONG,ctypes.POINTER(w.ULONG),ctypes.c_void_p];N.RtlCompressBuffer.restype=ctypes.c_long
size=w.ULONG();frag=w.ULONG();assert N.RtlGetCompressionWorkSpaceSize(2,ctypes.byref(size),ctypes.byref(frag))==0;work=ctypes.create_string_buffer(size.value)
protected={p.stem for p in Path(r'C:\Users\linkang\.codex\thread-writer-locks').glob('*.lock') if len(p.stem)==36}
protected.update(i for i,s in json.loads((OUT/'thread_status_snapshot.json').read_text()) if s!='notLoaded');protected.add('01a1fcdb-113f-7fe1-9fbe-69e436b81b63')
res={'read_only':True,'sample_algorithm':'Windows RtlCompressBuffer LZNT1, three64KiB units including start/mid/end; 4KiB cluster rounding estimate only','cutoff_last_event_hours':24,'protected_thread_ids':sorted(protected),'roots':[]};started=time.monotonic()
for root in ROOTS:
    assert root.is_dir() and root.resolve()==root
    stack=[root];counts=collections.Counter();rows=[];errors=[]
    while stack and time.monotonic()-started<60:
        p=stack.pop()
        try:
            s=p.lstat()
            if s.st_file_attributes&1024:counts['reparse_KEEP']+=1;continue
            if stat.S_ISDIR(s.st_mode):stack.extend(p.iterdir());continue
            if p.suffix.lower()!='.jsonl':continue
            if s.st_file_attributes&0x800:counts['compressed_KEEP']+=1;continue
            if s.st_nlink!=1 or s.st_file_attributes&(0x200|0x1000|0x4000):counts['special_KEEP']+=1;continue
            if any(i in p.name for i in protected):counts['loaded_or_locked_thread_KEEP']+=1;continue
            if s.st_size<2**20:counts['small_KEEP']+=1;continue
            with p.open('rb') as f:
                f.seek(max(0,s.st_size-4*2**20));tail=f.read().rstrip().rsplit(b'\n',1)[-1];last=json.loads(tail);stamp=last.get('timestamp')
                dt=datetime.datetime.fromisoformat(stamp.replace('Z','+00:00'));event_time=dt.timestamp()
                if time.time()-event_time<24*3600:counts['last_event_recent_KEEP']+=1;continue
                ratios=[]
                for off in sorted({0,max(0,(s.st_size//2)//65536*65536),max(0,((s.st_size-65536)//65536)*65536)}):
                    f.seek(off);b=f.read(65536);buf=ctypes.create_string_buffer(b);comp=ctypes.create_string_buffer(131072);final=w.ULONG()
                    status=N.RtlCompressBuffer(2,buf,len(b),comp,len(comp),4096,ctypes.byref(final),work)
                    assert status==0,'RtlCompressBuffer '+str(status)
                    ratios.append(min(len(b),((final.value+4095)//4096)*4096)/len(b))
            rows.append({'path':str(p),'bytes':s.st_size,'inode':s.st_ino,'mtime_ns':s.st_mtime_ns,'last_event':stamp,'last_event_age_hours':round((time.time()-event_time)/3600,2),'sample_retained_ratio':sum(ratios)/len(ratios),'sample_saved_bytes_estimate':int(s.st_size*(1-sum(ratios)/len(ratios))),'sample_ratios':ratios});counts['eligible_dormant']+=1
        except Exception as e:
            counts['unreadable_or_tail_invalid_KEEP']+=1
            if len(errors)<10:errors.append({'path':str(p),'error':repr(e)})
    rows.sort(key=lambda r:-r['sample_saved_bytes_estimate']);res['roots'].append({'root':str(root),'counts':counts,'partial':bool(stack),'eligible_logical_bytes':sum(r['bytes'] for r in rows),'sample_saved_bytes_estimate_sum':sum(r['sample_saved_bytes_estimate'] for r in rows),'candidates':rows,'errors':errors})
res['elapsed_seconds']=time.monotonic()-started;(OUT/'rollout_tail_lznt1_samples.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'elapsed_seconds':res['elapsed_seconds'],'roots':[{k:v for k,v in r.items() if k!='candidates'}|{'top_candidates':r['candidates'][:4]} for r in res['roots']]},ensure_ascii=False))