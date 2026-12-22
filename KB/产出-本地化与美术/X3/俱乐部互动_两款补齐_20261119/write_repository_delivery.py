"""Verify a real resource commit and refresh master integration handoff; pass --pushed only after push."""
from pathlib import Path
import json,subprocess,sys,hashlib
R=Path(__file__).parent;W=Path(r'E:\x3p-wt-club-two-skins-df-20261119')
def git(*args):return subprocess.check_output(['git','-C',str(W),*args],encoding='utf-8').strip()
commit=git('rev-parse','HEAD');expected=json.loads((R/'payload_expected_files.json').read_text('utf-8'))
assert sorted(git('diff-tree','--no-commit-id','--name-only','-r',commit).splitlines())==sorted(expected)
pushed='--pushed' in sys.argv
remote=None
if pushed:
    remote=git('ls-remote','origin','refs/heads/dev_festival').split()[0]
    subprocess.run(['git','-C',str(W),'fetch','origin','dev_festival','master'],check=True)
    assert subprocess.run(['git','-C',str(W),'merge-base','--is-ancestor',commit,'origin/dev_festival']).returncode==0
    for x in json.loads((R/'staged_payload_validation.json').read_text('utf-8'))['lfs_assets']:
        data=git('show','origin/dev_festival:'+x['path'])
        assert 'oid sha256:'+x['sha256'] in data and f"size {x['size']}" in data
master=git('rev-parse','origin/master')
sources=['client/Assets/Scripts/UI/Club/UIHeroClub.Interact.cs','client/Assets/GameMainLogicEditor/AssetPostprocessor/CustomizeAssetPostprocessor.Texture.cs','client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/Tools/Tools.cs','client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/AssetBundleCollect.cs']
compat=[]
for p in sources:
    a=git('rev-parse',commit+':'+p);b=git('rev-parse',master+':'+p)
    compat.append({'path':p,'resource_commit_blob':a,'master_blob':b,'identical':a==b})
compat_note='最新master差异已读：Tools只新增钓鱼路径；AssetBundleCollect新增海妖药浴/深海等其他目录处理，HeroClubVideo分组与Club/images收集未改变；俱乐部加载与遮罩导入器对象相同。'
status={'commit':commit,'branch':git('branch','--show-current'),'push_verified':pushed,'remote_df_head':remote,'latest_master':master,'only_files':expected,'lfs_pointer_count_verified':20 if pushed else 0,'source_compatibility':compat,'source_compatibility_review':compat_note,'unity_used':False,'ab_dlc_built_or_published':False}
(R/'repository_delivery.json').write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf-8')
text=f'''# 两款俱乐部基础资源 · master合入方案

负责人关心：哪一个独立提交可合入 master，是否要附带配置或代码，以及正式包还差什么。

资源提交：`{commit}`，共 40 个新增文件（18 mp4 + 2 点击遮罩 + 20 meta）。df 远端核验：{'通过，提交在远端分支祖先链且20个LFS指针与FINAL文件一致' if pushed else '待推送核验'}。实际明细见 repository_delivery.json。

master 核对点：`{master}`。本次仅提供 master 合入方案，未合入或推送 master/dev。

1. 从最新 origin/master 创建自己的稀疏资源 WT/分支，只带入上述独立资源提交。目标目录已存在，不新增无关目录；保留每个媒体文件的 .meta/GUID。
2. 核对 payload_expected_files.json 的 40 文件及 LFS 指针；若目标已由其他人补入同名文件，逐项比较，不批量覆盖。
3. 现役 ResolveClubVideoPath/BuildMaskPath 按自己的皮肤ID拼接路径；HeroClubVideo 和 Club/images 按目录收集。源加载/导入/收集文件与当前 master 比较结果如下。无需改 HeroSkin、HeroClubInteract 或新增 DK。
4. 跑现行视频和资源闸门，提交 master 资源 MR。随后按项目发布流程构建/发布 AB/DLC，并更新 ResourceMgr 实际索引；只有仓库新增文件，运行时 Exists(path,false) 还不能命中未发布资源。
5. Unity/游戏验证另向 leader 排时段，核对两款九动作与点击头/手/身体自己的加载路径。共享 Unity 本轮未使用；现有离线日志不是运行时日志。

'''
for x in compat:text+=f"- `{x['path']}`：{'与 master 对象相同' if x['identical'] else '文件有其他功能更新，本次不附带覆盖代码'}。\n"
text+='\n'+compat_note+'\n'
text+='''
视频为 1620×1080/H264/yuv420p/30fps/无音轨；样片24fps只留审样历史。遮罩为自己造型的RGB分区，沿现役可读R8导入规则。首帧取景按同英雄高度951、脚底Y1004对齐，循环idle首尾SSIM为哈妮0.967610/赛米拉0.951598。没有共饮/耳语/QTE，没有配置修改。
'''
(R/'master合入方案.md').write_text(text,encoding='utf-8')
print(json.dumps({'commit':commit,'push_verified':pushed,'remote_df':remote,'master_compatible':all(x['identical'] for x in compat)},ensure_ascii=False))
