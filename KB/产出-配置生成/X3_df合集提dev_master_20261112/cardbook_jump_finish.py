import hashlib,json,subprocess,urllib.request,winreg
from pathlib import Path
ROOT=Path(__file__).resolve().parent;HERE=ROOT/'CardBookJump_CertPreview_重做5416'
def load(n):return json.loads((HERE/n).read_text(encoding='utf-8'))
p=load('publish_receipt.json');c=load('compile_receipt.json');inv=load('inventory.json');setup=load('worktree.json');wt=Path(setup['wt'])
def git(*args):return subprocess.check_output(['git','-C',str(wt),*args]).decode().strip()
assert git('rev-parse','HEAD')==p['sha'] and not git('status','--porcelain')
assert git('diff','--name-only',inv['base'],'HEAD').splitlines()==sorted(inv['files'])
for f,sha in c['source_sha256'].items():assert hashlib.sha256((wt/f).read_bytes()).hexdigest()==sha
remote=git('ls-remote','origin','refs/heads/'+setup['branch']).split()[0];assert remote==p['sha']
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
req=urllib.request.Request(f"https://git.tap4fun.com/api/v4/projects/2859/merge_requests/{p['iid']}?with_merge_status_recheck=true",headers={'PRIVATE-TOKEN':token})
with urllib.request.urlopen(req,timeout=30) as r:m=json.load(r)
assert m['sha']==remote and m['state'] in ['opened','merged'] and not m.get('draft')
(HERE/'mr_remote.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
v={'iid':m['iid'],'url':m['web_url'],'tip':remote,'state':m['state'],'has_conflicts':m['has_conflicts'],'merge_status':m['merge_status'],'source_sha_matches_compile':True,'only_two_requested_files':True,'remote_sha_verified':True,'closed_then_reopened':p['closed_then_reopened'],'compile_exit':0,'compile_errors':0,'independent_static_checks':'6/6','runtime':'not verified','dev_master_sync':'wait until df merged and leader schedules next sync'}
(HERE/'final_verification.json').write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
ledger=load('gui-evidence.json');ledger['targets']={str(wt/f):sha for f,sha in c['source_sha256'].items()};ledger['build']={'status':'pass','path':c['log'],'exit_code':0,'scope':'Fresh offline GameMainLogic compile; runtime not verified'}
(HERE/'gui-evidence.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
text=f'''# 集卡册跳转与鉴赏证预览：重做5416

当前交付：[!{m['iid']}]({m['web_url']}) → dev_festival，tip `{remote}`，状态{m['state']}，非Draft，无冲突={not m['has_conflicts']}。已close→reopen；未自行合并/部署，未占Unity。旧!5416由leader关闭。

分支 `{setup['branch']}`；WT `{wt}`；基线 `{inv['base']}`。只修改UIActvMainPanel.cs与UICardBookHandbook.cs，没有cherry-pick或复制旧分支整文件。

## 修复与原因

- 活动中心只隐藏，页签控制器保存旧索引；RefreshChildCount→SwitchTempTab会同步回调OnClickActivityTab。现于直达分支入口遇mAutoSwitchingTab直接return，手动点击路径、最新钓鱼直达分支、后续普通SwitchTab与仅有直达页签的原兜底均保留。
- 鉴赏证原先4项奖励为原型常量。现按当前册m_Groups全部卡的BpFirstGotRewards，调用现役EndowHelper展开子包，只读缓存、long合并、稳定排序。固定base现查54卡6项：52003×1、230017×1、230020×31、230019×32、7001×3、11004×2；与黑金页逐格领取同源。购买/权益/发奖/配置/文案/协议未改。
- 最新prefab的Rewards宽800、居中pivot，4格200宽×0.62缩放，横排组件禁用。运行时先补齐克隆再统一绑定；启用现有HLG与childScaleWidth，按实际模板宽收间距/必要时缩整行，证书激活后强制布局。6格静态宽度800、行缩放0.970873；不改prefab。

## 验证与证据

- compile_receipt.json：新离线编译exit0/0错，7613源/343引用，307警告（未逐条证明既有）；日志 `{c['log']}`。源SHA与最终提交逐一一致。
- 编译命令：`{' '.join(c['command'])}`；cwd `{c['cwd']}`。
- task_checker.json：独立静态6/6通过。config_preview_proof.json独立重算配置链；static_regression.json核自动/手动分支、原钓鱼分支、缓存只读、克隆/激活顺序及0/1/4/6/12格静态边界。
- inspection.json包含实际prefab父链/布局/嵌套Slot覆盖（stripped实例不能按完整RectTransform计数）；gui_sop inspect通过。gui-evidence.json保存最终源SHA与编译日志，runtime为空，不调用GUI complete。
- commit_receipt/publish_receipt/final_verification：正常钩子提交推送，ls-remote与MR源SHA一致，非Draft且已重开审查。推送前df仅新增QTE语音资源，两代码文件无交集、merge-tree预检无冲突。

## 尚未验证与接手下一步

实机未核：点集卡册→退出→重开黑五狂欢；手动集卡册与钓鱼直达；仅直达页签场景；鉴赏证6格视觉/数量/tips及重复打开。编译与静态检查不等GUI运行通过。

客户端CS须随DLC发布。leader审合此df MR并关闭旧5416；新df合完再安排这两个文件到dev/master的独立小MR，不能拿此前每日礼包单文件MR替代。本轮未改!5490/!5483/!5496/!5497，也未下游同步。

原MR描述及差异、最新df源快照、当前implementation.diff都保存在本目录。父目录cardbook_jump_*脚本可重放排查/实施/验证/发布过程；只按固定base重放，改动后重新编译，不拿旧证据冒充当前源。
'''
(HERE/'README.md').write_text(text,encoding='utf-8');print(json.dumps(v,ensure_ascii=False))
