"""Run current-key acceptance and the due full regression sequentially."""
import argparse,json,subprocess,sys
from pathlib import Path
from gallery_external_media import sha

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--expected-A',type=int,default=65);ap.add_argument('--contact-name',default='LW后半第3批20_首中帧');ap.add_argument('--subset-verifier',default='verify_lw_half_explicit_subset.py',choices=['verify_lw_half_explicit_subset.py','verify_cityfx_classification.py','verify_lw_reviewed_media_batch.py','verify_gallery_combined_release.py','verify_construction_status.py','verify_ss_approved_observed_stills.py','verify_ss_native_and_alias_batch.py']);ap.add_argument('--reuse-passed-local',action='store_true');a=ap.parse_args();e=a.evidence_dir;s=Path(__file__).resolve().parent
    targets={p:sha(p) for p in json.loads((e/'inspection.json').read_text(encoding='utf-8'))['targets']}
    cases=[
      ('partition-online',a.subset_verifier,['--online','--expected-A',str(a.expected_A),'--contact-name',a.contact_name],e/'online/verification.json'),
      ('performance-online','verify_external_gallery.py',['--online','--output-dir',str(e/'performance-online'),'--first-screen-limit','2'],e/'performance-online/verification.json'),
      ('full-native-online','verify_native_gallery.py',['--online','--no-gui-write','--check-copy','--output-dir',str(e/'full-native-online')],e/'full-native-online/online-verification.json'),
      ('full-abc-local','verify_abc_appearance_scope.py',['--no-gui-write','--output-dir',str(e/'full-abc-local')],e/'full-abc-local/verification.json'),
      ('full-abc-online','verify_abc_appearance_scope.py',['--online','--no-gui-write','--output-dir',str(e/'full-abc-online')],e/'full-abc-online/online-verification.json'),
      ('full-delta-local','verify_approved_delta4_gallery.py',['--output-dir',str(e/'full-delta-local')],e/'full-delta-local/verification.json'),
      ('full-delta-online','verify_approved_delta4_gallery.py',['--online','--output-dir',str(e/'full-delta-online')],e/'full-delta-online/online-verification.json')]
    receipts=[]
    for label,script,args,receipt in cases:
        if a.reuse_passed_local and label in ['full-abc-local','full-delta-local'] and receipt.exists():
            prior=json.loads(receipt.read_text(encoding='utf-8'))
            assert prior['result']=='PASS' and prior['views'] and all(all(v['tested_targets'].get(p)==digest for p,digest in targets.items()) for v in prior['views']),'Local receipt must match every current source target'
            receipts.append(str(receipt));print('REUSE SAME-SOURCE PASS '+label,flush=True);continue
        print('RUN '+label,flush=True)
        log=e/(label+'.log')
        with log.open('w',encoding='utf-8') as f:r=subprocess.run([sys.executable,'-X','utf8',str(s/script),'--evidence-dir',str(e),*args],stdout=f,stderr=subprocess.STDOUT)
        assert r.returncode==0,(label,str(log))
        d=json.loads(receipt.read_text(encoding='utf-8'));assert d['result']=='PASS',(label,str(receipt))
        receipts.append(str(receipt));print('PASS '+label,flush=True)
    (e/'sequential-regression.json').write_text(json.dumps({'result':'PASS','receipts':receipts},ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
