# -*- coding: utf-8 -*-
"""把若干 prefab 在当前打开的 Unity Editor 里离屏渲染成透明 PNG（做家具/门头/模型类图标的素材）。

走 unity_bridge.py execute_code，不需要进 Play、不改场景（临时物体渲染完即删）。
用法:
  python x3_unity_prefab_render.py --out <目录> --name door13 --yaw 28 --pitch 28 \
      Assets/Res/Furniture/Prefabs/Door/Skin13/Furniture_Door_Skin13.prefab \
      Assets/Res/Furniture/Prefabs/Door/Skin13/Furniture_Column_Skin13.prefab ...
  多个 prefab 会叠在原点一起渲（门头三件套各自带偏移，直接叠就是整套）。
  输出 <out>/<name>_y<yaw>.png，1024² RGBA 正交相机，取景自动按包围盒。
经验（2026-10-13 万圣门头）：现役门头图标角度≈ yaw 28 / pitch 28（左端近、向右后退）；
  墙纸 prefab 是单面片，要 --yaw 0 --pitch 0 正面渲，背面渲是空图。
☠ C# 里 Object 有歧义，必须写 UnityEngine.Object。
"""
import argparse, json, subprocess, sys, os
ap = argparse.ArgumentParser()
ap.add_argument('prefabs', nargs='+'); ap.add_argument('--out', required=True); ap.add_argument('--name', required=True)
ap.add_argument('--yaw', type=float, default=28); ap.add_argument('--pitch', type=float, default=28); ap.add_argument('--size', type=int, default=1024)
a = ap.parse_args()
out = os.path.abspath(a.out).replace(os.sep, '/') + '/'
plist = ','.join('"%s"' % p for p in a.prefabs)
code = f'''
var root=new GameObject("__shot"); root.transform.position=new Vector3(5000,5000,5000);
var sb=new System.Text.StringBuilder();
foreach(var path in new string[]{{{plist}}}){{ var p=UnityEditor.AssetDatabase.LoadAssetAtPath<GameObject>(path); if(p==null){{sb.Append("MISS "+path+"; ");continue;}} var g=(GameObject)UnityEditor.PrefabUtility.InstantiatePrefab(p); g.transform.SetParent(root.transform,false); }}
var rs=root.GetComponentsInChildren<Renderer>(); if(rs.Length==0){{UnityEngine.Object.DestroyImmediate(root);return sb.Append("no renderer").ToString();}}
Bounds b=rs[0].bounds; foreach(var r in rs) b.Encapsulate(r.bounds);
var cg=new GameObject("c"); var cam=cg.AddComponent<Camera>(); cam.clearFlags=CameraClearFlags.SolidColor; cam.backgroundColor=new Color(0,0,0,0); cam.orthographic=true;
Vector3 dir=Quaternion.Euler({a.pitch}f,{a.yaw}f,0)*Vector3.forward; cam.transform.rotation=Quaternion.LookRotation(dir);
cam.transform.position=b.center-dir*b.size.magnitude*3; cam.orthographicSize=b.size.magnitude*0.55f; cam.nearClipPlane=0.01f; cam.farClipPlane=b.size.magnitude*10;
var lg=new GameObject("l"); var lt=lg.AddComponent<Light>(); lt.type=LightType.Directional; lt.intensity=1.1f; lg.transform.rotation=Quaternion.Euler(45,30,0);
var rt=new RenderTexture({a.size},{a.size},24,RenderTextureFormat.ARGB32); rt.antiAliasing=4; cam.targetTexture=rt; cam.Render(); RenderTexture.active=rt;
var t=new Texture2D({a.size},{a.size},TextureFormat.RGBA32,false); t.ReadPixels(new Rect(0,0,{a.size},{a.size}),0,0); t.Apply();
System.IO.File.WriteAllBytes(@"{out}{a.name}_y{int(a.yaw)}.png",t.EncodeToPNG());
RenderTexture.active=null; cam.targetTexture=null; UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(cg); UnityEngine.Object.DestroyImmediate(lg); UnityEngine.Object.DestroyImmediate(root);
return sb.Append("bounds="+b.size).ToString();'''
bridge = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'unity_bridge.py')
r = subprocess.run([sys.executable, bridge, 'call', 'execute_code', json.dumps({"action": "execute", "code": code, "safety_checks": False})], capture_output=True)
print(r.stdout.decode('utf-8', 'replace')[-1500:])
