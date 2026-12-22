"""Prepare missing registered media landing pages without rewriting any existing landing."""
import argparse,json
from pathlib import Path
from gallery_media_volumes import STATE,read,write,make_volume_index
from gallery_external_media import sha
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir
    old={v['name'] for v in read(e/'inputs/media-manifest-before.json')['volumes']};state=read(STATE);added=[]
    for v in state['volumes']:
        p=STATE.parent/'volume-sites'/v['name']/'index.html'
        if v['name'] in old:assert p.is_file();continue
        if not p.exists():make_volume_index(v['name'])
        added.append(dict(name=v['name'],path=str(p),sha256=sha(p)))
    assert added;write(e/'added-volume-landings.json',dict(result='PREPARED',volumes=added,old_landings_unchanged=True))
    p=e/'inspection.json';d=read(p);d['targets']=list(dict.fromkeys(d['targets']+[v['path'] for v in added]));d['references'].append(str(e/'added-volume-landings.json'));write(p,d)
    p=e/'batch.json';cfg=read(p)
    for extra in ['volume-gate-local/verification.json','volume-gate-online/verification.json']:
        if extra not in cfg['extra_acceptance_proofs']:cfg['extra_acceptance_proofs'].append(extra)
    write(p,cfg)
    print(json.dumps(dict(result='PREPARED',volumes=added)))
if __name__=='__main__':main()
