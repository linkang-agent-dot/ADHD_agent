"""只复制本案新资源到共享Editor；不重写其Display/Path/白名单文件。
运行时DK按已验证配方注入，交付用隔离WT的完整注册文件。
"""
from pathlib import Path
import json,shutil,hashlib,sys
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
import x3_actv_shot as shot
feature=Path(r'C:\x3p-wt-siren-puzzle-20261030/client')
main=Path(r'C:\x3-project/client')
relative={
 'DK_icon_card_image_111':'Assets/Res/UI/Spirits/ItemIcons/icon_card_image_111.png',
 **{f'DK_img_memorial_card_111_{p}':f'Assets/Res/UI/Spirits/MemorialCardUpgrade/Tiamat/img_memorial_card_111_{p}.png' for p in ['face1','face2','memory1','memory2','puzzle']},
 **{f'DK_video_memorial_card_111_{p}':f'Assets/Res/Video/Memory/video_memorial_card_111_{p}.mp4' for p in ['face1','face2']},
}
manifest={}
for key,path in relative.items():
 for suffix in ['', '.meta']:
    src=feature/(path+suffix);dst=main/(path+suffix);assert src.is_file(),src
    if dst.exists():assert dst.read_bytes()==src.read_bytes(),('refuse overwrite existing different resource',dst)
    else:dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
    manifest[path+suffix]=hashlib.sha256(dst.read_bytes()).hexdigest()
code='var flags=System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Static;var ext=typeof(TFW.DisplayKeyExtension);ext.GetMethod("EnsureLoaded",flags).Invoke(null,null);var dict=(System.Collections.IDictionary)ext.GetField("sDisplayKeyAsset",flags).GetValue(null);'
for key,path in relative.items():
 code+='UnityEditor.AssetDatabase.ImportAsset('+json.dumps(path)+',UnityEditor.ImportAssetOptions.ForceUpdate);'
 code+='{var value=new TFW.H1DisplayPath();value.key='+json.dumps(key)+';value.objPath='+json.dumps(path)+';dict['+json.dumps(key)+']=value;ext.GetMethod("MarkDisplayKeyAsValid",flags).Invoke(null,new object[]{'+json.dumps(key)+'});}'
code+='return "runtime DK registered:8; no shared Display/Path/whitelist file changed";'
value,raw=shot.call(code)
assert value is not None,raw
print(value)
(Path(__file__).parent/'runtime_asset_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
