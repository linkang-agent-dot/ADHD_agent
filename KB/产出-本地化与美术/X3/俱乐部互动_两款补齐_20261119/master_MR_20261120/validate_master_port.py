"""Verify the exact approved resource port in its isolated master worktree."""
from pathlib import Path
from datetime import datetime
import hashlib,json,re,shutil,subprocess
from PIL import Image

OUT=Path(__file__).parent
CASE=OUT.parent
WT=Path(r'D:\X3Worktrees\club-two-skins-master-20261120')
SOURCE='9f87b21ea052c908d305f993d02d5674f2393a91'
BRANCH='feature/club-two-skins-master-20261120'
expected=json.loads((CASE/'payload_expected_files.json').read_text('utf-8'))
checks=[]

def git(*args):
    r=subprocess.run(['git','-C',str(WT),*args],capture_output=True)
    assert r.returncode==0,(args,r.stderr.decode('utf-8','replace'))
    return r.stdout

def check(name,passed,detail=None):
    checks.append(dict(check=name,passed=bool(passed),detail=detail))
    assert passed,(name,detail)

check('isolated branch',git('branch','--show-current').decode().strip()==BRANCH)
check('agents and hooks available',(WT/'.agents').is_dir() and (WT/'.githooks/pre-push').is_file())
check('exact40 staged',set(git('diff','--cached','--name-only').decode().splitlines())==set(expected) and len(expected)==40)
ffprobe=shutil.which('ffprobe');ffmpeg=shutil.which('ffmpeg')
check('native media tools available',bool(ffprobe and ffmpeg))
guids=[];movies=[];masks=[]
for p in expected:
    path=WT/p;source=git('show',SOURCE+':'+p);index=git('show',':'+p)
    check(p+' staged exact df blob',index==source)
    if p.endswith('.meta'):
        check(p+' unchanged native meta',path.read_bytes()==source)
        guids.append(re.search(rb'^guid: ([a-f0-9]{32})$',source,re.M)[1].decode())
        continue
    ptr=re.fullmatch(rb'version https://git-lfs.github.com/spec/v1\noid sha256:([a-f0-9]{64})\nsize (\d+)\n',source)
    check(p+' valid LFS pointer',ptr is not None)
    check(p+' native bytes match df LFS',hashlib.sha256(path.read_bytes()).hexdigest()==ptr[1].decode() and path.stat().st_size==int(ptr[2]))
    if p.endswith('.mp4'):
        r=subprocess.run([ffprobe,'-v','error','-show_streams','-show_format','-of','json',str(path)],capture_output=True,encoding='utf-8')
        check(p+' probe successful',r.returncode==0,r.stderr)
        streams=json.loads(r.stdout)['streams'];v=streams[0]
        check(p+' 1620x1080 H264 yuv420p30 no audio',len(streams)==1 and v['codec_name']=='h264' and v['width']==1620 and v['height']==1080 and v['pix_fmt']=='yuv420p' and v['r_frame_rate']=='30/1')
        r=subprocess.run([ffmpeg,'-v','error','-i',str(path),'-f','null','-'],capture_output=True,encoding='utf-8')
        check(p+' full decode',r.returncode==0 and not r.stderr.strip(),r.stderr)
        movies.append(p)
    else:
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            masks.append(dict(path=p,size=list(im.size),mode=im.mode))
check('20 unique preserved meta GUIDs',len(guids)==20 and len(set(guids))==20)
check('18 SBS and2 masks',len(movies)==18 and len(masks)==2,masks)
actions=['greet','idle','reject','touch_head_high','touch_head_low','touch_hand_high','touch_hand_low','touch_body_high','touch_body_low']
loading=[]
for hero,skin in [('1036','103603'),('1017','101705')]:
    own=[f'client/Assets/Res/Video/HeroClubVideo/RoleF{hero}_{skin}_{a}_sbs.mp4' for a in actions]
    check(skin+' exact9 loaded by naming',set(own)=={p for p in movies if f'_{skin}_' in p})
    loading.extend(dict(skin=skin,action=a,own_path='Assets/Res/Video/HeroClubVideo/'+Path(p).name,scope='offline naming only; ResourceMgr index and runtime pending DLC/Unity') for a,p in zip(actions,own))
    mask=f'client/Assets/Res/UI/Spirits/Club/images/mask/RoleF{hero}_{skin}_mask.png'
    check(skin+' own mask path',mask in expected)
source_files={
    'loader':'client/Assets/Scripts/UI/Club/UIHeroClub.Interact.cs',
    'collector':'client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/AssetBundleCollect.cs',
    'folders':'client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/Tools/Tools.cs',
    'importer':'client/Assets/GameMainLogicEditor/AssetPostprocessor/CustomizeAssetPostprocessor.Texture.cs',
}
sources={}
for name,p in source_files.items():
    raw=git('show','HEAD:'+p);text=raw.decode('utf-8-sig');sources[name]=text
    (OUT/(name+'_master_source.cs.txt')).write_bytes(raw)
    check(name+' source not staged',p not in expected)
check('runtime self path then fallback',all(x in sources['loader'] for x in ['RoleF{heroCfgID}_{dressCfgID}_{nameSuffix}_sbs.mp4','RoleF{heroCfgID}_{dressCfgID}_mask.png','ResourceMgr.Exists(path, false)']))
check('existing video and mask folder collection',all(x in sources['folders'] for x in ['("HeroClubVideo", "Assets/Res/Video/HeroClubVideo", "VideoClip")','("HeroClubImage", "Assets/Res/UI/Spirits/Club/images", "Texture2D")']))
check('per-skin video bundle grouping','CollectHeroClubVideosByPrefix' in sources['collector'] and 'HERO_CLUB_VIDEO_FOLDER' in sources['collector'])
check('existing readable R8 mask importer','Spirits/Club/images/mask/' in sources['importer'] and 'ConfigurePlatformTextureSettings_R8_Mask' in sources['importer'])
result=dict(at=datetime.now().astimezone().isoformat(),worktree=str(WT),branch=BRANCH,base_master=git('rev-parse','HEAD').decode().strip(),source_df=SOURCE,passed=len(checks),failed=0,checks=checks,loading_paths=loading,dk_or_code_or_collection_changes_needed=False,unity_used=False,dlc_built_or_published=False)
(OUT/'offline_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(passed=len(checks),files=40,lfs_assets=20,meta_guids=20,decoded_SBS=18,masks=2,unity_used=False),ensure_ascii=False))
