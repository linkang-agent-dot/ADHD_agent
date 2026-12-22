import sys, subprocess, json, os, time
B = r"C:/ADHD_agent/KB/方法论/tools/unity_bridge.py"
FIND = ('System.Type FT(string n){foreach(var a in System.AppDomain.CurrentDomain.GetAssemblies()){System.Type[] ts;try{ts=a.GetTypes();}catch{continue;}'
        'foreach(var t in ts){if(t.Name==n)return t;}}return null;}')
def call(code):
    arg = json.dumps({"action": "execute", "code": code, "safety_checks": False}, ensure_ascii=False)
    r = subprocess.run([sys.executable, B, "call", "execute_code", arg], capture_output=True, env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    out = r.stdout.decode('utf-8', 'replace')
    try:
        j = json.loads(out[out.index('{'):]); res = j.get('result', {}); d = res.get('data') or {}
        return d.get('result') if d.get('result') is not None else json.dumps(res, ensure_ascii=False)[:1500]
    except Exception:
        return out[-1500:] + r.stderr.decode('utf-8', 'replace')[-800:]
GETUI = FIND + ('var wm=FT("WndMgr");var wt=FT("UIWineCup");object ui=null;foreach(var m in wm.GetMethods()){if(m.Name=="Get"&&m.IsGenericMethodDefinition&&m.GetParameters().Length==0){ui=m.MakeGenericMethod(wt).Invoke(null,null);break;}}'
                'if(ui==null)return "no ui";var BF=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Public;')
def pour(slot, color):
    return call(GETUI + 'wt.GetMethod("PourSauceAsync",BF).Invoke(ui,new object[]{%d,%d});return "poured";' % (slot, color))
def rec(dirpath, dur=6.0, step=0.12):
    d = dirpath.replace(chr(92), '/')
    return call('var dir=@"%s";System.IO.Directory.CreateDirectory(dir);float st=UnityEngine.Time.realtimeSinceStartup,last=-1f;int n=0;'
                'UnityEditor.EditorApplication.CallbackFunction cb=null;cb=()=>{float t=UnityEngine.Time.realtimeSinceStartup-st;if(t>%f){UnityEditor.EditorApplication.update-=cb;return;}'
                'if(t-last>=%f){last=t;UnityEngine.ScreenCapture.CaptureScreenshot(dir+"/f"+(n++).ToString("D3")+"_"+((int)(t*1000)).ToString("D5")+".png");}};'
                'UnityEditor.EditorApplication.update+=cb;return "rec";' % (d, dur, step))
if __name__ == '__main__':
    print(call(GETUI + 'return "ui ok "+ui;'))
