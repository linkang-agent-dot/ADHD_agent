from pathlib import Path
import json, shutil, hashlib, subprocess

root=Path(__file__).parent
project=Path(r'E:\x3-gui-runtime-20261102')
rows=json.loads((root/'assembly_closure.json').read_text(encoding='utf-8'))['selected']
extra=[Path(r'C:\x3-project\client\Library\PackageCache\com.unity.ext.nunit@1.0.6\net35\unity-custom\nunit.framework.dll'),
       Path(r'C:\x3-project\client\Library\PackageCache\com.unity.burst@1.8.23\Unity.Burst.Unsafe.dll'),
       Path(r'C:\x3-project\client\Library\PackageCache\com.unity.burst@1.8.23\Unity.Burst.CodeGen\Unity.Burst.Cecil.dll')]
paths=[Path(row['path']) for row in rows]+extra
dest=project/'Assets/Plugins/Editor';dest.mkdir(parents=True,exist_ok=True)
manifest=[]
for source in paths:
    target=dest/source.name
    assert not target.exists(), target
    shutil.copy2(source,target)
    manifest.append({'source':str(source),'target':str(target),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'bytes':target.stat().st_size,'basis':'Existing compiled framework dependency; not fresh product source'})
(root/'precompiled_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
source_path='client/Assets/Scripts/UI/Marquee/UIMarqueeRuntip.Layout.cs'
b=subprocess.run(['git','-C',r'C:\x3-project','show','d4c6627a997912ed1ab66ab7e35b981ec123ae5b:'+source_path],capture_output=True,check=True).stdout
(root/'UIMarqueeRuntip.Layout.cs.snapshot').write_bytes(b)
# Unchanged real method and constants. The wrapper contains no independent layout algorithm.
s=b.decode('utf-8-sig');method=s[s.index('        private static void PositionRunTip'):s.index('        private const float HEADER_GAP')]
constants=s[s.index('        private const float HEADER_GAP'):s.rindex('    }')]
header='''using System.Reflection;
using UnityEngine;
namespace ProbeNative {
public static class ActualLayout {
public static void Apply(RectTransform bg,RectTransform root,RectTransform header,Rect safeArea){
typeof(ActualLayout).GetMethod("PositionRunTip",BindingFlags.NonPublic|BindingFlags.Static).Invoke(null,new object[]{bg,root,header,safeArea});}
'''
source=header+method+constants+'}\n}\n'
(project/'Assets/Editor/ActualLayout.cs').write_text(source,encoding='utf-8')
(root/'fresh_method_manifest.json').write_text(json.dumps({'ref':'d4c6627a997912ed1ab66ab7e35b981ec123ae5b','source':source_path,'source_sha256':hashlib.sha256(b).hexdigest(),'extraction':'PositionRunTip entire unchanged method + original constants; namespace/wrapper only','method_sha256':hashlib.sha256(method.encode()).hexdigest(),'compiled_file':str(project/'Assets/Editor/ActualLayout.cs'),'compiled_sha256':hashlib.sha256(source.encode()).hexdigest()},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'dll_count':len(paths),'dll_bytes':sum(x['bytes'] for x in manifest),'fresh_layout_method':True}))
