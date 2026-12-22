"""Sequential existing source adapters, one aggregate overlay/cache transaction scope."""
import argparse,os,sys
from pathlib import Path
from prepare_gallery_combined_release import read,run,aggregate,S
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json');assert a.apply and not (e/'attachment.json').exists()
 for part in cfg['partitions']:
  child=Path(part['evidence_dir']);assert not (child/'attachment.json').exists();run(sys.executable,'-X','utf8',S/part['attach_script'],'--evidence-dir',child,'--apply')
 # Hardlink immutable D snapshots instead of duplicating the large dynamic cache.
 for src,dst in [(Path(cfg['partitions'][0]['evidence_dir'])/'overlay_before.json',e/'overlay_before.json'),(Path(cfg['partitions'][1]['evidence_dir'])/'dynamic_audit_before.json',e/'dynamic_audit_before.json')]:os.link(src,dst)
 aggregate(e,True)
if __name__=='__main__':main()
