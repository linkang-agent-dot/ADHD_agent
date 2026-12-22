import hashlib,json,os,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent/'补丁合并5501_5490'/'dev';WT=Path(r'D:\x3p-wt-bf-df-sync-dev-20261112');out=Path(r'D:\X3Export\bf-patch-bundle-dev-20261112\export')
assert not out.exists();out.mkdir(parents=True)
log=out/'ExportTable.log';cmd=[sys.executable,r'C:\ADHD_agent\KB\产出-数据分析\X3_万圣_分R投放偏好_20261111\run_daily_recharge_dev_export.py',str(out),str(WT)];cwd=WT/'gdconfig/Tools/table_exporter'
env={**os.environ,'PYTHONUTF8':'1','TMP':r'D:\X3Export\bf-bundle-hook-temp','TEMP':r'D:\X3Export\bf-bundle-hook-temp'}
with log.open('wb') as stream:p=subprocess.run(cmd,cwd=cwd,stdout=stream,stderr=subprocess.STDOUT,env=env)
text=log.read_text(encoding='utf-8',errors='replace');signatures={s:s in text for s in ['protoc 编译成功','generate localization bytes success','MD5 values generated']}
audit=json.loads((HERE/'icon_cell_audit.json').read_text(encoding='utf-8'))
for a in audit:assert hashlib.sha256((WT/a['file']).read_bytes()).hexdigest()==a['after_sha256']
result={'exit':p.returncode,'command':cmd,'cwd':str(cwd),'log':str(log),'success_signatures':signatures,'table_sha_stable':True}
(HERE/'export_receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False),flush=True)
assert p.returncode==0 and all(signatures.values()),text[-4000:]
