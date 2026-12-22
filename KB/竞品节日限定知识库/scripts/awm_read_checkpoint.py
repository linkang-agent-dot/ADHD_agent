"""Read only the safe checkpoint emitted by our probe; never retain raw UI/account logs."""
import argparse,json,os,subprocess
from pathlib import Path
ap=argparse.ArgumentParser(__doc__)
ap.add_argument('--job',required=True)
ap.add_argument('--out',type=Path,required=True,help='Save outside the synced input directory')
args=ap.parse_args()
assert args.out.resolve().is_relative_to(Path('D:/gamelab_cache').resolve())
awm=str(Path(os.environ['LOCALAPPDATA'])/'awm/bin/awm.exe')
log=subprocess.run([awm,'logs',args.job,'--tail','20'],capture_output=True,encoding='utf-8',check=True).stdout
rows=[x.split('PROBE_CHECKPOINT ',1)[1] for x in log.splitlines() if 'PROBE_CHECKPOINT ' in x]
if not rows:
    print(json.dumps({'job':args.job,'checkpoint_ready':False}))
else:
    d=json.loads(rows[-1]);assert d['job']==args.job
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_bytes((json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
    print(json.dumps(d,ensure_ascii=False))
