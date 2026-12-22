"""Version the asset-free host for full-interval rendered-pixel camera fit, preserving v4 snapshots."""
import json,hashlib,shutil
from pathlib import Path
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');P=E/'UnityProject';A=P/'Assets/Preview/SsNativePlayer.cs';code=A.read_text(encoding='utf-8-sig');assert hashlib.sha256(A.read_bytes()).hexdigest()=='29bb326db62a8fc796bcf78c4c376104fdb217ad3444d53063526c8c72a58e9f'
D=E/'宿主源码/v5_像素取景';assert not D.exists();D.mkdir(parents=True);shutil.copyfile(A,D/'SsNativePlayer_before.cs')
code=code.replace('public bool capture;public Vector3 cameraEuler;','public bool capture,pixelFit;public Vector3 cameraEuler;')
code=code.replace('public float orthoSize;public List<string> materials=', 'public float orthoSize;public bool pixelFit;public List<string> pixelFitEvidence=new List<string>();public List<string> materials=')
old='   yield return null;\n   ok=false;try{CreateActor();ev.phase="capturing_original_motion";Save();ok=true;}'
new='   yield return null;\n   if(cfg.pixelFit){ev.pixelFit=true;yield return FitOriginalRenderedPixels(count);if(pixelFitFailed)yield break;}\n   ok=false;try{CreateActor();ev.phase="capturing_original_motion";Save();ok=true;}'
assert old in code;code=code.replace(old,new)
anchor='  void CreateActor(){';assert anchor in code
methods='''  bool pixelFitFailed;
  bool IsBackground(Color32 c){return c.r==85&&c.g==97&&c.b==111;}
  Texture2D ReadOriginalPixels(){var rt=new RenderTexture(cfg.width,cfg.height,24,RenderTextureFormat.ARGB32);rt.Create();var old=RenderTexture.active;RenderPipeline.SubmitRenderRequest(cam,new SsFrameRequest{destination=rt});RenderTexture.active=rt;var tex=new Texture2D(cfg.width,cfg.height,TextureFormat.RGB24,false);tex.ReadPixels(new Rect(0,0,cfg.width,cfg.height),0,0);tex.Apply();RenderTexture.active=old;rt.Release();Destroy(rt);return tex;}
  IEnumerator FitOriginalRenderedPixels(int count){
   for(int pass=0;pass<3;pass++){
    bool ok=false;try{CreateActor();ev.phase="measuring_original_rendered_pixels_"+pass;Save();ok=true;}catch(Exception ex){pixelFitFailed=true;Fail(ex.ToString());}if(!ok)yield break;
    int x0=cfg.width,y0=cfg.height,x1=-1,y1=-1;bool touches=false;
    for(int i=0;i<count;i++){
     yield return new WaitForEndOfFrame();ok=false;
     try{CheckMaterials();var tex=ReadOriginalPixels();var px=tex.GetPixels32();for(int y=0;y<cfg.height;y++)for(int x=0;x<cfg.width;x++){var c=px[y*cfg.width+x];if(IsBackground(c))continue;x0=Math.Min(x0,x);y0=Math.Min(y0,y);x1=Math.Max(x1,x);y1=Math.Max(y1,y);if(x==0||y==0||x==cfg.width-1||y==cfg.height-1)touches=true;if(c.r==255&&c.g==0&&c.b==255)throw new Exception("Exact magenta in original pixel-fit measurement");}Destroy(tex);ok=true;}catch(Exception ex){pixelFitFailed=true;Fail(ex.ToString());}if(!ok)yield break;
    }
    ok=false;try{if(x1<x0||y1<y0)throw new Exception("No rendered foreground in complete original interval");float oldSize=cam.orthographicSize;float scale=touches?1.7f:Mathf.Max((x1-x0+1f)/cfg.width,(y1-y0+1f)/cfg.height)*Mathf.Max(cfg.padding,1.1f);float cx=(x0+x1+1f)/(2*cfg.width),cy=(y0+y1+1f)/(2*cfg.height);cam.transform.position+=cam.transform.right*((cx-.5f)*oldSize*2*cam.aspect)+cam.transform.up*((cy-.5f)*oldSize*2);if(touches||scale<.9f||scale>1.1f)cam.orthographicSize=oldSize*scale;ev.pixelFitEvidence.Add("pass="+pass+" originalFrames="+count+" box="+x0+","+y0+","+x1+","+y1+" touches="+touches+" size="+oldSize+"->"+cam.orthographicSize);ev.cameraPosition=cam.transform.position;ev.orthoSize=cam.orthographicSize;Save();Destroy(actor);ok=true;}catch(Exception ex){pixelFitFailed=true;Fail(ex.ToString());}if(!ok)yield break;
    yield return null;
   }
  }
'''
code=code.replace(anchor,methods+anchor);code=code.replace('void CheckEdges(){foreach','void CheckEdges(){if(cfg.pixelFit)return;foreach')
old='tex.Apply();File.WriteAllBytes(file,tex.EncodeToPNG());';new='tex.Apply();if(cfg.pixelFit){var px=tex.GetPixels32();for(int x=0;x<cfg.width;x++)if(!IsBackground(px[x])||!IsBackground(px[(cfg.height-1)*cfg.width+x]))throw new Exception("Rendered original pixels touch top/bottom edge");for(int y=0;y<cfg.height;y++)if(!IsBackground(px[y*cfg.width])||!IsBackground(px[y*cfg.width+cfg.width-1]))throw new Exception("Rendered original pixels touch left/right edge");}File.WriteAllBytes(file,tex.EncodeToPNG());';assert old in code;code=code.replace(old,new);A.write_text(code,encoding='utf-8');shutil.copyfile(A,D/'SsNativePlayer.cs')
B=P/'Assets/Editor/SsNativeBuild.cs';build=B.read_text(encoding='utf-8-sig');shutil.copyfile(B,D/'SsNativeBuild_before.cs');build=build.replace('outputs/SsOriginalCapture.apk','outputs/v5/SsOriginalCapture_v5.apk').replace('outputs/build-result.json','outputs/v5/build-result.json').replace('bundleVersion="0.1.0"','bundleVersion="0.5.0"').replace('bundleVersionCode=1;','bundleVersionCode=5;');B.write_text(build,encoding='utf-8');shutil.copyfile(B,D/'SsNativeBuild.cs')
out=P/'outputs/v5';out.mkdir();prep=json.loads((P/'outputs/android-prepared.json').read_text(encoding='utf-8-sig'));prep.update(runtime_version='v5',source_change='Only neutral preview-camera fitting uses complete native rendered foreground; original source components/passes/time unchanged; final per-frame actual-pixel edge guard retained.');(out/'android-prepared.json').write_text(json.dumps(prep,ensure_ascii=False,indent=2),encoding='utf-8')
script=(E/'build_ss_host.ps1').read_text(encoding='utf-8-sig');script=script.replace("$previewOut = Join-Path $previewProject 'outputs'","$previewOut = Join-Path $previewProject 'outputs/v5'");(E/'build_ss_host_v5.ps1').write_text(script,encoding='utf-8-sig');print(json.dumps({'project':str(P),'before_snapshot':str(D),'new_APK_output':str(out/'SsOriginalCapture_v5.apk'),'v4_outputs_overwritten':False},ensure_ascii=False))
