import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent/'restore8501'
ap=argparse.ArgumentParser();ap.add_argument('target',choices=['df','dev','master']);t=ap.parse_args().target
audit=json.loads((HERE/f'{t}_table_audit.json').read_text(encoding='utf-8'));wt=Path(audit['wt']);out=Path(fr'D:\X3Export\restore8501-{t}-20261112-r1');assert not out.exists()
out.mkdir(parents=True);log=out/'ExportTable.log'
cmd=[sys.executable,r'C:\ADHD_agent\KB\产出-数据分析\X3_万圣_分R投放偏好_20261111\run_daily_recharge_dev_export.py',str(out),str(wt)]
env={**os.environ,'PYTHONUTF8':'1','TMP':r'D:\X3Export\bf-bundle-hook-temp','TEMP':r'D:\X3Export\bf-bundle-hook-temp'}
with log.open('wb') as f:proc=subprocess.run(cmd,cwd=wt/'gdconfig/Tools/table_exporter',stdout=f,stderr=subprocess.STDOUT,env=env)
text=log.read_text(encoding='utf-8',errors='replace');signatures={s:s in text for s in ['protoc 编译成功','generate localization bytes success','MD5 values generated']}
assert hashlib.sha256((wt/'gdconfig/tsv/ActvExchange__ActvExchange.tsv').read_bytes()).hexdigest()==audit['after_table_sha256']
receipt={'target':t,'command':cmd,'cwd':str(wt/'gdconfig/Tools/table_exporter'),'exit':proc.returncode,'log':str(log),'success_signatures':signatures,'table_sha256_stable':True}
(HERE/f'{t}_export_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False),flush=True)
if proc.returncode or not all(signatures.values()):print(text[-4000:]);raise SystemExit(1)
