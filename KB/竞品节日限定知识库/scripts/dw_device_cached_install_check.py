"""Read only cached XAPK identity and prior AWM package inventories. No device calls."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
cache=Path(r'D:\gamelab_cache\la_device_presentation_20261117');kb=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\LA_真机展示\DW')
manifest=Path(r'D:\gamelab_cache\dw_native_20261117\apk_settings\range_2177036083_2177038941.bin')
identity=json.loads(manifest.read_text(encoding='utf-8'))
package=identity['package_name'];assert package=='com.readygo.dark.gp' and identity['version_name']=='1.250.670'
job='20261117-153354-f422f5';out=cache/'viewer_results'/job/'out'/job
evidence=[]
for name in ['protected-package-list-before.txt','protected-package-list-after.txt']:
    p=out/name;lines=p.read_text(encoding='utf-8-sig').splitlines()
    exact=[line for line in lines if line.rsplit('=',1)[-1].strip()==package or line.strip()=='package:'+package]
    evidence.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'scope':'pm list packages -3 -f, prior completed exclusive OnePlus task','package_lines':len([line for line in lines if line.startswith('package:')]),'exact_matches':exact})
assert all(not e['exact_matches'] for e in evidence)
cleanpath=cache/'viewer_results/20261117-153540-8c3b88/out/20261117-153540-8c3b88/cleanup.json'
clean=json.loads(cleanpath.read_text(encoding='utf-8-sig'));assert clean['other_packages_unchanged']
report={'checked_at_utc':datetime.now(timezone.utc).isoformat(),'identity_source':str(manifest),'identity_source_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),'source_identity':{k:identity[k] for k in ['package_name','version_name','version_code','split_apks']},'device_serial':'5a6cd7d3','prior_inventory_job':job,'inventories':evidence,'matching_original_package_installed_in_cached_inventory':False,'entry_evidence':'No existing launcher/guest progress/unowned-skin-preview evidence for this exact package; no launch performed.','scope_limit':'Cached prior package snapshots only; not a newly queried live inventory. This task made no device/API/network calls.','new_device_job_submitted':False,'app_installed_launched_or_data_changed':False,'subsequent_owned_viewer_cleanup_evidence':str(cleanpath)}
(kb/'原客户端已装只读排查.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'report':str(kb/'原客户端已装只读排查.json'),'package':package,'version':identity['version_name'],'installed_in_cached_inventory':False,'new_device_jobs':0,'preview_entry_verified':False},ensure_ascii=False))
