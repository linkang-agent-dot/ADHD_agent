"""Recover the17:45 palette retry evidence overwritten by same-second output collision."""
import datetime as dt, hashlib, json, os
from pathlib import Path
OUT=Path(r"C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口")
old=OUT/"ffmpeg_hardlinks_20261120_173450.json"
data=json.loads(old.read_text(encoding="utf-8"))
r=next(r for r in data["items"] if "ss_back_encode_own_zero1363_palettefixed" in r["path"])
keeper=Path(next(r["path"] for r in data["items"] if r["status"]=="keeper"))
p=Path(r["path"]);s=p.stat()
assert r["status"]=="skip_recent_job"
assert os.path.samefile(p,keeper) and s.st_ino!=r["old_inode"]
h=hashlib.sha256()
with p.open("rb") as f:
    while b:=f.read(4*1024*1024):h.update(b)
assert h.hexdigest()==r["sha256"]
result={"at":dt.datetime.now().astimezone().isoformat(),"kind":"postverified recovery of overwritten run receipt","source_baseline":str(old),"path":str(p),"keeper":str(keeper),"before_inode":r["old_inode"],"before_nlink":r["old_nlink"],"after_inode":s.st_ino,"samefile":True,"sha256":h.hexdigest(),"released_bytes":r["bytes"],"released_bytes_basis":"Actual retry exec stdout reported keeper1/skip3/linked1 and released0.212GiB; linked file has227398656bytes. Current inode/SHA are independently verified. Baseline earlier nlink3 is NOT claimed as instantaneous retry nlink1.","overwritten_receipt":"ffmpeg_hardlinks_20261120_174515.json","collision_note":"same-second concurrent collaboration-root run overwrote the palette retry JSON; retained file now contains only collaboration run. Filename generation fixed to microseconds+PID.","recovery_is_not_a_new_mutation":True}
out=OUT/"ffmpeg_retry_174515_补证.json";out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"evidence":str(out),"released_GiB":result["released_bytes"]/2**30,"samefile":True},ensure_ascii=False))
