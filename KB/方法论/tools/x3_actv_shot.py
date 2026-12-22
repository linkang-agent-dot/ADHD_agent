# -*- coding: utf-8 -*-
"""Unity Play 中逐个打开活动并截图（录屏验收 / 改 BUG 复现取证用，配 x3_review_video.py 出片）。

为什么：录屏验收要一张张进活动界面截图，手点又慢又不可复现。客户端有统一入口
`UIHelper.OpenActivityPanel(activityInstanceId)`（会按 RealGroupID 进节日活动中心并选中该页签），
经直连 Unity bridge（unity_bridge.py，不依赖 MCP）反射调用即可。

用法：
  python x3_actv_shot.py <out_dir> <名字>=<活动实例ID> [<名字>=<实例ID> ...] [--wait 2.5] [--close]
  python x3_actv_shot.py <out_dir> --shot-only <名字>        # 只截当前画面
  python x3_actv_shot.py --dk DK_a DK_b ...                  # 录屏前先探：运行时这些 DK 解析得到路径吗
☠☠ 本地导表更新了 tableResInfo 白名单后，正在跑的 Play 不会重读（静态缓存）——新 DK 一律解析成空串，
   界面「沿用上一张图」（万圣 10-11：签到显示周年蛋糕、表情显示珊瑚、大富翁显示蓝海图，全是这个），
   极像资源 BUG。录屏前先 --dk 探几个新 DK，空的就退出 Play 再进（EditorApplication.isPlaying=false→true）。
实例 ID 从 x3_local_actv_status.py 的输出拿（不是 cfgId）。
--close：每张截完关掉所有窗口回主城（WndMgr.CloseAll，找不到就跳过）。

☠ 截图是下一帧才写盘：本脚本截完会轮询文件出现再继续。
☠ execute_code 是 statement 模式：不能写 using，类型一律反射按名字找。
"""
import json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
BRIDGE = os.path.join(HERE, 'unity_bridge.py')

FIND = ('System.Type FT(string n){foreach(var a in System.AppDomain.CurrentDomain.GetAssemblies()){'
        'foreach(var t in a.GetTypes()){if(t.Name==n)return t;}}return null;}')


def call(code):
    payload = json.dumps({'action': 'execute', 'code': code, 'safety_checks': False}, ensure_ascii=False)
    r = subprocess.run([sys.executable, BRIDGE, 'call', 'execute_code', payload], capture_output=True,
                       env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    out = r.stdout.decode('utf-8', 'replace')
    try:
        j = json.loads(out[out.index('{'):])
        return j.get('result', {}).get('data', {}).get('result'), out
    except Exception:
        return None, out


def open_actv(iid):
    code = ('System.Type t=null;foreach(var a in System.AppDomain.CurrentDomain.GetAssemblies()){'
            'var x=a.GetType("UIHelper");if(x==null){foreach(var y in a.GetTypes()){if(y.Name=="UIHelper"&&y.GetMethod("OpenActivityPanel")!=null){x=y;break;}}}'
            'if(x!=null&&x.GetMethod("OpenActivityPanel")!=null){t=x;break;}}'
            'if(t==null)return "no UIHelper";'
            'try{t.GetMethod("OpenActivityPanel").Invoke(null,new object[]{%dL,false});}'
            'catch(System.Exception e){var ie=e.InnerException??e;return "ERR "+ie.GetType().Name+": "+ie.Message+" @ "+(ie.StackTrace??"").Split((char)10)[0];}'
            'return "opened";' % iid)
    return call(code)


def state():
    """返回 (PlayerID, 活动中心当前选中的活动实例ID 或 0)。PlayerID=0 ⇒ 掉线/重登中。"""
    code = ('var g=System.Type.GetType("Logic.G, GameMainLogic");var pid=g.GetProperty("PlayerID").GetValue(null);'
            'long sel=0;foreach(var a in System.AppDomain.CurrentDomain.GetAssemblies()){foreach(var y in a.GetTypes()){'
            'if(y.Name=="WndMgr"){var m=y.GetMethod("GetByTypeName");if(m!=null){var w=m.Invoke(null,new object[]{"UIActvMainPanel"});'
            # ☠ Data 在泛型基类和子类各声明一次，GetProperty("Data") 会 AmbiguousMatch，必须遍历挑字段
            # Data 声明在泛型基类 UIBase`1 上且非 public ⇒ 沿 BaseType 逐层 DeclaredOnly|NonPublic 找
            'if(w!=null){var tt=w.GetType();while(tt!=null&&sel==0){foreach(var dp in tt.GetProperties(System.Reflection.BindingFlags.Instance|'
            'System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.DeclaredOnly)){'
            'if(dp.Name!="Data")continue;var d=dp.GetValue(w);if(d==null)continue;var f=d.GetType().GetField("selectedActivityId");'
            'if(f!=null){sel=(long)f.GetValue(d);break;}}tt=tt.BaseType;}}}}}}'
            'return pid+"|"+sel;')
    r, _ = call(code)
    try:
        p, s = r.split('|'); return int(p), int(s)
    except Exception:
        return 0, 0


def wait_login(maxs=120):
    for _ in range(maxs):
        if state()[0]:
            return True
        time.sleep(1)
    return False


def probe_dk(keys):
    """运行时问客户端这些 DK 解析到哪（空串＝不在本次 Play 的有效集里 ⇒ 界面会沿用上一张图）。"""
    arr = ','.join('"%s"' % k for k in keys)
    code = ('System.Reflection.MethodInfo m=null;foreach(var a in System.AppDomain.CurrentDomain.GetAssemblies()){System.Type[] ts;'
            'try{ts=a.GetTypes();}catch{continue;}foreach(var y in ts){if(y.Name!="DisplayKeyExtension")continue;'
            'foreach(var mi in y.GetMethods()){if(mi.Name=="ToDisplayKeyAssetPath"&&mi.GetParameters().Length==1'
            '&&mi.GetParameters()[0].ParameterType==typeof(string))m=mi;}}}if(m==null)return "no method";'
            'var sb=new System.Text.StringBuilder();foreach(var k in new string[]{%s}){sb.Append(k+"=>"+m.Invoke(null,new object[]{k})+"\\n");}'
            'return sb.ToString();' % arr)
    return call(code)[0]


def close_all():
    code = ('foreach(var a in System.AppDomain.CurrentDomain.GetAssemblies()){foreach(var y in a.GetTypes()){'
            'if(y.Name=="WndMgr"){var m=y.GetMethod("CloseAll",System.Type.EmptyTypes);'
            'if(m!=null){m.Invoke(null,null);return "closed";}}}}return "no CloseAll";')
    return call(code)


def shot(path):
    if os.path.exists(path):
        os.remove(path)
    p = path.replace('\\', '/')
    call('UnityEngine.ScreenCapture.CaptureScreenshot("%s");return 1;' % p)
    for _ in range(40):
        if os.path.exists(path) and os.path.getsize(path) > 0:
            time.sleep(0.3)
            return True
        time.sleep(0.25)
    return False


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(1)
    if a[0] == '--dk':
        print(probe_dk(a[1:])); return
    out = a[0]; os.makedirs(out, exist_ok=True)
    wait = 2.5; close = False; items = []; only = None
    i = 1
    while i < len(a):
        if a[i] == '--wait':
            wait = float(a[i + 1]); i += 2; continue
        if a[i] == '--close':
            close = True; i += 1; continue
        if a[i] == '--shot-only':
            only = a[i + 1]; i += 2; continue
        n, v = a[i].split('=', 1); items.append((n, int(v))); i += 1
    if only:
        print(only, shot(os.path.join(out, only + '.png'))); return
    if out == '--dk':
        print(probe_dk(a[1:])); return
    for n, iid in items:
        sel, r = 0, None
        for attempt in range(3):
            if not wait_login():
                print('%-30s 掉线 120s 未恢复，跳过' % n); break
            r, raw = open_actv(iid)
            time.sleep(wait + attempt * 2)
            pid, sel = state()
            if pid and sel == iid:
                break
        ok = shot(os.path.join(out, n + '.png')) if sel == iid else False
        # 选中校验失败也截一张，加 _UNVERIFIED 后缀，别混进正式帧
        if sel != iid:
            shot(os.path.join(out, n + '_UNVERIFIED.png'))
        print('%-30s open=%s selected=%s verified=%s shot=%s' % (n, (r or '')[:60], sel, sel == iid, ok))
        if close:
            close_all(); time.sleep(0.8)


if __name__ == '__main__':
    main()
