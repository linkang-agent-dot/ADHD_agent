"""跑一段 C# 方法体到开着的 Unity（经 unity_bridge.py），按 UTF-8 解码并只打印 data.result。
用法: python unity_bridge_exec.py <code.cs>
坑: ①方法体里不能写 using，类型一律全限定(UnityEngine.UI.Image 等) ②bridge 子进程输出要 PYTHONIOENCODING=utf-8 否则 GBK 解码炸
配套: unity_preview_scene_shot.cs.txt = 在 PreviewScene 里实例化 prefab 渲染 1080x1920 PNG（Play 模式中也不打扰运行中的游戏）"""
import sys,json,subprocess,os
sys.stdout.reconfigure(encoding='utf-8')
code=open(sys.argv[1],encoding='utf-8').read()
arg=json.dumps({"action":"execute","code":code,"safety_checks":False},ensure_ascii=False)
env=dict(os.environ,PYTHONIOENCODING='utf-8')
r=subprocess.run([sys.executable,r"C:/ADHD_agent/KB/方法论/tools/unity_bridge.py","call","execute_code",arg],capture_output=True,env=env)
out=r.stdout.decode('utf-8','replace')
i=out.find('{')
try:
    j=json.loads(out[i:out.rfind('}')+1]); res=j.get('result',{})
    d=res.get('data') or {}
    print(d.get('result') if d.get('result') is not None else json.dumps(res,ensure_ascii=False)[:4000])
except Exception as e:
    print(out[-4000:]); print(r.stderr.decode('utf-8','replace')[-2000:])
