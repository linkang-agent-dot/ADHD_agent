from pathlib import Path
import sys,os,json,winreg,subprocess
from datetime import datetime
root=Path(__file__).parent;case=root/'续册开发_20261120';out=case/'合流_df_tip_20261120'
if not os.environ.get('GITLAB_TAP4FUN_TOKEN'):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['GITLAB_TAP4FUN_TOKEN']=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools');import gitlab_mr
snap={}
for label,iid,folder,expected in [('df',5948,'cardbook-prestige-20261120','eeda3e7b5b99e36d107da6220be99854068daa3d'),('master',5957,'cardbook-prestige-master-20261120','8c4bd2ed7a15cbd68e1559fbb35068fde9b3ad1e')]:
    w=Path(r'D:\X3Worktrees')/folder
    m=gitlab_mr._req('GET',gitlab_mr.API+'/projects/2859/merge_requests/'+str(iid))
    remote=subprocess.check_output(['git','-C',str(w),'ls-remote','--heads','origin','refs/heads/'+m['source_branch']],text=True).split()[0]
    local=subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()
    assert local==remote==m['sha']==expected
    assert m['draft'] and m['state']=='opened' and not m['has_conflicts'] and not m.get('merged_at')
    snap[label]={k:m.get(k) for k in ['iid','web_url','sha','source_branch','target_branch','draft','state','has_conflicts','merged_at']};snap[label]['remote_sha_exact']=True
(out/'MR回读与远端核实.json').write_text(json.dumps({'at':datetime.now().isoformat(),'mrs':snap,'PUSH_VERIFY':'Automatic could not locate repo; manual ls-remote exact SHA verified'},ensure_ascii=False,indent=2),encoding='utf-8')
p=case/'README.md';s=p.read_text(encoding='utf-8')
s=s.replace('df目标更新产生冲突、等待手册修复合入通知后一次合流','df冲突已在最新tip上合流消除，GitLab回读无冲突')
s=s.replace('`9453421d6875ab745b6e907c66df11cf15b10a39`，WT','`eeda3e7b5b99e36d107da6220be99854068daa3d`，WT')
s=s.replace('GitLab现查conflicts=True','GitLab现查conflicts=False')
s=s.replace('[MR回读与远端回执](定案_1345/MR与远端核实.json)','[当前MR回读与远端回执](合流_df_tip_20261120/MR回读与远端核实.json)')
s=s.replace('2. df刚入星辉礼堡a176f65/2e0d029，目标变更与本分支Text/Reward/i18n缓存/MD5相交，GitLab报冲突；!5941仍opened。遵11:28等手册合入通知后统一逐文件/TSV逐字段合流并重导表，不盲rebase/cherry-pick TSV。[目标增量](定案_1345/df目标增量.json)。','2. df冲突已按leader14:19指令解决：原9453421d687合入固定目标a176f65形成双父eeda3e7b5b9，不force、不cherry-pick TSV。手册修复已含最终17行绑定；目标后续合入!5941/!5944时核相同引用去重，不保留旧OnLoad3行。')
s+='''
## 当前df合流证据（14:19派单）

最新df head=eeda3e7b5b99e36d107da6220be99854068daa3d，两父9453421d687+a176f65；master仍8c4bd2ed7a1。!5948与!5957回读均Draft/opened/无冲突，未合入、未部署、全开关0。[新离线回执](合流_df_tip_20261120/离线验证回执.json) / [当前远端核实](合流_df_tip_20261120/MR回读与远端核实.json)。

Text75处与Reward11处由官方driver融合；17项缓存冲突由官方完整导表重新生成，exit0。客户端/服务端0错，30/30测试；15表双向零丢行、目标未改行真变0、零串列、Reward/Pack无撞号、资源无损、目标差量静态检查0问题。值级原报12项仅col0 key打包，逐key107578×16语种及本功能4key全保真：[12项判定](合流_df_tip_20261120/i18n值级12项判定.json)。初次纯日期L4扫描0merge未采信，明确午夜重扫2次merge且包含本轮，0撞号。

下一步只等leader通知01a1f6bb归还Unity再实机。**新runtime叠加基线固定a176f65，不再用旧c9f全分支差异提取**，避免把已并入的星辉礼堡代码/美术一起叠进共享主仓。先fresh备份与三方plan，只叠合流回执net_feature_files中的最小必要文件；旧D:/X3PrestigeRuntime_20261120备份只读保留，禁止复写。共享基线若有旧OnLoad3行，只按最终手册方案去除那3行，不整文件覆盖。当前新GUI台账仍pending，未finish。
'''
p.write_text(s,encoding='utf-8')
(case/'CURRENT_TASK.md').write_text('''# 当前接管点：离线合流完成，等Unity交回通知

唯一现役入口README.md；新合流证据在合流_df_tip_20261120，13:45数值独立验收在定案_1345。
df!5948=eeda3e7b5b99e36d107da6220be99854068daa3d（双父9453421d687+a176f65），master!5957=8c4bd2ed7a15cbd68e1559fbb35068fde9b3ad1e，均Draft/opened/无冲突，远端精确匹配；未合入部署启用。
df最新导表exit0、客户端/服务端0错、30/30测试；15表双向零丢行、目标真变0、零串列、Reward/Pack无撞号、资源无损、静态目标差量0问题。值级12项key打包告警已全量逐key/16语种核销，目标107578key+续册4key完整。
用户定总3轮，R2=R3同2R、余卡/券保留、无续轮外显、开关0不变。AI过期重领为服务端true=已领语义误报，已回note903536；这三处代码本次merge未改。
14:19最新派单已解除先等手册合入再解冲突的旧等待：df冲突现已处理，不重复等!5941才动。
下一步仅等leader通知共享Unity从01a1f6bb交回，再新基线登记/最小叠加/连续录屏/逐字节还原。当前未占用Unity、不写主仓。GUI新规则仍未实机，台账pending，旧扣全副本视频不作新证据。
runtime叠加基线必须固定a176f65，不能用旧c9f→新HEAD全部差异（会夹入星辉礼堡）。新建D盘run根，不覆盖旧D:/X3PrestigeRuntime_20261120还原备份。
两WT已提交内容干净，df原prestige-export.log保留。新家具候选已取消，master推送已获准且完成，不再询问。
''',encoding='utf-8')
p=root/'续册开发方案_20261120.md';s=p.read_text(encoding='utf-8')
s=s.replace('等leader通知df合入再合流','目标后续合入时核同一绑定去重')
s=s.replace('新GUI待交接，df目标更新冲突待手册合入通知后统一合流','新GUI等01a1f6bb交回通知；df已以eeda3e7b5b9合流最新a176f65、回读无冲突')
p.write_text(s,encoding='utf-8')
print(json.dumps(snap,ensure_ascii=False,indent=2))
