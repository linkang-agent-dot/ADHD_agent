"""Own remaining20 native groups; reuse validated lease/verify/uninstall orchestration."""
from pathlib import Path
script=Path(__file__).with_name('ss_night20_one_jobs_01a1f6a7.py');s=script.read_text(encoding='utf-8-sig')
s=s.replace("ap.add_argument('--case',required=True)","ap.add_argument('--batch',required=True,choices=['probe','031','032','033','034'])")
s=s.replace(";assert re.fullmatch(r'2920\\d+_(probe|full)\\d*',a.case)",'').replace('a.case','a.batch')
s=s.replace("E/'one_jobs.json'","E/'remaining_jobs.json'").replace("('ss_one_'+a.batch)","('ss_remaining_'+a.batch)").replace('SS让渡Night20','SS剩余Night20').replace('ss-night20-01a1f6a7-one-','ss-remaining20-01a1f6a7-').replace("'--timeout','15m'","'--timeout','25m'")
s=s.replace('import argparse,hashlib,json,os,re,subprocess,sys','import argparse,hashlib,json,os,re,subprocess,sys,shutil')
anchor="if a.mode=='submit':";assert s.count(anchor)==1;s=s.replace(anchor,anchor+"\n assert shutil.disk_usage('D:/').free>=5*2**30,'D-space render stop threshold'")
exec(compile(s,str(script),'exec'))
