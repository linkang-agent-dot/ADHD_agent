import bpy
from pathlib import Path
from mathutils import Vector
p=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\blender\WorldTroopSkin_Jingche')
bpy.ops.wm.open_mainfile(filepath=str(p/'original_motion_preview.blend'));s=bpy.context.scene;s.frame_set(1);s.render.resolution_x=256;s.render.resolution_y=256;c=s.camera;target=Vector(s['preview_target']);d=c.data.ortho_scale*2
for n,v in [('xp',(1,.3,.3)),('xm',(-1,.3,.3)),('yp',(.3,1,.3)),('ym',(.3,-1,.3)),('zp',(.3,.3,1)),('zm',(.3,.3,-1))]:
 c.location=target+Vector(v)*d;c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(p/('view_'+n+'.png'));bpy.ops.render.render(write_still=True)
