"""Blender 打开 .blend 后：3D 视窗切材质预览、对准全部物体，方便人转着看。"""
import bpy
def setup():
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == 'VIEW_3D':
                sp = area.spaces.active; sp.shading.type = 'MATERIAL'; sp.overlay.show_floor = False
                region = [r for r in area.regions if r.type == 'WINDOW'][0]
                with bpy.context.temp_override(window=win, area=area, region=region):
                    bpy.ops.view3d.view_all(center=False)
    return None
bpy.app.timers.register(setup, first_interval=1.0)
