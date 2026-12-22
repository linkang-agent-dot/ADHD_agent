from pathlib import Path
import subprocess,json,sys,os,datetime,re,hashlib
wt=Path(r"D:\X3Worktrees\bf-wave2-audit-20261103")
out=Path(r"C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第2包未验项_20261103")
cmd=[sys.executable,"-X","utf8","ExportTable.py"]
cwd=wt/"gdconfig/Tools/table_exporter"
env=os.environ.copy();env["X3_CLIENT_ROOT"]=str(wt/"client");env["CLIENT_PATH"]=str(wt/"client")
start=datetime.datetime.now().astimezone().isoformat()
with (out/"ExportTable.log").open("wb") as log:
 result=subprocess.run(cmd,cwd=cwd,env=env,stdout=log,stderr=subprocess.STDOUT)
s=(out/"ExportTable.log").read_text(encoding="utf-8-sig",errors="replace")
warnings=[x for x in s.splitlines() if re.search(r"\bwarn(?:ing)?\b|警告",x,re.I)]
errors=[x for x in s.splitlines() if re.search(r"\bERROR\b|Traceback \(most recent|^Exception:",x,re.I)]
d={"command":cmd,"cwd":str(cwd),"wt":str(wt),"commit":subprocess.check_output(["git","-C",str(wt),"rev-parse","HEAD"],text=True).strip(),"started_at":start,"ended_at":datetime.datetime.now().astimezone().isoformat(),"exit_code":result.returncode,"errors":errors,"warnings_count":len(warnings),"warnings":warnings,"signatures":{k:k in s for k in ["protoc 编译成功","generate localization bytes success","MD5 values generated"]},"log":str(out/"ExportTable.log"),"output":str(wt/"gdconfig/temp_dev"),"applied_to_live":False}
(out/"export_result.json").write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in d.items() if k!="warnings"},ensure_ascii=False))
sys.exit(result.returncode)
