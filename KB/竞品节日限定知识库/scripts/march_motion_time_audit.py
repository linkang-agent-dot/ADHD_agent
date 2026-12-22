"""Compare source clip endpoints and imported Blender action times."""
import bpy,json,math
from pathlib import Path
BASE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\blender')
for name in ['WorldTroopSkin_Dva02','WorldTroopSkin_Jingche']:
    folder=BASE/name;s=json.loads((folder/'original_walk_samples.json').read_text(encoding='utf-8'))
    first=s['frames'][0]['pose'];last=s['frames'][-1]['pose'];diffs=[]
    for path in first:
        q=first[path].get('q');r=last[path].get('q');dot=abs(sum(a*b for a,b in zip(q,r)))/(sum(a*a for a in q)*sum(b*b for b in r))**.5
        td=sum((a-b)**2 for a,b in zip(first[path].get('t',[]),last[path].get('t',[])))**.5
        diffs.append({'bone':path.rsplit('/',1)[-1],'rotation_degrees':2*math.acos(min(1,dot))*180/math.pi,'translation_delta':td})
    bpy.ops.wm.open_mainfile(filepath=str(folder/'original_motion_preview.blend'))
    print(json.dumps({'name':name,'fps':bpy.context.scene.render.fps,'source_duration':s['duration'],'source_endpoint_deltas':diffs,'actions':[{'name':a.name,'range':list(a.frame_range),'key_min':min(k.co.x for f in a.fcurves for k in f.keyframe_points),'key_max':max(k.co.x for f in a.fcurves for k in f.keyframe_points)} for a in bpy.data.actions]},ensure_ascii=False),flush=True)
