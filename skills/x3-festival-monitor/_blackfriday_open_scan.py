import sys,os,csv,io,subprocess
sys.path.insert(0,r'C:/ADHD_agent/skills/x3-festival-monitor'); os.chdir(r'C:/ADHD_agent/skills/x3-festival-monitor')
import x3_blackfriday_daily as m
ids,mod=m.load_festival_packs(); S=set(ids)
o=subprocess.run(["git","-C","C:/x3-project","show","origin/dev_festival:gdconfig/tsv/Pack__Pack.tsv"],capture_output=True).stdout.decode('utf-8','replace')
P={r[0]:r for r in csv.reader(io.StringIO(o),delimiter='\t') if r and r[0].isdigit()}
bfname={p for p,r in P.items() if '黑五' in (r[1]+r[2])}
print('Pack表含黑五但不在口径:',sorted(bfname-S,key=int))
sql=f"""select o.iap_id, sum({m.REV_EXPR}) rev, count(distinct o.user_id) u, min(o.created_at) f
from v1090.ods_user_order o where o.pay_status=1 and {m.ts_where(m.LAUNCH_TS,'2026-11-14 08:00:00')} {m.SERVER_FILTER} group by 1"""
cur=m.query(sql,5000)
old={str(r['iap_id']) for r in m.query(f"select distinct o.iap_id from v1090.ods_user_order o where o.pay_status=1 and {m.ts_where('2026-10-30 00:00:00','2026-11-13 08:00:00')} {m.SERVER_FILTER}",5000)}
print('窗口内在售SKU',len(cur))
for r in sorted(cur,key=lambda r:-float(r['rev'])):
    i=str(r['iap_id'])
    if i in S: continue
    new = i not in old
    nm=(P.get(i,['','',''])[1] or P.get(i,['','',''])[2])[:40]
    if new or '黑五' in nm or i in bfname:
        print(('NEW ' if new else 'old '),i,round(float(r['rev'])),r['u'],r['f'],nm)
