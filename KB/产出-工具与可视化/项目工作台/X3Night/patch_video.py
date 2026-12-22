from pathlib import Path
import re,subprocess as sp,os
root=Path('C:/x3p-wt-df-video-1217/client/Assets')
os.chdir(root)
def edit(name,*pairs):
 p,=root.rglob(name)
 b=p.read_bytes();s=b.decode().replace('\r\n','\n')
 for old,new in pairs:
  if isinstance(old,tuple):
   a=s.index(old[0]);b1=s.index(old[1],a);old=s[a:b1]
  assert s.count(old)==1,(name,old)
  s=s.replace(old,new)
 p.write_bytes((s.replace('\n','\r\n') if b'\r\n' in b else s).encode())
edit('AssetBundleCollect.cs',('            "Assets/Res/Video/DownloadVideo/AbyssVideo",','''            "Assets/Res/Video/MonsterMonopoly",
            "Assets/Res/Video/VideoRes/XmasCannon",
            "Assets/Res/Video/DownloadVideo/AbyssVideo",'''))
edit('MonsterMonopolyWindowBuilder.V51.cs',(('        var player = stage.gameObject.AddComponent<UI.MonsterMonopolyVideoStage>();','        AddSurface("V51HeroVideo");'),'''        stage.gameObject.AddComponent<UI.MonsterMonopolyVideoStage>();
        // Validate source files without serializing them into the UI bundle.
        foreach (var name in UI.MonsterMonopolyVideoStage.ClipNames)
        {
            if (!File.Exists(V51_VIDEO + name + ".mp4")) throw new FileNotFoundException("Missing Monster Monopoly video.", name);
        }
'''))
edit('MonsterMonopolyVideoStage.cs',('        public VideoClip[] Clips;\n\n',''),(('            var clip = Clips','            if (slot.Ready'),''),(('            // Android/iOS 真机 VideoClip','            var player = slot.Player;'),'''            // Cancel only our wait. Other players may share the same in-flight extraction.
            var assetPath = AssetPathFor(index);
            string prepared;
            using (var wait = CancellationTokenSource.CreateLinkedTokenSource(token))
            {
                var pending = MediaPlaybackUrlResolver.PrepareBundlePlaybackUrlAsync(assetPath, wait.Token);
                while (pending.Status == UniTaskStatus.Pending)
                {
                    if (!Current(generation, skip, token))
                    {
                        wait.Cancel();
                        pending.Forget();
                        return false;
                    }
                    await UniTask.Yield();
                }
                prepared = await pending;
            }
            if (!Current(generation, skip, token) || string.IsNullOrEmpty(prepared)) return false;
            var playbackUrl = NormalizeVideoPlayerUrl(MediaPlaybackUrlResolver.ResolvePlaybackUrl(prepared));
            if (string.IsNullOrEmpty(playbackUrl)) return false;

'''),(('            if (useUrl)','            player.Prepare();'),'''            player.source = VideoSource.Url;
            player.url = playbackUrl;
'''))
edit('UIActvMonsterMonopoly.V51.cs',('mV51PickerVideo.Play(V51VideoStage.Clips[clipIndex]);','mV51PickerVideo.Play(MonsterMonopolyVideoStage.ClipNames[clipIndex]);'))
edit('MonsterMonopolyHunterPreview.cs',('        private VideoClip mRequestedClip;','        private CancellationTokenSource mPreviewWait;'),('(mRequestedName ?? mRequestedClip?.name)','mRequestedName'),(('        public void Play(VideoClip clip)','        private static string NormalizeVideoPlayerUrl'),'''        public void Play(string clipName)
        {
            if (!isActiveAndEnabled || mPlayer == null || (clipName != null && clipName == mRequestedName)) return;
            Release();
            if (string.IsNullOrEmpty(clipName)) return;
            mRequestedName = clipName;
            mPreviewWait = new CancellationTokenSource();
            StartPlaybackAsync(clipName, mPlayGen, mPreviewWait.Token).Forget();
        }

'''),('StartPlaybackAsync(VideoClip clip, string clipName','StartPlaybackAsync(string clipName'),(('            var playbackUrl = NormalizeVideoPlayerUrl','            mSurface = RenderTexture.GetTemporary'),'''            if (token.IsCancellationRequested || gen != mPlayGen || !isActiveAndEnabled || mPlayer == null) return;
            var playbackUrl = string.IsNullOrEmpty(prepared) ? null :
                NormalizeVideoPlayerUrl(MediaPlaybackUrlResolver.ResolvePlaybackUrl(prepared));
            if (string.IsNullOrEmpty(playbackUrl))
            {
                Release();
                return;
            }

'''),(('            if (!string.IsNullOrEmpty(playbackUrl))','            mPlayer.sendFrameReadyEvents = true;'),'''            mPlayer.source = VideoSource.Url;
            mPlayer.url = playbackUrl;
'''),('            mRequestedClip = null;','''            mPreviewWait?.Cancel();
            mPreviewWait?.Dispose();
            mPreviewWait = null;'''),(('            if (source.source == VideoSource.VideoClip','            source.sendFrameReadyEvents = false;'),''),('                StopDecoder();\n            }\n        }\n\n        private void OnDecoderError','                Release();\n            }\n        }\n\n        private void OnDecoderError'),('                StopDecoder();\n            }\n        }\n    }','                Release();\n            }\n        }\n    }'))
edit('XmasCannonWindowBuilder.cs',(('            decoder.source = VideoSource.VideoClip;\n            decoder.clip = Load<VideoClip>($"Assets','_OutfitPreview{i + 1}.mp4");'),'            decoder.source = VideoSource.Url; // XmasCannon'),(' // XmasCannon_OutfitPreview{i + 1}.mp4");',''),('        const string videoDir = "Assets/Res/Video/VideoRes/XmasCannon/";\n',''),('videoDir + $"XmasCannon_GuidePoster','art + $"XmasCannon_GuidePoster'),('            decoder.source = VideoSource.VideoClip;\n            decoder.clip = Load<VideoClip>(videoDir + $"XmasCannon_GuidePreview{i + 1}.mp4");','            decoder.source = VideoSource.Url;'))
edit('UIXmasCannon.cs',('using System.Linq;','using System.Linq;\nusing System.Threading;'),('            if (decoder == null || decoder.clip == null) return;','            if (decoder == null) return;'),('            decoder.Play();','''            mOutfitWait = new CancellationTokenSource();
            PlayPreviewAsync(decoder, $"OutfitPreview{mOutfitIndex + 1}", mOutfitWait.Token).Forget();'''),('            mIntroDecoder.Play();','''            mIntroDecoder.errorReceived += OnIntroError;
            mIntroWait = new CancellationTokenSource();
            PlayPreviewAsync(mIntroDecoder, $"GuidePreview{page + 1}", mIntroWait.Token).Forget();'''),('        private void OnIntroFrameReady','''        private CancellationTokenSource mIntroWait, mOutfitWait;

        private static async UniTask PlayPreviewAsync(VideoPlayer player, string name, CancellationToken token)
        {
            var path = $"Assets/Res/Video/VideoRes/XmasCannon/XmasCannon_{name}.mp4";
            var prepared = await MediaPlaybackUrlResolver.PrepareBundlePlaybackUrlAsync(path, token);
            // The same decoder can be reused after an A -> B -> A switch.
            if (token.IsCancellationRequested || player == null || string.IsNullOrEmpty(prepared)) return;
            var url = MediaPlaybackUrlResolver.ResolvePlaybackUrl(prepared);
            if (string.IsNullOrEmpty(url)) return;
            player.source = VideoSource.Url;
            player.url = url.StartsWith("/", StringComparison.Ordinal) ? "file://" + url : url;
            player.Play();
        }

        private void OnIntroError(VideoPlayer player, string message)
        {
            if (player == mIntroDecoder) StopIntroVideo();
        }

        private void OnIntroFrameReady'''),('        private void StopOutfitPreview()\n        {','''        private void StopOutfitPreview()
        {
            mOutfitWait?.Cancel();
            mOutfitWait?.Dispose();
            mOutfitWait = null;'''),('            mIntroDecoder.frameReady -= OnIntroFrameReady;','''            mIntroWait?.Cancel();
            mIntroWait?.Dispose();
            mIntroWait = null;
            mIntroDecoder.errorReceived -= OnIntroError;
            mIntroDecoder.frameReady -= OnIntroFrameReady;'''))
for name,count in [('UIActvMonsterMonopoly',37),('UIXmasCannon',7)]:
 p,=root.rglob(name+'.prefab')
 b=p.read_bytes()
 assert b.count(b'fileID: 32900000')==count
 if count==37:
  b,n=re.subn(rb'  Clips:\r?\n(?:  - \{fileID: 32900000,[^\n]+\n){37}',b'',b);assert n==1
 else:
  b,n=re.subn(rb'm_VideoClip: \{fileID: 32900000,[^\n}]*\}(.*?)m_DataSource: 0',rb'm_VideoClip: {fileID: 0}\1m_DataSource: 1',b,flags=re.S);assert n==7
 p.write_bytes(b)
dest=Path('Res/UI/Spirits/XmasCannon');dest.mkdir(exist_ok=True,parents=True)
for f in Path('Res/Video/VideoRes/XmasCannon').glob('XmasCannon_GuidePoster*'):
 sp.run(['git','mv','--sparse',str(f),str(dest/f.name)],check=True)

