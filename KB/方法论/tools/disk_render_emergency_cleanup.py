"""17:20 exact-root raw-frame cleanup. D=explicit old versions; E=job-bound."""
import argparse, datetime as dt, hashlib, json, os, re, shutil, stat, subprocess, sys, time
from pathlib import Path
from disk_specialist_approved_cleanup import processes
BASE=Path(r"C:\ADHD_agent\KB\竞品节日限定知识库\美术资产")
OUT=Path(r"C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口")
AUTHORITY="17:20紧急清理"
DROOTS=[Path(r"D:\CompetitorRender_fromE\LWFront_01a1f32a_20261119"),Path(r"D:\CompetitorRender_fromE\LWNova_01a1f316_20261120"),Path(r"D:\CompetitorRender_fromE\LWFrontTransfer_01a1f316_20261120")]
EROOTS=[Path(r"E:\CompetitorRender\SSCity_01a1f316_20261120"),Path(r"E:\CompetitorRender\SSBack_01a1f32a_20261120"),Path(r"E:\CompetitorRender\SS_01a1f6a7_20261120"),Path(r"E:\CompetitorRender\LWLight_01a1f6a7_20261120")]
ID=re.compile(r"(?<![0-9A-Za-z])(\d{5}|\d{8})(?![0-9A-Za-z])")
FRAME=re.compile(r"(?i)^(?:frame[_-]?|f[_-]?)?\d{3,}\.png$")
ZIP=re.compile(r"(?i)^(?:native_frames|original_frames|\d{5,8}_原PNG帧)\.zip$")
def free(): return {d:round(shutil.disk_usage(d+":\\").free/2**30,4) for d in "CDE"}
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        while b:=f.read(4*1024*1024): h.update(b)
    return h.hexdigest()
def census(root):
    stack,files,links=[root],[],[]
    while stack:
        for e in os.scandir(stack.pop()):
            p=Path(e.path); s=e.stat(follow_symlinks=False)
            if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT: links.append([str(p),os.readlink(p)])
            elif e.is_dir(follow_symlinks=False): stack.append(p)
            else: files.append((p,p.lstat()))
    return files,links
def index():
    ids={"LW":set(),"SS":set()}; bindings=[]; proof=[]
    for p in BASE.glob("*线上交付_*.json"):
        try: d=json.loads(p.read_text(encoding="utf-8-sig"))
        except (OSError,ValueError): continue
        if d.get("result")!="PASS" or not str(d.get("url","")).startswith("https://demo.tap4fun.com/"): continue
        keys=d.get("keys",[]); matched=False
        for key in keys:
            m=re.fullmatch(r"(last_war|State_of_Survival)-skin-(\d+)",key,re.I)
            if m: ids["LW" if m[1].lower()=="last_war" else "SS"].add(m[2]); matched=True
        if not matched: continue
        proof.append({"path":str(p),"sha256":sha(p),"keys":keys})
        if not d.get("approved_scope"): continue
        try:
            scope_path=Path(d["approved_scope"])
            if d.get("approved_scope_sha256") and sha(scope_path)!=d["approved_scope_sha256"].lower():continue
            sc=json.loads(scope_path.read_text(encoding="utf-8-sig"));allowed=set(keys)&set(sc["approved_keys"]);sources=[]
            if sc.get("source_manifest_snapshot"):
                sources.append({"path":sc["source_manifest_snapshot"],"sha256":sc["source_manifest_snapshot_SHA"],"role":"original_manifest"})
            sources += [s for s in sc.get("sources",[]) if isinstance(s,dict) and s.get("path") and s.get("sha256")]
            for admission in sc.get("source_admissions",[]):
                admission_keys=set(admission.get("keys",[]))&allowed
                if not admission_keys:continue
                if admission.get("frozen_manifest") and admission.get("source_manifest_sha256"):
                    sources.append({"path":admission["frozen_manifest"],"sha256":admission["source_manifest_sha256"],"role":"combined_admission","allowed_keys":sorted(admission_keys)})
                elif admission.get("scope_resolution"):
                    child_path=Path(admission["scope_resolution"]);child=json.loads(child_path.read_text(encoding="utf-8-sig"))
                    child_keys=admission_keys&set(child.get("approved_keys",[]))
                    for s in child.get("sources",[]):
                        if s.get("path") and s.get("sha256"):
                            sources.append({**s,"allowed_keys":sorted(child_keys),"via_scope":str(child_path),"via_scope_sha256":sha(child_path)})
            for source in sources:
                try:
                    snap=Path(source["path"])
                    if sha(snap)!=source["sha256"].lower():raise ValueError("snapshot SHA mismatch")
                    manifest=json.loads(snap.read_text(encoding="utf-8-sig"));records=manifest.get("records",[]) if isinstance(manifest,dict) else []
                    for r in records:
                        if not isinstance(r,dict) or r.get("key") not in allowed&set(source.get("allowed_keys",allowed)):continue
                        raw=r.get("original_frames",{});raw=raw if isinstance(raw,dict) else {}
                        jobs=[str(r[k]) for k in ("source_native_job","source_job","native_job","job","original_capture_job","recovery_artifact_job","encode_job","source_encode_job") if isinstance(r.get(k),str) and re.fullmatch(r"\d{8}-\d{6}-[0-9a-f]{6}",r[k])]
                        media=[r[k] for k in ("cover","detail","mp4","cover_gif","full_gif","detail_mp4","gif") if isinstance(r.get(k),dict) and r[k].get("path") and r[k].get("sha256")]
                        bindings.append({"id":str(r["id"]),"key":r["key"],"receipt":str(p),"snapshot":str(snap),"source_role":source.get("role"),"zip":raw.get("path"),"sha256":raw.get("sha256"),"jobs":jobs,"retained_media":media})
                except (OSError,ValueError,KeyError,TypeError) as e:proof[-1].setdefault("binding_errors",[]).append({"source":source["path"],"error":str(e)})
        except (OSError,ValueError,KeyError,TypeError) as e:proof[-1]["scope_error"]=str(e)
    return ids,bindings,proof
def classify(p,root,known,bindings,drive):
    kind="png_sequence" if FRAME.fullmatch(p.name) else "raw_zip" if ZIP.fullmatch(p.name) else None
    if not kind:return None
    rel=p.relative_to(root)
    if any(any(w.lower() in s.lower() for w in ("UnityProject","原AWM输入","原生输入","源暂存","original_cdn","immutable","source_view","adapter_sources","原宿主APK","原APKShader","native_inputs","SDK_dependencies","frozen")) for s in rel.parts[:-1]):return None
    if not any(w in str(rel) for w in ("原AWM作业","原帧留档","原生作业","原生暂存","导出作业","原帧","native_results","encode_results","deliveries","导出结果")):return None
    rid=None
    for s in reversed(rel.parts):
        found=set(ID.findall(s))&known
        if len(found)>1:return None
        if len(found)==1:rid=next(iter(found));break
    if not rid:return None
    if drive=="D":return {"id":rid,"kind":kind,"authority":"17:20 exact old-published-render root plus published ID"}
    for b in bindings:
        if b["id"]!=rid:continue
        if kind=="raw_zip" and b["zip"]:
            q=Path(b["zip"])
            if (p.absolute()==q.absolute() or (q.exists() and q.resolve()==p.resolve())) and b["sha256"] and sha(p)==b["sha256"]:return {"id":rid,"kind":kind,"binding":b}
        if kind=="png_sequence" and any(job in rel.parts for job in b["jobs"]):return {"id":rid,"kind":kind,"binding":b}
    return None
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--drive",choices=["D","E"],required=True);ap.add_argument("--root",help="Only one of the fixed authorized root names");ap.add_argument("--execute",action="store_true");a=ap.parse_args()
    ids,bindings,proof=index();stamp=dt.datetime.now().strftime("%Y%m%d_%H%M%S_%f")+'_'+str(os.getpid());proofpath=OUT/("紧急原帧_上线索引_"+stamp+".json")
    proofpath.write_text(json.dumps({"ids":{k:sorted(v) for k,v in ids.items()},"proofs":proof,"bindings":bindings},ensure_ascii=False,indent=1),encoding="utf-8")
    print("PublishedIDs "+str({k:len(v) for k,v in ids.items()}),flush=True)
    roots=DROOTS if a.drive=="D" else EROOTS
    if a.root:
        roots=[r for r in roots if r.name==a.root]
        if not roots:ap.error("root is outside the fixed authorized list")
    for root in roots:
        assert root.exists() and root.resolve()==root.absolute()
        for p in [root,*root.parents]:assert not p.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
        procs=processes();occupied=[{"pid":pid,"name":name} for pid,name,cmd in procs if str(root).lower() in cmd]
        files,links=census(root);known=ids["SS" if root.name.startswith("SS") else "LW"];chosen={};kept={}
        for p,s in files:
            c=classify(p,root,known,bindings,a.drive)
            job_scope=str(root.joinpath(*p.relative_to(root).parts[:2])).lower()
            busy=bool(occupied) if a.drive=="D" else any(job_scope in cmd for pid,name,cmd in procs)
            if c and time.time()-s.st_mtime>=1800 and not busy:chosen[str(p)]={**c,"bytes":s.st_size,"inode":s.st_ino,"mtime_ns":s.st_mtime_ns}
            else:kept[str(p)]=[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_nlink]
        output=OUT/("紧急原帧_"+root.name+"_"+stamp+".json");snapshot=OUT/("紧急原帧_保留_"+root.name+"_"+stamp+".json")
        snapshot.write_text(json.dumps(kept,ensure_ascii=False),encoding="utf-8")
        result={"at":dt.datetime.now().astimezone().isoformat(),"authority":AUTHORITY,"root":str(root),"execute":a.execute,"online_index":str(proofpath),"before_free_GiB":free(),"candidate_files":len(chosen),"candidate_logical_GiB":round(sum(c["bytes"] for c in chosen.values())/2**30,4),"occupied":occupied,"links_before":links,"preserved_snapshot":str(snapshot),"items":[],"released_data_bytes":0}
        print(root.name+" candidates="+str(len(chosen))+" GiB="+str(result["candidate_logical_GiB"]),flush=True)
        for path,row in chosen.items():
            p=Path(path);item={"path":path,**row,"status":"dry_run"};result["items"].append(item)
            if a.execute:
                try:
                    s=p.lstat()
                    if (s.st_ino,s.st_size,s.st_mtime_ns)!=(row["inode"],row["bytes"],row["mtime_ns"]):raise ValueError("file changed")
                    p.unlink();item["status"]="deleted";item["released_data_bytes"]=s.st_size if s.st_nlink==1 else 0;result["released_data_bytes"]+=item["released_data_bytes"]
                except Exception as e:item.update(status="preserved_failure",reason=str(e))
        after,afterlinks=census(root);observed={str(p):[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_nlink] for p,s in after if str(p) in kept}
        changed=[p for p,v in kept.items() if p not in observed or v[:4]!=observed[p][:4]]
        def volatile(path):return any("UnityProject" in s or s in ("Library","Temp",".gradle","Logs","_pip_temp") for s in Path(path).relative_to(root).parts)
        # Whole-root immutability is impossible in an actively producing E
        # root. Cleanup only unlinks the explicit selected leaves; retained
        # paths must stay present, while other owners' progress/cache writes
        # are recorded separately rather than blamed on this operation.
        critical=changed if a.drive=="D" else [p for p in changed if p not in observed and not volatile(p)]
        # Existing root owners can keep building their private Unity caches.
        # Only published job leaves are deleted; such unrelated cache changes
        # are recorded rather than falsely called changes caused by cleanup.
        assert not critical,"protected non-cache files changed: "+str(critical[:3])
        result["concurrent_project_cache_changes"]=changed
        result["retained_path_check"]="PASS"
        assert links==afterlinks,"links changed"
        result.update(protected_check="PASS",preserved_files=len(kept),after_free_GiB=free(),deleted_count=sum(r["status"]=="deleted" for r in result["items"]),released_GiB=round(result["released_data_bytes"]/2**30,4))
        output.write_text(json.dumps(result,ensure_ascii=False,indent=1),encoding="utf-8")
        if a.execute:
            message=AUTHORITY+" "+root.name+"："+str(result["deleted_count"])+"个已上线ID对应PNG序列/原帧ZIP单文件删除，回收"+str(result["released_GiB"])+"GiB；保留路径及链接核对通过（保留"+str(len(kept))+"文件，其他窗口并发进度/缓存变化"+str(len(changed))+"项另列，不宣称全根字节不变）。C/D/E="+str(result["after_free_GiB"])+"；证据="+str(output)
            subprocess.run([sys.executable,"-X","utf8",r"C:\ADHD_agent\CodexDispatch\dispatch.py","report","--session","01a1f7eb-1d55-7731-937f-cadfe60351f4","--status","已提交","--msg",message],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
        print(json.dumps({"receipt":str(output),"deleted":result["deleted_count"],"released_GiB":result["released_GiB"],"free_GiB":result["after_free_GiB"]},ensure_ascii=False),flush=True)
if __name__=="__main__":main()
