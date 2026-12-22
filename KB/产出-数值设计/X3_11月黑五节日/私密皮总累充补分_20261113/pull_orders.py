# 100657 节日总累充·私密皮 补分：拉 93 服在 [开始, 截止) 北京时间内、100657 白名单礼包的成功订单（ods_user_order，created_at=北京时间）
import sys, json, subprocess, csv, io
T0, T1 = sys.argv[1], sys.argv[2]          # 北京时间 'YYYY-MM-DD HH:MM:SS'
OUT = sys.argv[3] if len(sys.argv) > 3 else 'orders_raw.txt'
S93 = open('servers_93.txt').read().split(',')
def rd(f): return list(csv.reader(io.StringIO(subprocess.check_output(['git','-C','C:/x3-project','show','origin/master:gdconfig/tsv/'+f]).decode('utf-8','replace')),delimiter='\t'))
ao = rd('ActvOnline__ActvOnline.tsv'); h = ao[5]; W = h.index('RechargePointPackWhitelist')
wl = sorted(set(next(r for r in ao[6:] if r and r[0]=='100657')[W].split('|')) - {''})
json.dump(wl, open('whitelist_100657.json','w'))
inl = lambda xs: ','.join("'%s'" % x for x in xs)
d0, d1 = T0[:10], T1[:10]
sql = f"""SELECT order_id, server_id, user_id, iap_id, pay_count, created_at FROM v1090.ods_user_order
WHERE partition_date BETWEEN '{d0}' AND '{d1}' AND pay_status=1
  AND created_at >= TIMESTAMP '{T0}' AND created_at < TIMESTAMP '{T1}'
  AND server_id IN ({inl(S93)}) AND iap_id IN ({inl(wl)})"""
Q = r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py'
out = subprocess.run([sys.executable, Q, '--datasource', 'TRINO_HF', '--sql', sql, '--limit', '100000'], capture_output=True)
open(OUT,'wb').write(out.stdout + b'\n--stderr--\n' + out.stderr)
print(out.stdout[:600].decode('utf-8','replace')); print(out.stderr[-600:].decode('utf-8','replace'))
