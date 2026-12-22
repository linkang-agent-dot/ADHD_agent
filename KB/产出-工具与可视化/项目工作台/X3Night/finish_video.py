exec(open('patch_video.py',encoding='utf-8-sig').read().split("edit('AssetBundleCollect.cs'")[0])
p=Path('GameMainLogicEditor/Build/AssetBundleCollect/Tools/Tools.cs')
s=p.read_bytes();key=b'("MonsterMonopolyVideo", "Assets/Res/Video/MonsterMonopoly", "VideoClip"),'
assert s.count(key)==1
p.write_bytes(s.replace(key,key+(b'\r\n' if b'\r\n' in s else b'\n')+b'            ("XmasCannonVideo", "Assets/Res/Video/VideoRes/XmasCannon", "VideoClip"),'))
edit('MonsterMonopolyVideoStage.cs',('，顺序也是 Prefab 引用顺序。','，顺序对应战斗与选角索引。'),('if (!Current(generation, skip, token) || string.IsNullOrEmpty(prepared)) return false;','if (!Current(generation, skip, token)) return false;'),('MediaPlaybackUrlResolver.ResolvePlaybackUrl(prepared)','MediaPlaybackUrlResolver.ResolvePlaybackUrl(prepared ?? assetPath)'))
edit('MonsterMonopolyHunterPreview.cs',('mPlayer.source = VideoSource.VideoClip;', 'mPlayer.source = VideoSource.Url;'),('string.IsNullOrEmpty(prepared) ? null :\n                NormalizeVideoPlayerUrl(MediaPlaybackUrlResolver.ResolvePlaybackUrl(prepared))','NormalizeVideoPlayerUrl(MediaPlaybackUrlResolver.ResolvePlaybackUrl(prepared ?? assetPath))'))
edit('UIXmasCannon.cs',('player == null || string.IsNullOrEmpty(prepared)','player == null'),('MediaPlaybackUrlResolver.ResolvePlaybackUrl(prepared)','MediaPlaybackUrlResolver.ResolvePlaybackUrl(prepared ?? path)'))

