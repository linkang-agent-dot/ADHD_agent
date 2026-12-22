"""Stage an observation beside the proven encoder before an immutable AWM submission."""
import argparse,subprocess,sys,shutil,json
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--source-input',required=True);ap.add_argument('--source-job',required=True);ap.add_argument('--revision',required=True);a=ap.parse_args()
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');dest=E/'导出输入'/a.revision;assert not dest.exists()
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('ss_bulk_encode_stage_01a1f316_20261120.py')),'--source-input',a.source_input,'--source-job',a.source_job,'--revision',a.revision,'--allow-running-source'],check=True)
shutil.copyfile(Path(__file__).with_name('ss_shader_observe_worker_01a1f316.py'),dest/'observe.py')
print(json.dumps({'input':str(dest),'source_job':a.source_job,'command':'python observe.py','qualified_count':0},ensure_ascii=False))
