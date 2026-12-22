# -*- coding: utf-8 -*-
"""录屏验收「流程连拍」：在 Unity Play 里触发一段功能流程（开窗口 / GM 发道具 / 点按钮），按间隔连续截图。
配 x3_review_video.py 出片（每帧 hold 0.5~0.7s 即近似动态录屏）。

为什么：视频播放、获取 CG、互动这类「动的」流程，单张截图看不出播没播、播的对不对；
连拍 N 帧 + 时间线，能看到「点了之后发生了什么」。

作为库用（见 __main__ 示例）：
  import x3_flow_shot as f
  f.gm('GMAddItem 5304202 1')                       # 本地服 player-scope GM（uid/sid 见下）
  f.show('UIHeroInfo', 'UIHeroInfoData', {'heroCfgID': 1042, 'showSkinView': True, 'previewSkinCfgID': 104203})
  f.burst(out_dir, '03_皮肤界面', n=4, interval=0.7)   # 存 03_皮肤界面_01.png …
  f.hide('UIHeroInfo')
依赖：unity_bridge.py / x3_actv_shot.py / x3_ui_click.py / x3_gm.py 同目录。
"""
import os, sys, time, subprocess, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import x3_actv_shot as s
import x3_ui_click as c

SID = int(os.environ.get('X3_SID', '3080'))
UID = int(os.environ.get('X3_UID', '30978'))


def gm(cmd, wait=6):
    r = subprocess.run([sys.executable, os.path.join(HERE, 'x3_gm.py'), '--sid', str(SID), '--wait', str(wait), '!gm @%d %s' % (UID, cmd)],
                       capture_output=True, env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    return r.stdout.decode('utf-8', 'replace').strip().splitlines()[-2:] if r.stdout else []


def gm_multi(cmds, wait=3):
    """一次连接串发多条 player-scope GM（x3_gm 每个位置参数是一条命令）"""
    args = ['!gm @%d %s' % (UID, c) for c in cmds]
    r = subprocess.run([sys.executable, os.path.join(HERE, 'x3_gm.py'), '--sid', str(SID), '--wait', str(wait)] + args,
                       capture_output=True, env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    return r.stdout.decode('utf-8', 'replace').strip().splitlines()[-len(cmds) - 1:] if r.stdout else []


def _lit(v):
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, int):
        return str(v)
    return json.dumps(v, ensure_ascii=False)


def show(wnd, data_type, fields):
    """WndMgr.Show<wnd>(new data_type{fields}) —— 反射调用，可选参数取默认值。"""
    sets = ''.join('{var f=dt.GetField("%s");var pp=f==null?dt.GetProperty("%s"):null;if(f!=null)f.SetValue(d,System.Convert.ChangeType(%s,f.FieldType));else if(pp!=null)pp.SetValue(d,System.Convert.ChangeType(%s,pp.PropertyType));}' % (k, k, _lit(v), _lit(v))
                   for k, v in fields.items())
    code = ('System.Type wt=null,dt=null,mgr=null;foreach(var a in System.AppDomain.CurrentDomain.GetAssemblies()){System.Type[] ts;try{ts=a.GetTypes();}catch{continue;}'
            'foreach(var y in ts){if(y.Name=="%s"&&wt==null)wt=y;if(y.Name=="%s"&&dt==null)dt=y;if(y.Name=="WndMgr"&&mgr==null)mgr=y;}}'
            'if(wt==null||dt==null||mgr==null)return "type not found";var d=System.Activator.CreateInstance(dt);%s'
            'foreach(var m in mgr.GetMethods()){if(m.Name!="Show"||!m.IsGenericMethodDefinition||m.GetGenericArguments().Length!=1)continue;'
            'var ps=m.GetParameters();if(ps.Length<1||!ps[0].ParameterType.IsAssignableFrom(dt))continue;'
            'var args=new object[ps.Length];args[0]=d;for(int i=1;i<ps.Length;i++)args[i]=ps[i].HasDefaultValue?ps[i].DefaultValue:null;'
            'try{m.MakeGenericMethod(wt).Invoke(null,args);}catch(System.Exception e){return "ERR "+(e.InnerException??e).Message;}return "shown";}'
            'return "no Show<T>(data)";') % (wnd, data_type, sets)
    return s.call(code)[0]


def call_static(type_name, method, args_literal):
    """调任意静态方法，参数用 C# 字面量串，如 call_static('HeroSkinCGPlayer','PlayPromoCG','104203')"""
    code = ('foreach(var a in System.AppDomain.CurrentDomain.GetAssemblies()){System.Type[] ts;try{ts=a.GetTypes();}catch{continue;}'
            'foreach(var y in ts){if(y.Name!="%s")continue;foreach(var m in y.GetMethods()){if(m.Name!="%s")continue;'
            'var args=new object[]{%s};if(m.GetParameters().Length!=args.Length)continue;'
            'try{m.Invoke(null,args);}catch(System.Exception e){return "ERR "+(e.InnerException??e).Message;}return "called";}}}return "not found";') % (type_name, method, args_literal)
    return s.call(code)[0]


def hide(wnd):
    return c.back(wnd)


def click(prefix, path):
    return c.click(prefix, path)


def top():
    return c.top()


def burst(out_dir, name, n=6, interval=0.6):
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for i in range(n):
        p = os.path.join(out_dir, '%s_%02d.png' % (name, i + 1))
        s.shot(p)
        paths.append(p)
        time.sleep(interval)
    return paths


if __name__ == '__main__':
    print(__doc__)
