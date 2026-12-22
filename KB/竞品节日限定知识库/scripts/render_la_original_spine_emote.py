"""Render one original Spine 4.2 world-emote cycle, with no Unity or reconstructed project edits."""
import argparse,hashlib,json,math,threading,uuid
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright
ap=argparse.ArgumentParser(__doc__);ap.add_argument('--inputs',type=Path,required=True);ap.add_argument('--stem',required=True);ap.add_argument('--inspection',type=Path,required=True);ap.add_argument('--animation',help='Exact MapEmoji.animation override, never an invented motion');ap.add_argument('--fps',type=int,default=12);a=ap.parse_args()
assert a.inputs.is_dir() and 6<=a.fps<=24
source=json.loads(a.inspection.read_text(encoding='utf-8'));animation=next(r for r in source['mono'] if '_animationName' in r);data_asset=next(r for r in source['mono'] if 'skeletonJSON' in r)
assert animation['loop'] in [0,1] and animation['timeScale']==1 and source['objects'].get('ParticleSystem',0)==0
floats=dict(source['materials'][0]['floats']);assert floats['_StraightAlphaInput'] in [0,1] and floats['_PanelAlpha']==1
config={'stem':a.stem,'skeleton_file':source.get('skeleton_file',a.stem+'.skel'),'atlas_file':source.get('atlas_file',a.stem+'.atlas'),'animation':a.animation or animation['_animationName'],'loop':bool(animation['loop']),'pma':floats['_StraightAlphaInput']==0,'scale':data_asset['scale'],'fps':a.fps}
html=r'''<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#17212e}canvas{display:block}</style><canvas id="canvas" width="512" height="512"></canvas><script src="spine-webgl.js"></script><script>
const config=__CONFIG__,canvas=document.getElementById('canvas');
const context=new spine.ManagedWebGLRenderingContext(canvas,{alpha:true,premultipliedAlpha:false,preserveDrawingBuffer:true});
const gl=context.gl,manager=new spine.AssetManager(context),renderer=new spine.SceneRenderer(canvas,context);
manager.loadBinary(config.skeleton_file);manager.loadTextureAtlas(config.atlas_file);
let data,skeleton,state,duration,steps,stepTime,index=0;
function fresh(){skeleton=new spine.Skeleton(data);skeleton.setToSetupPose();state=new spine.AnimationState(new spine.AnimationStateData(data));state.setAnimation(0,config.animation,config.loop);state.apply(skeleton);skeleton.updateWorldTransform(spine.Physics.update);index=0;}
function advance(dt){skeleton.update(dt);state.update(dt);state.apply(skeleton);skeleton.updateWorldTransform(spine.Physics.update);}
function draw(transparent=false){gl.viewport(0,0,512,512);gl.clearColor(transparent?0:23/255,transparent?0:33/255,transparent?0:46/255,transparent?0:1);gl.clear(gl.COLOR_BUFFER_BIT);renderer.begin();renderer.drawSkeleton(skeleton,config.pma);renderer.end();}
window.ready=(async()=>{while(!manager.isLoadingComplete())await new Promise(r=>setTimeout(r,10));if(manager.hasErrors())throw new Error(JSON.stringify(manager.getErrors()));
const atlas=manager.get(config.atlas_file),loader=new spine.AtlasAttachmentLoader(atlas),binary=new spine.SkeletonBinary(loader);binary.scale=config.scale;
data=binary.readSkeletonData(manager.get(config.skeleton_file));const clip=data.findAnimation(config.animation);if(!clip)throw new Error('Original animation not found');duration=clip.duration;steps=Math.ceil(duration*config.fps);stepTime=duration/steps;if(!(duration>0&&duration<30&&steps<720))throw new Error('Unexpected original duration');
fresh();let bounds=[Infinity,Infinity,-Infinity,-Infinity];const offset=new spine.Vector2(),size=new spine.Vector2();
for(let i=0;i<steps;i++){if(i)advance(stepTime);skeleton.getBounds(offset,size);if(size.x>0&&size.y>0){bounds[0]=Math.min(bounds[0],offset.x);bounds[1]=Math.min(bounds[1],offset.y);bounds[2]=Math.max(bounds[2],offset.x+size.x);bounds[3]=Math.max(bounds[3],offset.y+size.y);}}
if(!bounds.every(Number.isFinite))throw new Error('No original geometry bounds');const side=Math.max(bounds[2]-bounds[0],bounds[3]-bounds[1])*1.18;
renderer.camera.position.x=(bounds[0]+bounds[2])/2;renderer.camera.position.y=(bounds[1]+bounds[3])/2;renderer.camera.viewportWidth=side;renderer.camera.viewportHeight=side;
fresh();const pixels=new Uint8Array(512*512*4),visible=[512,512,-1,-1];
for(let i=0;i<steps;i++){if(i)advance(stepTime);draw(true);gl.readPixels(0,0,512,512,gl.RGBA,gl.UNSIGNED_BYTE,pixels);for(let y=0;y<512;y++)for(let x=0;x<512;x++)if(pixels[(y*512+x)*4+3]>1){visible[0]=Math.min(visible[0],x);visible[1]=Math.min(visible[1],y);visible[2]=Math.max(visible[2],x);visible[3]=Math.max(visible[3],y);}}
if(visible[2]<visible[0])throw new Error('No visible original pixels');
renderer.camera.position.x+=((visible[0]+visible[2]+1)/1024-.5)*side;renderer.camera.position.y+=((visible[1]+visible[3]+1)/1024-.5)*side;
const fittedSide=side*Math.max(visible[2]-visible[0]+1,visible[3]-visible[1]+1)/512*1.18;renderer.camera.viewportWidth=fittedSide;renderer.camera.viewportHeight=fittedSide;
fresh();draw();window.renderMeta={spineVersion:data.version,animation:clip.name,duration,frames:steps,stepTime,bounds,geometryViewportSide:side,calibrationAlphaBounds:visible,viewportSide:fittedSide,viewportFit:'Full-cycle GPU alpha union, fixed across all frames, then re-rendered at native output size; no upscaling of small captures',bones:data.bones.length,slots:data.slots.length,atlasPages:atlas.pages.map(p=>({name:p.name,declaredWidth:p.width,declaredHeight:p.height,actualWidth:p.texture.getImage().width,actualHeight:p.texture.getImage().height})),animations:data.animations.map(a=>({name:a.name,duration:a.duration}))};return window.renderMeta;})();
window.step=()=>{if(index>0)advance(stepTime);draw();return {frame:index++,time:(index-1)*stepTime}};
</script>'''.replace('__CONFIG__',json.dumps(config))
class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path=='/render':
            b=html.encode();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
        else:super().do_GET()
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(a.inputs)));threading.Thread(target=server.serve_forever,daemon=True).start()
out=a.inputs.parent/'renders'/(a.stem+'_'+uuid.uuid4().hex[:8]);out.mkdir(parents=True)
errors=[];frames=[]
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={'width':512,'height':512},device_scale_factor=1);page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto('http://127.0.0.1:'+str(server.server_port)+'/render',wait_until='load')
        meta=page.evaluate('window.ready');assert meta['spineVersion'].startswith('4.2.') and not errors
        for i in range(meta['frames']):
            step=page.evaluate('window.step()');assert step['frame']==i
            p=out/f'frame_{i:04d}.png';page.locator('canvas').screenshot(path=str(p));frames.append(p)
        browser.close()
finally:server.shutdown();server.server_close()
assert not errors
images=[Image.open(p).convert('RGB') for p in frames]
assert any(ImageChops.difference(images[0],im).getbbox() for im in images[1:]),'Original clip did not change pixels'
sheet=Image.new('RGB',(128*8,128*math.ceil(len(images)/8)),(23,33,46))
for i,im in enumerate(images):sheet.paste(im.resize((128,128),Image.Resampling.LANCZOS),((i%8)*128,(i//8)*128))
sheet.save(out/'contact_all_frames.png');palette=sheet.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
indexed=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in images]
times=[round((i+1)*meta['stepTime']*100)*10-round(i*meta['stepTime']*100)*10 for i in range(meta['frames'])];assert min(times)>0
gif=out/(a.stem+'_原Spine完整周期.gif');indexed[0].save(gif,save_all=True,append_images=indexed[1:],duration=times,loop=0,optimize=False,disposal=2)
with Image.open(gif) as im:
    assert im.n_frames==meta['frames'];assert abs(sum(times)/1000-meta['duration'])<=.006
result={'status':'candidate_not_reviewed','source_inspection':str(a.inspection),'source_bundle':source['source'],'source_bundle_sha256':source['sha256'],'runtime':'Official spine-webgl 4.2.74; original data '+meta['spineVersion'],'runtime_sha256':hashlib.sha256((a.inputs/'spine-webgl.js').read_bytes()).hexdigest(),'animation':meta['animation'],'duration_seconds':meta['duration'],'frames':meta['frames'],'frame_durations_ms':times,'gif':str(gif),'gif_sha256':hashlib.sha256(gif.read_bytes()).hexdigest(),'contact_sheet':str(out/'contact_all_frames.png'),'render_metadata':meta,'source_config':config,'limits':'Original unmodified binary skeleton, atlas, decoded source texture and animation. 2D source reconstruction via matching Spine runtime; no client footage, world host or Unity-specific stencil/outline shader. Full-cycle fixed viewport, no added animation or transition.'}
(out/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'candidate':str(out/'result.json'),'duration_seconds':meta['duration'],'frames':meta['frames'],'contact_sheet':result['contact_sheet'],'page_errors':errors},ensure_ascii=False))
