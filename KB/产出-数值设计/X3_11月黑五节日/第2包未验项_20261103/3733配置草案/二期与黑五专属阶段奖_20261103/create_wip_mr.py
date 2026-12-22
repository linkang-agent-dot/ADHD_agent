from pathlib import Path
import sys,json,subprocess,hashlib,datetime
O=Path(__file__).parent
W=Path(r'D:/X3Worktrees/bf-flashsale-p2-20261103')
sys.path.insert(0,r'E:/X3Worktree_BFAlbum_20261102')
import gitlab_ops as api
branch='feature/bf-flashsale-p2-stage-df11-20261103'
sha=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD']).decode().strip()
remote=subprocess.check_output(['git','-C',str(W),'ls-remote','origin','refs/heads/'+branch]).decode().split()[0]
assert remote==sha
assert not subprocess.check_output(['git','-C',str(W),'log','origin/'+branch+'..'+branch,'--oneline']).strip()
commit=json.loads((O/'commit_verify.json').read_text(encoding='utf-8'))
assert commit['commit']==sha and commit['prepush_exit_code']==0 and commit['committed_sources_match_export']
payload={
 'source_branch':branch,'target_branch':'dev_festival_11',
 'title':'WIP: X3NEW-3733 二期抢购换投放与黑五专属阶段奖',
 'remove_source_branch':False,
 'description':'''第二期抢购新增独立 AO101051 / FlashSale8212，九档结构、价格、每场个人限购和本服共享份数照抄首期101049/8210。只将两档黑五钥匙25/500换成航海罗盘12/250，衔接P4航海102818；其余七档奖励不变。首期钥匙包保持原样。运营计划首期11-14～15、二期11-28～29；TimeController保持0，本MR不操作iGame。

两期累计3/6/10份均改挂黑五专用Reward8212201/2/3，分别为感恩鉴赏蓝230012/紫230013/橙230016箱各1；通用钻石组302/2022/100内容不变。真实货架最低条件售价40/200/1000钻，普通价80/400/2000钻，合计最低1240钻，对比原620钻；这是有权益条件、日限购的售价口径，非开箱收益期望或回收价值。箱子关联册1081002，前置为AO106911已开始。

新增9 Pack211240～211248、9货架821201～821209，现金八包已追加至累充100652～100656白名单；新增Reward内部行固定16134000～16134027，经dev/df/df11/qa四分支查号，非max+1。11文本键16语全部复用已有翻译，无新资源/DK/代码改动。实际提交仅六张TSV。

待业务审阅：
- 低档精确同比为12.5罗盘，默认12，少4%；另有玫瑰10/200备选，完整对照表见KB。
- 原高档罗盘保留，因此211246与211248均$99.99/250罗盘、各限1；二期每场罗盘上限由300到562（+262），六场最多+1572，属于换投放增加的付费供给。
- 抢购沿源6级可进，P4航海7级可进，6级买家需升级后消费罗盘。
- 两期按独立活动实例设计分别累计/领取；真实领取防重、跨场/重登、支付及开箱未验。

验证：
- 自有WT D:/X3Worktrees/bf-flashsale-p2-20261103，base df11@8914a697；在gdconfig/Tools/table_exporter运行 C:/Python314/python.exe -X utf8 ExportTable.py，exit0、0错误；343警告=342未用proto import+1稀疏WT会所素材检查跳过。六源SHA与提交逐文件一致。
- 导出bytes反查AO→玩法→九货架→Pack/Reward、两期专用阶段组、现金白名单及反向索引通过；独立task-checker数值/配置边界17/17通过，仅放行WIP送审。
- 配置pre-push dry-run通过；未触发Jenkins。运行录屏按用户最新指令暂停（运行版本阻塞#16）；本MR不声称GUI或运行验收通过。

证据唯一入口：C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/第2包未验项_20261103/3733配置草案/二期与黑五专属阶段奖_20261103/README.md
对照：二期货架与黑五阶段奖_对照.md；导表：ExportTable.log / export_result.json；导出反查：exported_bytes_verify.json。

保持WIP，不合入、不部署。Google Sheet同步、正式运营时间及同版运行验证未做；不改钥匙之外既有商品、Skin15、Unity、主仓或其他在途分支。'''
}
existing=api.req('GET','/merge_requests?state=opened&source_branch='+branch)
if existing:
 assert len(existing)==1
 d=existing[0]
 assert d['target_branch']=='dev_festival_11' and d['work_in_progress']
else:
 d=api.req('POST','/merge_requests',payload)
d=api.req('GET',f"/merge_requests/{d['iid']}")
assert d['state']=='opened' and d['work_in_progress'] and d['sha']==sha and d['target_branch']=='dev_festival_11'
(O/'mr_create_payload.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
(O/'MR_readback.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
receipt={'at':datetime.datetime.now().astimezone().isoformat(),'commit':sha,'remote_sha':remote,'push_verified':True,'unpushed_commits':0,'MR':api.summary(d),'merged':False}
(O/'delivery_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False,indent=2))
