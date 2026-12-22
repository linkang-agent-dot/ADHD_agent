from pathlib import Path
import subprocess,json,shutil,hashlib
case=Path(__file__).parent;wt=Path('E:/x3p-wt-fishing-review-fixes-20261113');main=Path('C:/x3-project')
media=case/'fixed-water-media';backup=case/'media-before-v6';backup.mkdir(exist_ok=True)
video_root='client/Assets/Res/Video/VideoRes/FishingGame/'
jobs=[(media/'idle_fixed_contact_SS_raw.mp4',video_root+'AminaSternIdleV7.mp4',False),(media/'return_SE_fixed_raw.mp4',video_root+'FishingGame_AminaReturnIdle20261113Video.mp4',True)]
receipt=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def command(args,log):
 r=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 (case/log).write_bytes(r.stdout);assert r.returncode==0,(r.returncode,str(log),r.stdout[-1000:])
for src,rel,fast in jobs:
 assert src.is_file(),src
 dst=wt/rel;dst.parent.mkdir(parents=True,exist_ok=True)
 old=backup/rel;old.parent.mkdir(parents=True,exist_ok=True)
 if not old.exists():shutil.copy2(main/rel,old)
 meta=Path(str(dst)+'.meta')
 if not meta.exists():shutil.copy2(Path(str(main/rel)+'.meta'),meta)
 filters=('setpts=0.5*(PTS-STARTPTS),' if fast else 'setpts=PTS-STARTPTS,')+'scale=720:1280,fps=24,setsar=1'
 command(['ffmpeg','-y','-v','error','-i',str(src),'-an','-vf',filters,'-c:v','libx264','-profile:v','high','-pix_fmt','yuv420p','-crf','17','-preset','medium','-movflags','+faststart',str(dst)],'media-normalize-'+dst.stem+'.log')
 command(['ffmpeg','-v','error','-i',str(dst),'-f','null','-'],'media-decode-'+dst.stem+'.log')
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(dst)],encoding='utf-8'))
 assert len(probe['streams'])==1 and probe['streams'][0]['codec_type']=='video'
 receipt.append({'path':rel,'source':str(src),'sha256':sha(dst),'before_sha256':sha(old),'probe':probe})
poster_rel='client/Assets/Res/UI/Sprite/FishingGame/AminaStern20261110/AminaSternPosterV7.jpg'
src=media/'idle_fixed_contact_SS_first.png';assert src.is_file()
dst=wt/poster_rel;dst.parent.mkdir(parents=True,exist_ok=True)
old=backup/poster_rel;old.parent.mkdir(parents=True,exist_ok=True)
if not old.exists():shutil.copy2(main/poster_rel,old)
if not Path(str(dst)+'.meta').exists():shutil.copy2(Path(str(main/poster_rel)+'.meta'),Path(str(dst)+'.meta'))
command(['ffmpeg','-y','-v','error','-i',str(src),'-frames:v','1','-q:v','2',str(dst)],'media-poster-v6.log')
receipt.append({'path':poster_rel,'source':str(src),'sha256':sha(dst),'before_sha256':sha(old)})
(case/'media-v6-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([{'path':r['path'],'sha256':r['sha256']} for r in receipt],ensure_ascii=False))
