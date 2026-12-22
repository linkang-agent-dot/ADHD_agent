"""Two original static world cities: no animation, no rebuilt shape or invented parts."""
import bpy,json,sys,itertools,hashlib,shutil
from pathlib import Path
from mathutils import Matrix,Vector,Quaternion
BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\static_cities')
S=Matrix(((1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))
for skin in ['17001','17002']:
    assert shutil.disk_usage('D:/').free>=5*2**30
    folder=BASE/skin;d=json.loads((folder/'source.json').read_text(encoding='utf-8'));bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=scene.render.resolution_y=768;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.film_transparent=True;scene.view_settings.view_transform='Standard';empties={};objects=[]
    for n in d['nodes']:
        ob=bpy.data.objects.new(n['name'],None);scene.collection.objects.link(ob);empties[n['id']]=ob
    for n in d['nodes']:
        ob=empties[n['id']];ob.parent=empties.get(n['parent']);q=n['rotation'];m=Matrix.LocRotScale(Vector([n['position'][k] for k in 'xyz']),Quaternion((q['w'],q['x'],q['y'],q['z'])),Vector([n['scale'][k] for k in 'xyz']));ob.matrix_local=S@m@S
    for p in d['parts']:
        mesh=bpy.data.meshes.new('original_mesh');mesh.from_pydata([(v[0],v[2],v[1]) for v in p['vertices']],[],[(t[2],t[1],t[0]) for t in p['triangles']]);mesh.update();uv=mesh.uv_layers.new(name='OriginalUV0')
        for poly in mesh.polygons:
            for loop in poly.loop_indices:uv.data[loop].uv=p['uv'][mesh.loops[loop].vertex_index][:2]
        ob=bpy.data.objects.new('OriginalWorldMesh',mesh);scene.collection.objects.link(ob);ob.parent=empties[p['node']];objects.append(ob)
        mat=bpy.data.materials.new(p['material_name']);mat.use_nodes=True;nodes=mat.node_tree.nodes;nodes.clear();links=mat.node_tree.links;output=nodes.new('ShaderNodeOutputMaterial');shader=nodes.new('ShaderNodeEmission');texture=nodes.new('ShaderNodeTexImage');texture.image=bpy.data.images.load(p['texture']);texture.interpolation='Linear';texture.extension='REPEAT'
        uvn=nodes.new('ShaderNodeUVMap');uvn.uv_map='OriginalUV0';scale=nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';st=p['texture_st'];scale.inputs[1].default_value=(st['m_Scale']['x'],st['m_Scale']['y'],1);offset=nodes.new('ShaderNodeVectorMath');offset.operation='ADD';offset.inputs[1].default_value=(st['m_Offset']['x'],st['m_Offset']['y'],0);links.new(uvn.outputs[0],scale.inputs[0]);links.new(scale.outputs[0],offset.inputs[0]);links.new(offset.outputs[0],texture.inputs['Vector']);links.new(texture.outputs['Color'],shader.inputs['Color']);links.new(shader.outputs[0],output.inputs['Surface']);ob.data.materials.append(mat)
    bpy.context.view_layer.update();points=[ob.matrix_world@Vector(c) for ob in objects for c in ob.bound_box];low=Vector(tuple(min(p[i] for p in points) for i in range(3)));high=Vector(tuple(max(p[i] for p in points) for i in range(3)));center=(low+high)/2;extent=max(high-low)
    bpy.ops.object.camera_add(location=center+Vector((1,-1,1))*extent*2);camera=bpy.context.object;camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.clip_start=.001;camera.data.clip_end=extent*20;scene.camera=camera;bpy.context.view_layer.update();inv=camera.matrix_world.inverted();view=[inv@p for p in points];camera.data.ortho_scale=max(max(abs(p.x),abs(p.y)) for p in view)*2*1.15
    output=folder/(skin+'_原world静图.png');scene.render.filepath=str(output);bpy.ops.render.render(write_still=True)
    evidence={'id':skin,'png':str(output),'png_sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'camera':list(camera.location),'camera_ortho':camera.data.ortho_scale,'all_original_meshes':len(objects),'source':str(folder/'source.json'),'original_shader_runtime_equivalence':False,'qualified':'pending_visual_review'}
    (folder/'render_evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8');print('STATIC_CITY_DONE',skin,flush=True)
