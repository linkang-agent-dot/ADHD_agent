"""Isolated sequential original FX-mesh render; preserves old frozen artifacts."""
import json,sys,inspect
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import dw_single_rig_render_20261119 as source
from lz_march_blender_20261119 import guard
BASE=source.BASE
def existing(folder,name):
 p=folder/(name+'_original_walk.glb');assert p.is_file(),p
 return p,json.loads((folder/'original_walk_samples.json').read_text(encoding='utf-8'))
source.original.animated_glb=existing
code=inspect.getsource(source.render)
for old,new in [
 ('from dw_track_blender_r2_20261119 import add_original_track','from dw_night_add_mesh_fx_01a1f316_20261119 import add as add_original_track'),
 ("BASE/'track_r2'/name if track_r2 else folder","OUTPUT/name if track_r2 else folder"),
 ("out=output_folder/('frames' if track_r2 else 'frames_source_basis');out.mkdir(exist_ok=True)","output_folder.mkdir(parents=True,exist_ok=True);out=output_folder/('frames' if track_r2 else 'frames_source_basis');out.mkdir(exist_ok=True)"),
 ("evidence['track_restoration']=track_meta","evidence['rigid_effect_restoration']=track_meta"),
 ("evidence['revision']='track_r2'","evidence['revision']='night_independent_meshes_r2_normalized_color_01a1f316'")]:
 assert code.count(old)==1,old;code=code.replace(old,new)
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 for name in args:
  guard();source.BASE=BASE if name=='WorldTroopSkin_VehicleAiXinChe' else BASE/'four_transform'
  ns=dict(source.__dict__);ns['OUTPUT']=BASE/'night_independent_meshes_r2_01a1f316';exec(compile(code,__file__,'exec'),ns);ns['render'](name,track_r2=True)
