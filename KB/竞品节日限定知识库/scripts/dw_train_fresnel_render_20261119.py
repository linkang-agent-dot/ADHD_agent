"""Isolated one-batch renderer; invoke only after root render-go and GPU idle."""
import inspect,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import dw_single_rig_render_20261119 as source
B=source.BASE/'four_transform';source.BASE=B
def existing_animated(folder,name):
    p=folder/(name+'_original_walk.glb');assert p.is_file();return p,json.loads((folder/'original_walk_samples.json').read_text(encoding='utf-8'))
source.original.animated_glb=existing_animated
code=inspect.getsource(source.render)
code=code.replace('from dw_track_blender_r2_20261119 import add_original_track','from dw_train_fresnel_blender_20261119 import add_original_train_fx as add_original_track')
code=code.replace("BASE/'track_r2'/name if track_r2 else folder","BASE/'fresnel_r1'/name if track_r2 else folder")
code=code.replace("out=output_folder/('frames' if track_r2 else 'frames_source_basis');out.mkdir(exist_ok=True)","output_folder.mkdir(parents=True,exist_ok=True);out=output_folder/('frames' if track_r2 else 'frames_source_basis');out.mkdir(exist_ok=True)")
code=code.replace("evidence['track_restoration']=track_meta","evidence['rigid_effect_restoration']=track_meta").replace("evidence['revision']='track_r2'","evidence['revision']='source_rigid_fresnel_r1'")
namespace=dict(source.__dict__);exec(compile(code,__file__,'exec'),namespace)
if __name__=='__main__':namespace['render']('WorldTroopSkin_Huochetou',track_r2=True)
