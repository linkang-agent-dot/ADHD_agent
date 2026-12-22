"""Collect immutable per-partition runtime receipts into the active GUI ledger."""
import argparse,json
from pathlib import Path
from gallery_external_media import sha

def read(p):
    raw=p.read_bytes()
    return json.loads(raw.decode('utf-16' if raw.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig'))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--receipt',type=Path,required=True);ap.add_argument('--include-full',action='store_true');ap.add_argument('--extra-proof',type=Path,action='append',default=[]);a=ap.parse_args();e=a.evidence_dir
    targets={p:sha(p) for p in read(e/'inspection.json')['targets']};runtime={}
    paths=[e/'local/verification.json',e/'online/verification.json',e/'performance-online/verification.json']
    paths += a.extra_proof
    if a.include_full:
        assert read(e/'sequential-regression.json')['result']=='PASS'
        paths += [e/'full-native-local/verification.json',e/'full-native-online/online-verification.json',e/'full-abc-local/verification.json',e/'full-abc-online/online-verification.json',e/'full-delta-local/verification.json',e/'full-delta-online/online-verification.json']
    for p in paths:
        d=read(p);assert d['result']=='PASS',p
        for v in d['views']:
            assert all(v['tested_targets'].get(k)==h for k,h in targets.items()),(p,v['view'])
            runtime[v['view']]={**v,'tested_targets':targets,'receipt':str(p)}
    g=read(e/'gui-evidence.json');g.update(targets=targets,runtime=list(runtime.values()),build={'status':'not_applicable','reason':'Static approved media attachment; Chromium exercised current generated JavaScript.'})
    (e/'gui-evidence.json').write_text(json.dumps(g,ensure_ascii=False,indent=2),encoding='utf-8')
    packet=read(e/'attachment.json');n=packet['attached_subset']
    r={'result':'RUNTIME_PASS_GUI_PENDING','url':'https://demo.tap4fun.com/gamelab-skin-library_c201/','new_A_B_C':packet.get('new_A_B_C',[n,0,0]),'this_subset':n,'remaining':packet['approved_remaining_after_batch'],'page_sha256':targets[str(Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html'))],'proofs':[{'path':str(p),'sha256':sha(p)} for p in paths],'gui_manifest':str(e/'gui-evidence.json'),'gui_views':len(runtime),'performance':read(e/'performance-online/verification.json')['performance'],'keys':packet['keys']}
    r['new_A_B_C_D']=packet.get('new_A_B_C_D',r['new_A_B_C']+[0])
    a.receipt.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'result':r['result'],'views':len(runtime),'new':n,'remaining':r['remaining']}))

if __name__=='__main__':main()
