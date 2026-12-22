import collections,json,os,re,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
for target in ['dev','master']:
    wt=Path(fr'D:\x3p-wt-bf-df-sync-{target}-20261112')
    out=Path(fr'D:\X3Export\bf-df-sync-{target}-20261112-final-protocol\client_build')
    assert not out.exists(),'retain previous compile evidence'
    cmd=[sys.executable,r'C:\ADHD_agent\KB\方法论\tools\x3_client_offline_compile.py','--root',str(wt),'--out',str(out)]
    proc=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env={**os.environ,'PYTHONUTF8':'1'})
    text=proc.stdout.decode('utf-8','replace')
    if proc.returncode:print(text,flush=True);raise SystemExit(proc.returncode)
    summary=json.loads(next(line for line in text.splitlines() if line.startswith('{')))
    log=Path(summary['log']).read_text(encoding='utf-8')
    counts=collections.Counter(re.findall(r'\bwarning\s+([A-Z]+\d+)',log))
    summary.update(command=cmd,cwd=str(wt),process_exit=proc.returncode,warnings_cs=summary['warnings'],warnings_total=sum(counts.values()),warning_codes=dict(counts),tip=subprocess.check_output(['git','-C',str(wt),'rev-parse','HEAD']).decode().strip())
    (HERE/f'{target}_final_compile.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False),flush=True)
