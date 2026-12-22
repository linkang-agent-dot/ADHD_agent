import sys, json, os, io, csv
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
from collections import defaultdict, Counter
SP=r'C:\Users\linkang\AppData\Local\Temp\claude\C--Users-linkang\5214c6b3-3531-414d-b3ec-c7b66002c953\scratchpad'
KB=r'C:\ADHD_agent\KB\产出-补发邮件\X3'
tasks = execute_sql("""SELECT CAST(user_id AS varchar) u, CAST(server_id AS varchar) s, task_id
FROM v1090.ods_user_task WHERE TRY_CAST(task_id AS INTEGER) BETWEEN 11100 AND 11124 AND status=1
 AND TRY_CAST(server_id AS INTEGER) BETWEEN 2300 AND 2490
 AND partition_date BETWEEN '2026-08-25' AND '2026-08-28' GROUP BY 1,2,3""",'TRINO_HF')
got = execute_sql("""SELECT CAST(user_id AS varchar) u, CAST(server_id AS varchar) s,
  sum(CASE WHEN reward='{"1_1210":5}' THEN 1 ELSE 0 END) lo,
  sum(CASE WHEN reward='{"1_1057":3}' THEN 1 ELSE 0 END) lb,
  sum(CASE WHEN reward LIKE '%1_180083%' THEN 1 ELSE 0 END) fo,
  sum(CASE WHEN reward LIKE '%1_52003%' THEN 1 ELSE 0 END) fb
FROM v1090.ods_user_activity_result WHERE attribute1='{"activityCfgID":101831}'
 AND partition_date BETWEEN '2026-08-25' AND '2026-08-28' GROUP BY 1,2""",'TRINO_HF')
mx=execute_sql("""SELECT max(created_at) m FROM v1090.ods_user_activity_result
 WHERE attribute1='{"activityCfgID":101831}' AND partition_date='2026-08-28'""",'TRINO_HF')[0]['m']
G={(x['u'],x['s']):(int(x['lo']),int(x['lb']),int(x['fo']),int(x['fb'])) for x in got}
cells=defaultdict(set)
for x in tasks:
    k=int(x['task_id'])-11100; cells[(x['u'],x['s'])].add((k//5+1,k%5+1))
rows=[]; tot_lines=0
for (u,s),d in cells.items():
    lines=sum(1 for r in range(1,6) if all((r,c) in d for c in range(1,6)))+sum(1 for c in range(1,6) if all((r,c) in d for r in range(1,6)))
    tot_lines+=lines
    full=1 if len(d)==25 else 0
    lo,lb,fo,fb=G.get((u,s),(0,0,0,0))
    gap_line=max(0,lines-lo)          # 补发口径: 只认「已领到正确勋章」
    gap_full=1 if (full and fo==0) else 0
    if gap_line or gap_full:
        rows.append(dict(u=u,s=s,cells=len(d),lines=lines,lo=lo,lb=lb,fo=fo,fb=fb,gl=gap_line,gf=gap_full))
S=lambda k: sum(r[k] for r in rows)
stat=dict(
  asof=str(mx), players_all=len(cells), lines_all=tot_lines,
  lo=sum(G.get(p,(0,0,0,0))[0] for p in cells), lb=sum(G.get(p,(0,0,0,0))[1] for p in cells),
  full_all=sum(1 for d in cells.values() if len(d)==25),
  fo=sum(G.get(p,(0,0,0,0))[2] for p in cells), fb=sum(G.get(p,(0,0,0,0))[3] for p in cells),
  ppl=len(rows), gl=S('gl'), gf=S('gf'),
  medal=S('gl')*5+S('gf')*20, card=S('gf'), gem=S('gf')*2000,
  srv=len({r['s'] for r in rows}))
print(json.dumps(stat,ensure_ascii=False,indent=1))
p=os.path.join(KB,'2026-08-28_马戏拼图补发_补偿导入.csv'); n=0
with io.open(p,'w',encoding='gbk',newline='',errors='replace') as f:
    w=csv.writer(f)
    for r in sorted(rows,key=lambda x:(int(x['s']),int(x['u']))):
        items=[]; m=r['gl']*5+r['gf']*20
        if m: items.append('1210*%d'%m)
        if r['gf']: items+=['180083*1','1002*2000']
        if items: w.writerow([r['s'],r['u'],'[%s]'%', '.join(items),'','','']); n+=1
print('补偿导入 %d 行 -> %s'%(n,p))
json.dump({'stat':stat,'rows':rows}, io.open(os.path.join(SP,'final.json'),'w',encoding='utf-8'))
