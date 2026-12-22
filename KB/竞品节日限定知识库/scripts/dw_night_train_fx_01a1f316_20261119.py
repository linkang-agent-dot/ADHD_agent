"""Render original train rigid FX into an isolated night revision.
Never overwrites any previously frozen body/GIF/manifest.
"""
import inspect,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lz_march_blender_20261119 import guard
import dw_single_rig_render_20261119 as source
B=source.BASE/'four_transform';source.BASE=B
def existing_animated(folder,name):
 p=folder/(name+'_original_walk.glb');assert p.is_file()
 return p,json.loads((folder/'original_walk_samples.json').read_text(encoding='utf-8'))
source.original.animated_glb=existing_animated
code=inspect.getsource(source.render)
replacements=[
 ('from dw_track_blender_r2_20261119 import add_original_track','from dw_train_fresnel_blender_20261119 import add_original_train_fx as add_original_track'),
 ("BASE/'track_r2'/name if track_r2 else folder","BASE/'fresnel_night_01a1f316'/name if track_r2 else folder"),
 ("out=output_folder/('frames' if track_r2 else 'frames_source_basis');out.mkdir(exist_ok=True)","output_folder.mkdir(parents=True,exist_ok=True);out=output_folder/('frames' if track_r2 else 'frames_source_basis');out.mkdir(exist_ok=True)"),
 ("evidence['track_restoration']=track_meta","evidence['rigid_effect_restoration']=track_meta"),
 ("evidence['revision']='track_r2'","evidence['revision']='night_original_train2FX_01a1f316'")]
for old,new in replacements:
 assert code.count(old)==1,(old,code.count(old));code=code.replace(old,new)
namespace=dict(source.__dict__);exec(compile(code,__file__,'exec'),namespace)
if __name__=='__main__':
 guard();namespace['render']('WorldTroopSkin_Huochetou',track_r2=True)
