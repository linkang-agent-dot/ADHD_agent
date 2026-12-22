import hashlib,json,os,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
WT=Path(r'D:\x3p-wt-bf-df-sync-dev-20261112')
OUT=Path(r'D:\X3Export\bf-df-sync-dev-20261112-r1')
WRAPPER=Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_万圣_分R投放偏好_20261111\run_daily_recharge_dev_export.py')
assert WRAPPER.is_file() and not OUT.exists()
OUT.mkdir(parents=True)
cmd=[sys.executable,str(WRAPPER),str(OUT),str(WT)]
with (OUT/'ExportTable.log').open('wb') as f:
    p=subprocess.run(cmd,cwd=WT,stdout=f,stderr=subprocess.STDOUT,env={**os.environ,'PYTHONUTF8':'1'})
t=(OUT/'ExportTable.log').read_text(encoding='utf-8',errors='replace')
receipt={'command':cmd,'cwd':str(WT),'effective_cwd':str(WT/'gdconfig/Tools/table_exporter'),'exit':p.returncode,'log':str(OUT/'ExportTable.log'),'success_signatures':{s:s in t for s in ['protoc 编译成功','generate localization bytes success','MD5 values generated']}}
(HERE/'dev_export_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False),flush=True)
if p.returncode:print('\n'.join(t.splitlines()[-25:]),flush=True)
raise SystemExit(p.returncode)
