# -*- coding: utf-8 -*-
"""Unity Play 连续录屏（真录屏，替代连拍幻灯片）。

为什么：x3_flow_shot.burst 每张截图要走一次 unity bridge（0.5~0.7s/张），出片 1~2 帧/秒，动作中间全丢＝「断帧」。
ffmpeg gdigrab 抓窗口也不行：多屏 + DPI 混用时坐标对不上，且 Game 视图常有一半在屏外。
做法：在 Editor 里挂 EditorApplication.update 回调，每帧（按 --fps 节流）读 GameView.m_RenderTexture（☠ CaptureScreenshotAsTexture 在 update 回调里恒返回 null）→
Blit 缩到 --width → EncodeToJPG 落盘，文件名带 realtimeSinceStartup 时间戳；stop 后按真实时间差拼 VFR→CFR mp4（DX11 下 RT 上下颠倒，build 里 vflip）。

用法（库）：
  import x3_game_rec as rec
  rec.start(out_dir, fps=24, width=540)
  ... 驱动流程（点按钮 / GM），不需要 burst ...
  rec.stop(); rec.build(out_dir, out_mp4)
命令行：python x3_game_rec.py start <dir> [fps] [width] | stop | build <dir> <out.mp4>
"""
import os, subprocess, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import x3_actv_shot as s

KEY = 'x3_game_rec'


def start(out_dir, fps=24, width=540):
    os.makedirs(out_dir, exist_ok=True)
    for f in glob.glob(os.path.join(out_dir, 'f_*.jpg')):
        os.remove(f)
    d = os.path.abspath(out_dir).replace('/', chr(92))
    code = r'''var dom=System.AppDomain.CurrentDomain;var old=dom.GetData("%(k)s") as UnityEditor.EditorApplication.CallbackFunction;if(old!=null)UnityEditor.EditorApplication.update-=old;
var dir=@"%(d)s";float last=-1f;float iv=1f/%(fps)d;int W=%(w)d;
var gvT=System.Type.GetType("UnityEditor.GameView,UnityEditor");UnityEditor.EditorWindow gv=null;foreach(UnityEditor.EditorWindow x in UnityEngine.Resources.FindObjectsOfTypeAll(gvT))gv=x;
var rtField=gvT.GetField("m_RenderTexture",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic);
UnityEditor.EditorApplication.CallbackFunction cb=null;
cb=()=>{if(!UnityEngine.Application.isPlaying)return;float now=UnityEngine.Time.realtimeSinceStartup;if(now-last<iv)return;last=now;
 var tex=rtField.GetValue(gv) as UnityEngine.RenderTexture;if(tex==null)return;int H=(int)(tex.height*(float)W/tex.width);
 var rt=UnityEngine.RenderTexture.GetTemporary(W,H);UnityEngine.Graphics.Blit(tex,rt);var prev=UnityEngine.RenderTexture.active;UnityEngine.RenderTexture.active=rt;
 var small=new UnityEngine.Texture2D(W,H,UnityEngine.TextureFormat.RGB24,false);small.ReadPixels(new UnityEngine.Rect(0,0,W,H),0,0);small.Apply();
 UnityEngine.RenderTexture.active=prev;UnityEngine.RenderTexture.ReleaseTemporary(rt);
 System.IO.File.WriteAllBytes(System.IO.Path.Combine(dir,"f_"+((long)(now*1000)).ToString("D012")+".jpg"),UnityEngine.ImageConversion.EncodeToJPG(small,82));
 UnityEngine.Object.DestroyImmediate(small);};
UnityEditor.EditorApplication.update+=cb;dom.SetData("%(k)s",cb);return "rec started";''' % {'k': KEY, 'd': d, 'fps': fps, 'w': width}
    return s.call(code.replace('\n', ' '))[0]


def stop():
    code = ('var dom=System.AppDomain.CurrentDomain;var old=dom.GetData("%s") as UnityEditor.EditorApplication.CallbackFunction;'
            'if(old!=null){UnityEditor.EditorApplication.update-=old;dom.SetData("%s",null);return "rec stopped";}return "not recording";') % (KEY, KEY)
    return s.call(code)[0]


def build(out_dir, out_mp4, fps=30):
    fs = sorted(glob.glob(os.path.join(out_dir, 'f_*.jpg')))
    if len(fs) < 2:
        return 'no frames'
    ts = [int(os.path.basename(f)[2:14]) for f in fs]
    lst = os.path.join(out_dir, 'concat.txt')
    with open(lst, 'w', encoding='utf-8') as fp:
        for i, f in enumerate(fs):
            dur = (ts[i + 1] - ts[i]) / 1000.0 if i + 1 < len(fs) else 0.1
            fp.write("file '%s'\nduration %.3f\n" % (os.path.basename(f), max(dur, 0.01)))
        fp.write("file '%s'\n" % os.path.basename(fs[-1]))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'concat.txt', '-vf', 'scale=in_range=pc:out_range=tv,vflip,fps=%d,format=yuv420p,setrange=limited' % fps,
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-crf', '23', '-preset', 'veryfast', os.path.abspath(out_mp4)], cwd=out_dir, check=True)
    span = (ts[-1] - ts[0]) / 1000.0
    return '%d frames / %.1fs = %.1f fps -> %s' % (len(fs), span, len(fs) / span if span else 0, out_mp4)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'start':
        print(start(a[1], int(a[2]) if len(a) > 2 else 24, int(a[3]) if len(a) > 3 else 540))
    elif a[0] == 'stop':
        print(stop())
    elif a[0] == 'build':
        print(build(a[1], a[2]))
