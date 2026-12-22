"""Isolated R3 pixel framing: full original interval foreground union, source motion unchanged."""
import hashlib,json,shutil
from pathlib import Path
from datetime import datetime
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');P=E/'UnityProjectNexgenR2';Q=E/'UnityProjectNexgenR3';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert not Q.exists();assert shutil.disk_usage('D:/').free>=5*2**30 and shutil.disk_usage(E).free>=8*2**30
for name in ['Assets','Packages','ProjectSettings','Library']:shutil.copytree(P/name,Q/name,ignore=shutil.ignore_patterns('*.lock','*.tmp'))
for name in ['caches','wrapper']:
 if (P/'.gradle'/name).is_dir():shutil.copytree(P/'.gradle'/name,Q/'.gradle'/name,ignore=shutil.ignore_patterns('*.lock','*.tmp'))
for name in ['outputs','Temp']:(Q/name).mkdir(exist_ok=True)
player=Q/'Assets/Preview/SsNativePlayer.cs';code=player.read_text(encoding='utf-8')
def replace(old,new):
 global code
 assert code.count(old)==1,(old,code.count(old));code=code.replace(old,new)
replace('public bool capture;','public bool capture,pixelFit;')
replace('public float orthoSize;','public float orthoSize;public int pixelFitFrames,pixelUnionX0,pixelUnionY0,pixelUnionX1,pixelUnionY1;public string framingMethod="Conservative original renderer bounds";')
anchor='   ok=false;try{CreateActor();ev.phase="capturing_original_motion";Save();ok=true;}catch(Exception ex){Fail(ex.ToString());}if(!ok)yield break;'
insert='''   if(cfg.pixelFit){
    ok=false;try{CreateActor();ev.phase="measuring_original_foreground_pixels";ev.pixelUnionX0=cfg.width;ev.pixelUnionY0=cfg.height;ev.pixelUnionX1=ev.pixelUnionY1=0;Save();ok=true;}catch(Exception ex){Fail(ex.ToString());}if(!ok)yield break;
    for(int i=0;i<count;i++){
     yield return new WaitForEndOfFrame();ok=false;
     try{CheckMaterials();ReadNativeForeground(true);ok=true;}catch(Exception ex){Fail(ex.ToString());}if(!ok)yield break;
    }
    ok=false;try{
     if(ev.pixelUnionX1<=ev.pixelUnionX0||ev.pixelUnionY1<=ev.pixelUnionY0)throw new Exception("No original foreground pixels");
     float cx=(ev.pixelUnionX0+ev.pixelUnionX1)*.5f/cfg.width-.5f,cy=(ev.pixelUnionY0+ev.pixelUnionY1)*.5f/cfg.height-.5f;
     cam.transform.position+=cam.transform.right*(cx*2*cam.orthographicSize*cam.aspect)+cam.transform.up*(cy*2*cam.orthographicSize);
     float fraction=Mathf.Max((float)(ev.pixelUnionX1-ev.pixelUnionX0)/cfg.width,(float)(ev.pixelUnionY1-ev.pixelUnionY0)/cfg.height);
     cam.orthographicSize*=fraction*Mathf.Max(1.05f,cfg.padding);ev.cameraPosition=cam.transform.position;ev.orthoSize=cam.orthographicSize;ev.framingMethod="Full original interval native foreground union; fixed camera; fresh actor capture; every recorded frame pixel edges checked";Destroy(actor);ok=true;
    }catch(Exception ex){Fail(ex.ToString());}if(!ok)yield break;
    yield return null;
   }
'''
replace(anchor,insert+anchor)
replace('  void CheckEdges(){foreach','  void CheckEdges(){if(cfg.pixelFit){ReadNativeForeground(false);return;}foreach')
anchor='  void Capture(string file)'
method='''  void ReadNativeForeground(bool measure){
   var rt=new RenderTexture(cfg.width,cfg.height,24,RenderTextureFormat.ARGB32);rt.Create();var old=RenderTexture.active;Texture2D tex=null;
   try{RenderPipeline.SubmitRenderRequest(cam,new SsFrameRequest{destination=rt});RenderTexture.active=rt;tex=new Texture2D(cfg.width,cfg.height,TextureFormat.RGB24,false);tex.ReadPixels(new Rect(0,0,cfg.width,cfg.height),0,0);tex.Apply();var pixels=tex.GetPixels32();int count=0;
    for(int y=0;y<cfg.height;y++)for(int x=0;x<cfg.width;x++){var p=pixels[y*cfg.width+x];if(p.r==85&&p.g==97&&p.b==111)continue;count++;if(x==0||y==0||x==cfg.width-1||y==cfg.height-1)throw new Exception("Original foreground touches fixed preview pixel edge");if(measure){ev.pixelUnionX0=Math.Min(ev.pixelUnionX0,x);ev.pixelUnionY0=Math.Min(ev.pixelUnionY0,y);ev.pixelUnionX1=Math.Max(ev.pixelUnionX1,x+1);ev.pixelUnionY1=Math.Max(ev.pixelUnionY1,y+1);}}
    if(count==0)throw new Exception("Original foreground empty");if(measure)ev.pixelFitFrames++;
   }finally{RenderTexture.active=old;if(tex!=null)Destroy(tex);rt.Release();Destroy(rt);}
  }
'''
replace(anchor,method+anchor);player.write_text(code,encoding='utf-8')
p=Q/'Assets/Editor/SsNativeBuild.cs';s=p.read_text(encoding='utf-8');assert s.count(str(P))==1;p.write_text(s.replace(str(P),str(Q)),encoding='utf-8');s=(E/'build_ss_nexgen_r2.ps1').read_text(encoding='utf-8-sig');assert str(P) in s;(E/'build_ss_nexgen_r3.ps1').write_text(s.replace(str(P),str(Q)),encoding='utf-8-sig')
semantic=read(P/'outputs/semantic-source.json');semantic.update(at=datetime.now().astimezone().isoformat(),parent_R2_input=str(E/'原生输入/ss_back_nexgen4_r2/input.json'),parent_R2_input_sha256=sha(E/'原生输入/ss_back_nexgen4_r2/input.json'),changes_from_R2=['Optional pixelFit only: first original renderer bounds ensure wide frame, replay original interval and measure every native foreground pixel, fit fixed camera to union, then capture a fresh original actor at native speed. No source PS/Animator/material changes.','PixelFit replaces overly conservative renderer-AABB edge rejection with exact native foreground pixel edge rejection at every captured frame. Original material and identity gates unchanged.','All original frames remain archived; no upscaling, repaint, source component disable/removal, or manual animation trigger.'],source_files={str(p.relative_to(Q)):sha(p) for p in (Q/'Assets').rglob('*') if p.is_file() and p.suffix in ('.cs','.asmdef','.xml')});(Q/'outputs/semantic-source.json').write_text(json.dumps(semantic,ensure_ascii=False,indent=2),encoding='utf-8');(Q/'outputs/android-prepared.json').write_text(json.dumps({'runtime_version':'ss_nexgen_r3','project':str(Q),'asset_free':True},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'project':str(Q),'launcher':str(E/'build_ss_nexgen_r3.ps1'),'source_assets_unchanged':True},ensure_ascii=False))
