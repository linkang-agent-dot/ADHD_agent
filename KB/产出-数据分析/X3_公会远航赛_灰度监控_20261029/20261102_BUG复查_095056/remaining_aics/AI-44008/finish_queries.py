import sys,os,pathlib,datetime as dt,importlib.util,json,concurrent.futures
sys.dont_write_bytecode=True
sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).resolve().parent;BASE=R.parents[2]
s=importlib.util.spec_from_file_location('monitor',BASE/'上线行为持续监控'/'monitor.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
import winreg
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
qs={
 'login_versions':"SELECT created_at_str,server_id,app_version,attribute4,to_hex(sha256(to_utf8(coalesce(open_udid,'')))) open_udid_sha256,to_hex(sha256(to_utf8(coalesce(device_id,'')))) device_id_sha256 FROM v1090.ods_user_login WHERE partition_date BETWEEN '2026-11-01' AND '2026-11-02' AND user_id='2599280' ORDER BY created_at",
 'watermarks':"SELECT 'activity' source,max(created_at_str) latest FROM v1090.ods_user_activity WHERE partition_date='2026-11-02' AND server_id='2660' UNION ALL SELECT 'event',max(created_at_str) FROM v1090.ods_user_event WHERE partition_date='2026-11-02' AND server_id='2660'"
}
def run(kv):
 n,s=kv;(R/(n+'.sql')).write_text(s,encoding='utf-8');rows=m.query(n,s,R);print(n,len(rows),json.dumps(rows,ensure_ascii=False),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as p:
 list(p.map(run,qs.items()))
