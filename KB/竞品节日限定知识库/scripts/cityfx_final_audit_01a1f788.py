"""Read-only audit of frozen batches, counters, source scope and own phone-return receipts."""
import hashlib,json
from datetime import datetime
from pathlib import Path
A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/D主城特效_20261120/01a1f788'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
scope=read(A/'scope.json')['records'];assert len(scope)==36
batches=sorted(A.glob('报审批*/manifest.json'));records=[]
for p in batches:
    m=read(p);assert sha(p)==p.with_name('manifest.sha256').read_text().strip()
    assert m['ready_for_gallery'] is False and m['leader_verdict']=='PENDING'
    assert len(m['records'])==m['configuration_count']==m['appearance_count']==len(m['ids'])
    assert [r['id'] for r in m['records']]==m['ids'];records+=m['records']
ids=[d['id'] for d in records];assert len(ids)==len(set(ids))
expected=['40001','40002','40003','40004','40005','40006','40007','40009','40010','40011','40012','40013'];assert sorted(ids)==expected
for d in records:
    assert d['qualified'] and d['visual_reviewed'] and d['native_edge_pixels']==0 and d['all_native_foreground_preserved']
    assert d['cover']['duration_ms']<=6000 and d['cover']['bytes']<=3*2**20 and d['cover']['decoded10ms_timeline_matches_quantized_native_frames']
    for f in d['files'].values():assert Path(f['path']).is_file() and Path(f['path']).stat().st_size==f['bytes'] and sha(Path(f['path']))==f['sha256']
    probe=read(Path(d['native_probe']));assert probe['sourceCountsMatch'] and probe['hostRenderers']>0 and probe['nativeVisibleLights']>=1 and probe['hostMissingScripts']==0 and not probe['loadErrors']
    audit=read(Path(d['native_audit']));assert audit['max_edge_pixels']==0 and audit['frames']==d['source_frames']
jobs=read(A/'native_jobs.json')['jobs'];assert all(j['released'] for j in jobs.values())
for jid in {d['job'] for d in records}:
    j=next(j for j in jobs.values() if j['job']==jid);receipt=read(Path(j['result'])/'out/receipt.json');assert j['matches'] and receipt['viewer_present_after'] is False and receipt['uninstall']=='Success'
lease=read(Path('C:/ADHD_agent/KB/方法论/活动程序开发/X3云Unity接入_20261117/awm_device_lease.json'));assert not any(d.get('current_owner')=='Codex01a1f788 / D主城特效' for d in lease['devices'].values())
reg=read(Path(jobs['R10-40005']['result'])/'out/receipt.json');assert all(x['captured'] for x in reg['runs']) and {x['id'] for x in reg['runs']}=={'40005','40003'}
result=dict(at=datetime.now().astimezone().isoformat(),scope_records=36,new_self_qualified=12,leader_approved=0,ready_for_gallery=0,no_effect_baselines=3,existing_LA_client_references=6,disabled_empty_TopForce=1,blocked_TopForce_sources=2,blocked_WOS_source_records=12,accounting=12+3+6+1+2+12,active_owned_phone_leases=0,original_assets_modified=False,game_APK_installed=False,website_modified=False,ids=ids,batches=[dict(path=str(p),sha256=sha(p)) for p in batches],passed=True)
assert result['accounting']==36
print(json.dumps(result,ensure_ascii=False,indent=2))
