from pathlib import Path
import json,subprocess
R=Path(__file__).parent;repo=r'E:\x3p-wt-club-two-skins-df-20261119';sources=['client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/Tools/Tools.cs','client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/AssetBundleCollect.cs'];out={}
for p in sources:
 b=subprocess.check_output(['git','-C',repo,'show','HEAD:'+p]);dest=R/'source'/Path(p).name;dest.write_bytes(b);out[p]={'path':str(dest),'blob':subprocess.check_output(['git','-C',repo,'rev-parse','HEAD:'+p]).decode().strip()}
t=(R/'source/Tools.cs').read_text(encoding='utf-8');c=(R/'source/AssetBundleCollect.cs').read_text(encoding='utf-8');v='("HeroClubVideo", "Assets/Res/Video/HeroClubVideo", "VideoClip")' in t and 'CollectVideos(context)' in c;m='("HeroClubImage", "Assets/Res/UI/Spirits/Club/images", "Texture2D")' in t;assert v and m
(R/'collection_scope_evidence.json').write_text(json.dumps({'sources':out,'video_folder_collected':v,'mask_parent_folder_collected':m,'registration':'direct path from HeroClub naming; no new DK required','boundary':'source-level collection proof; actual DLC/AB not built'},ensure_ascii=False,indent=2),encoding='utf-8');print('actual collection source folders matched')
