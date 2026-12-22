"""Read-only list of raw-looking files retained after the17:20 cleanup."""
import collections, datetime as dt, json, re
from pathlib import Path
import disk_render_emergency_cleanup as c
ids,bindings,proof=c.index()
groups={};eligible=[];all_ids={};root_totals={}
for root in c.DROOTS+c.EROOTS:
    snapshots=sorted(c.OUT.glob("紧急原帧_保留_"+root.name+"_*.json"))
    if not snapshots:continue
    source=snapshots[-1];data=json.loads(source.read_text(encoding="utf-8"));known=ids["SS" if root.name.startswith("SS") else "LW"]
    for path in data:
        p=Path(path)
        if not (c.FRAME.fullmatch(p.name) or c.ZIP.fullmatch(p.name)):continue
        rel=p.relative_to(root)
        if any(any(w.lower() in s.lower() for w in ("UnityProject","原AWM输入","原生输入","native_inputs","源暂存","original_cdn","immutable","source_view","adapter_sources","原宿主APK","原APKShader")) for s in rel.parts[:-1]):continue
        if not any(w in str(rel) for w in ("原AWM作业","原帧留档","原生作业","原生暂存","导出作业","原帧","native_results","deliveries","导出结果")):continue
        if not p.is_file():continue
        s=p.lstat();rid="未绑定ID"
        for part in reversed(rel.parts):
            found=[v for v in c.ID.findall(part) if not v.startswith("2026")]
            if len(set(found))==1:rid=found[0];break
        job=next((v for v in rel.parts if re.fullmatch(r"\d{8}-\d{6}-[0-9a-f]{6}",v)),str(rel.parts[1] if len(rel.parts)>1 else rel.parts[0]))
        key=(root.name,rid,job);g=groups.setdefault(key,{"root":str(root),"id":rid,"job_or_batch":job,"files":0,"logical_bytes":0,"sample":str(p),"appearance_ID_published":rid in known,"reason":"该精确版本未绑定上线，或ID未上线；保留，不按同ID继承"})
        g["files"]+=1;g["logical_bytes"]+=s.st_size
        all_ids[(s.st_dev,s.st_ino)]=s.st_size
        root_totals[str(root)]=root_totals.get(str(root),0)+s.st_size
        if root in c.EROOTS:
            binding=c.classify(p,root,known,bindings,"E")
            if binding:eligible.append({"path":str(p),"bytes":s.st_size,"binding":binding})
result={"at":dt.datetime.now().astimezone().isoformat(),"readonly":True,"deleted":0,"groups":sorted(groups.values(),key=lambda r:-r["logical_bytes"]),"logical_GiB_by_root":{k:round(v/2**30,4) for k,v in root_totals.items()},"unique_raw_data_GiB":round(sum(all_ids.values())/2**30,4),"additional_bound_candidates":eligible,"free_GiB":c.free()}
p=c.OUT/"17时20紧急清理_未处理原帧清单.json";p.write_text(json.dumps(result,ensure_ascii=False,indent=1),encoding="utf-8")
lines=["#17:20紧急清理后保留的原帧候选", "", "只读。ID已上线不代表同ID的新修复版本上线；本表均未据此删除。唯一数据量不等于获准或实际可释放量。", "", "|根目录|ID|作业/批次|文件|表观GiB|保留依据|", "|---|---|---|---:|---:|---|"]
for r in result["groups"]:lines.append(f'|{Path(r["root"]).name}|{r["id"]}|{r["job_or_batch"]}|{r["files"]}|{r["logical_bytes"]/2**30:.4f}|{r["reason"]}|')
(c.OUT/"17时20紧急清理_未处理原帧清单.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"report":str(p),"logical_GiB_by_root":result["logical_GiB_by_root"],"unique_raw_data_GiB":result["unique_raw_data_GiB"],"additional_bound_candidates":len(eligible),"additional_bound_GiB":sum(r["bytes"] for r in eligible)/2**30,"free_GiB":result["free_GiB"]},ensure_ascii=False))
