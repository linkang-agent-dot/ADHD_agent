"""Reconstruct the original 2D default two-infantry walk, using serialized timing and pivots."""
import hashlib,json,math,sys
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
from UnityPy.helpers.MeshHelper import MeshHandler
from PIL import Image
BASE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\puzzles_and_survival/march_motion')
ROOT=Path(__file__).resolve().parent.parent
source=BASE/'source/06334a6549b757b488b651838c2c5d0e.assetbundles'
prefab=ROOT/'美术资产/P&S_行军ArmySprite原组件_20261119.json'
audit=json.loads(prefab.read_text(encoding='utf-8'));rows=audit['rows']
gos={int(r['path_id']):r['data']['m_Name'] for r in rows if r['type']=='GameObject' and 'data' in r}
comps=[r for r in rows if r['type']=='MonoBehaviour' and 'data' in r and gos.get(r['data']['m_GameObject']['m_PathID'])=='ArmySprite' and 'frameTime' in r['data']]
assert len(comps)==2 and all(abs(r['data']['frameTime']-.1)<1e-7 for r in comps)
raw=source.read_bytes();env=UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw)
sprites={o.read_typetree()['m_Name']:o for o in env.objects if o.type.name=='Sprite'}
out=BASE/'default_infantry_candidate';out.mkdir(exist_ok=True)
metadata=[];sprite_frames=[]
for i in range(8):
    name=f'bubing_walk_2_{i}';o=sprites[name];tree=o.read_typetree();sp=o.read();im=sp.image.convert('RGBA')
    assert abs(tree['m_PixelsToUnits']-100)<1e-6
    mesh=MeshHandler(sp.m_RD,sp.object_reader.version);mesh.process();verts=mesh.m_Vertices
    bounds=[min(v[0] for v in verts),min(v[1] for v in verts),max(v[0] for v in verts),max(v[1] for v in verts)]
    expected=(round((bounds[2]-bounds[0])*100),round((bounds[3]-bounds[1])*100))
    if im.size!=expected:
        assert not any(u or v for u,v in mesh.m_UV0)
        rect=tree['m_RD']['textureRect'];offset=tree['m_RD']['textureRectOffset']
        assert abs(im.width-rect['width'])<1 and abs(im.height-rect['height'])<1
        logical=Image.new('RGBA',expected,(0,0,0,0))
        logical.alpha_composite(im,(round(offset['x']),round(expected[1]-offset['y']-im.height)))
        im=logical
    metadata.append({'name':name,'path_id':str(o.path_id),'rect':tree['m_Rect'],'pivot':tree['m_Pivot'],'ppu':tree['m_PixelsToUnits'],'size':im.size,'mesh_bounds':bounds})
    sprite_frames.append((im,bounds))
# Original fallback fighterModels["1"]=1 yields two infantry, scale=.9.
# The original implementation randomizes each start frame and subpixel y offset.
# These are one documented valid realization; no claim of a particular live march.
units=[{'x':-.129,'y':0.0,'frame_index':1},{'x':.162,'y':0.0,'frame_index':5}]
shadow_source=BASE/'source/3264d4bb4bfc17347a4e2cc58dfeaef7.assetbundles'
shadow_raw=shadow_source.read_bytes();shadow_env=UnityPy.load(shadow_raw[8:] if shadow_raw.startswith(b'UnityRawUnityFS\0') else shadow_raw)
shadow_obj=next(o for o in shadow_env.objects if o.path_id==-3057745237897335627)
shadow_sp=shadow_obj.read();assert shadow_sp.m_Name=='shadow'
shadow_image=shadow_sp.image.convert('RGBA');shadow_mesh=MeshHandler(shadow_sp.m_RD,shadow_sp.object_reader.version);shadow_mesh.process();v=shadow_mesh.m_Vertices
shadow_bounds=[min(p[0] for p in v),min(p[1] for p in v),max(p[0] for p in v),max(p[1] for p in v)]
assert shadow_image.size==(round((shadow_bounds[2]-shadow_bounds[0])*shadow_sp.m_PixelsToUnits),round((shadow_bounds[3]-shadow_bounds[1])*shadow_sp.m_PixelsToUnits))
scale=.9;angle=math.pi/4;frames=[];canvas=(384,320);zoom=3
for tick in range(8):
    im=Image.new('RGBA',canvas,(23,33,46,255))
    placements=[]
    for unit in units:
        x=unit['x']*math.cos(angle)*100;y=unit['x']*math.sin(angle)*100
        factor=scale*.3*zoom*100/shadow_sp.m_PixelsToUnits
        piece=shadow_image.resize((round(shadow_image.width*factor),round(shadow_image.height*factor)),Image.Resampling.LANCZOS)
        point=(round(canvas[0]/2+x*zoom+shadow_bounds[0]*100*scale*.3*zoom),round(230-y*zoom+.1*scale*100*zoom-shadow_bounds[3]*100*scale*.3*zoom))
        im.alpha_composite(piece,point)
    for unit in units:
        x=(unit['x']*math.cos(angle)-unit['y']*math.sin(angle))*100
        y=(unit['x']*math.sin(angle)+unit['y']*math.cos(angle))*100
        sprite,bounds=sprite_frames[(tick+unit['frame_index'])%8]
        w,h=sprite.size;factor=scale*zoom
        piece=sprite.resize((round(w*factor),round(h*factor)),Image.Resampling.LANCZOS)
        point=(round(canvas[0]/2+x*zoom+bounds[0]*100*factor),round(230-y*zoom-bounds[3]*100*factor))
        placements.append((y,piece,point))
    for _,piece,point in sorted(placements,key=lambda p:p[0],reverse=True):im.alpha_composite(piece,point)
    frames.append(im.convert('RGB'))
gif=out/'P&S_初始行军_默认步兵双人编队_原序列周期.gif'
frames[0].save(gif,save_all=True,append_images=frames[1:],duration=100,loop=0,optimize=False,disposal=2)
contact=Image.new('RGB',(384*4,320*2),(23,33,46))
for i,im in enumerate(frames):contact.paste(im,((i%4)*384,(i//4)*320))
contact.save(out/'contact_8frames.png')
with Image.open(gif) as im:
    assert im.n_frames==8
    durations=[]
    for i in range(im.n_frames):im.seek(i);durations.append(im.info['duration']);im.convert('RGB').load()
assert durations==[100]*8
receipt={'status':'candidate_not_published','game':'Puzzles & Survival','record':'puzzles_and_survival-skin-march-1','name':'初始','gif':str(gif),'sha256':hashlib.sha256(gif.read_bytes()).hexdigest(),'frames':8,'durations_ms':durations,'cycle_seconds':.8,'source_bundle':str(source),'source_sha256':hashlib.sha256(raw).hexdigest(),'prefab_evidence':str(prefab),'direction':2,'formation':units,'unit_scale':scale,'original_logic':['CommonLineItem:ArmyFormationSet fallback fighterModels[1]=1','MapConfig.ArmyXPositionList[1][1]={-.129,.162}','MapConfig.ArmyScaleList[1]=.9','CommonLineItem:CreateArmyModel frameCount=8','WorldMapLineItem:GetSpriteNameList frames0..7','WorldMapBaseSprite frameTime=.10000000149'],'sprites':metadata,'scope':'Original sprite gait and original valid two-unit formation. Root translation normalized to follow the unit. Shadows, runtime material and exact current-client appearance still under review; not accepted/published yet. No Unity launch or generated motion.'}
receipt['shadow']={'source':str(shadow_source),'sha256':hashlib.sha256(shadow_raw).hexdigest(),'path_id':str(shadow_obj.path_id),'name':'shadow','scale':.3,'local_y':-.1,'bounds':shadow_bounds}
receipt['scope']='Original sprite gait, original shadow, original valid two-unit infantry formation. Root translation normalized to follow the unit. Original source reconstruction, not native-client footage. Candidate under review; no Unity launch or generated motion.'
(out/'candidate.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'candidate':str(out/'candidate.json'),'contact':str(out/'contact_8frames.png'),'frames':8,'seconds':.8},ensure_ascii=False))
