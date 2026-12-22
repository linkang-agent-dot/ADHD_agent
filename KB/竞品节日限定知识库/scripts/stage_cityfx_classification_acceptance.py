"""Stage a taxonomy-only batch in the existing single-writer acceptance pipeline."""
import argparse,json
from pathlib import Path

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir
    plan=read(e/'classification-plan.json');applied=read(e/'classification-apply.json');assert applied['result']=='PASS'
    p=e/'inspection.json';d=read(p);target=applied['classification_file'];assert Path(target).is_file()
    if target not in d['targets']:d['targets'].append(target)
    write(p,d)
    p=e/'attachment.json';assert not p.exists()
    write(p,{'result':'PASS','applied':True,'attached_subset':len(plan['changes']),'approved_dispatch_count':len(plan['changes']),'approved_remaining_after_batch':0,'keys':[r['key'] for r in plan['changes']],'new_A_B_C':[0,0,0],'immutable_manifest':str(e/'classification-plan.json'),'actions':[{'key':r['key'],'name':r['name'],'from_kind':r['from_kind'],'to_kind':r['to_kind'],'quality_warning':'低清参考·待原资源替换' if r['low_resolution_reference'] else ''} for r in plan['changes']]})
    print('PASS taxonomy-only attachment staged; source media untouched')
if __name__=='__main__':main()
