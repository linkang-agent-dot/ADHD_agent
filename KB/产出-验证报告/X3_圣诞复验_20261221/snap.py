from slimfix import *
import shutil
D=Path('ClaudeReview');D.mkdir(exist_ok=True)
versions=[]
for t,base,head in [('dev','04b01d63964','3ffc5522337'),('master','b4973ab0307','7427a0a8965')]:
 mb=git('merge-base',base,head).decode().strip()
 paths=git('diff','--name-only',mb,head).decode().splitlines()
 assert len(paths)==211
 (D/(t+'.files')).write_text('\n'.join(paths))
 diff=git('diff','-U3',mb,head,'--','*.cs','*.txt','*Path_*.asset','*Display_*.asset')
 (D/(t+'.diff')).write_bytes(diff)
 files=blobs(head,[root+x for x in ['Context.cs','NativeAppearanceLayout.cs','AssetBundleCollect.cs','AssetBundleCollect.Stats.cs','Tools/Tools.cs','PackageSlimOnDemand.txt','NativeUiMixedOnDemand.txt','HeroClubSkinOnDemand.txt','NativeUiOnDemand.txt','MainPromotionGate.cs']]+['client/Tools/DLC/sync_raw_dirs.txt','client/Assets/TFWConfig/BuildConfig/BundleMarkConfig.asset','client/Assets/Scripts/VideoPlay/MediaPlaybackUrlResolver.cs','client/Assets/Scripts/UI/Club/UIHeroClub.Interact.cs','client/Assets/Scripts/Utils/EffectDisplay.cs','client/Assets/Scripts/Global/HeroVideoLayout.cs']+[p for p in paths if p.endswith('.cs') and not p.endswith('DisplayKeyConfig.cs')])
 if t=='dev':
  for p,b in files.items():(D/Path(p).name).write_bytes(b)
  old=files
 else:print('different sources:',[Path(p).name for p in files if old.get(p)!=files[p]],flush=True)
 for f in ['slimrefs-'+t+'.tsv','slim-'+t+'.tsv']:shutil.copyfile(f,D/f)
