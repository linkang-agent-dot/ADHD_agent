from pathlib import Path
from datetime import datetime
import json,os,re,sys,winreg
root=Path(__file__).parent
if not os.environ.get('GITLAB_TAP4FUN_TOKEN'):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['GITLAB_TAP4FUN_TOKEN']=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools');import gitlab_mr
assert all(json.loads((root/'最终还原回执.json').read_text(encoding='utf-8'))['checks'].values())
assert json.loads((root/'video-review-v2.json').read_text(encoding='utf-8'))['reviewed']
users=gitlab_mr._req('GET',gitlab_mr.API+'/users?username=zhangli')
zhangli=[u for u in users if u.get('username')=='zhangli' and u.get('state')=='active']
out={'started_at':datetime.now().astimezone().isoformat(),'zhangli_lookup':[{'id':u['id'],'username':u['username'],'name':u['name']} for u in zhangli],'mrs':{}}
expected={5948:('2e99c69f7f71b89e23a44f5a667db2839e0c458d','dev_festival'),5957:('b6cc08d5580a1eada3bc7b3890c3e62527b6d3d7','master')}
for iid,(sha,target) in expected.items():
    url=gitlab_mr.API+'/projects/2859/merge_requests/'+str(iid);before=gitlab_mr._req('GET',url)
    assert before['state']=='opened' and before['sha']==sha and before['target_branch']==target
    description=f'''黑五节日鉴藏册1081002允许玩家主动确认续册，总3轮含首轮；R2/R3同奖、每种卡只扣1张、余卡结转。默认关闭，未部署未启用。当前源commit `{sha}`；对侧MR !{5957 if iid==5948 else 5948}。

### 11-20用户定案
R2=R3，每轮六页奖合计：英雄美酒4、万能传奇信物2、自选券4；整本奖：蓝64、紫26、橙18、1小时加速4。续轮无铭牌82050、无家具151110或新家具。页奖826182～826187，整本826188；正式所有PrestigeOpen=0、最大轮数3。

每卡消耗1，剩余重复卡直接计入下一轮；自选券、回收币、未开包及原到期时间保留。首次卡奖/BP/已领荣誉不清。三份全套藏品可以连续完成三轮，这是用户保留余卡规则的直接结果。

### 线上与老客户端兼容
- 无轮次旧档=R1；收集中玩家不自动改变。已领取整本奖者仅在新入口确认后续R2，登录不清档。
- bookRounds/completedBookRounds/bookRoundDeadlines仅DB。复用现有负值消息编码并带expectedRound；网络proto、旧字段号和MESSAGE_VERSION未修改，旧DLC不发续册请求就不扣卡，首轮正值领奖保持原链路。旧DLC二进制实包尚未实机验证。
- 缺卡、过期、重复ID、跨册共享、旧轮次、关闭开关、到达上限均在扣卡前拒绝。沿用同星独立抽原API，无改抽取分布。
- 沿原OpenReq AO106911/CardBookUnlockService截止清新增轮次，保首轮已领防重；AO106113是页签入口。
- 存档canReward=true表示已领奖，GetDataForClient临时取反后下发。过期恢复true是防重，不能按客户端含义改false；原AI误报证据见!5948 note903536。30测试含过期恢复防重。

### 合流及验证
真3-way吸收最新目标{target}，保住已合入手册17行prefab绑定、去除旧OnLoad3行，并保留海域KeepOriginalUI。未cherry-pick、未批量选边。本人WT官方ExportTable exit0；客户端/服务端0错；各30/30测试，双向零丢行、值错0、未改行真变0、16语种无丢key。master四条目标文案只补空尾列的软告警逐格确认无数据变化；全局组键扫描存量452处目标blob相同，本次新增0。

新QA32842在合流候选MVID c3bf312a-7ed9-4e29-a778-86016212f163实际R1→R2→R3；R2/R3七项净增完全吻合；首卡5→4→3、券币包和首次54/BP0保留；新确认弹窗、四资源及1h×4清楚；实际重放不多发、不多扣、第3轮无第4轮入口。本地开关1→0后服务端/客户端均0，已有R3档及资源/限时券保留，册页无遮挡且无入口。

连续MP4 358.167秒、7938原帧/22.2fps，最终边界标注版全片解码0并自看，GUI finish/complete通过。233.7～323.1秒附加换号尝试复用同号、出现独立检疫开场，已明确橙色“不计验收”；首轮关闭态数据、重连引用前轮证据，旧DLC实包/已购BP/自然到期不冒称本轮新验。另有原书架/手册合流626秒连续片保留。

证据：`D:/X3PrestigeMerge_Handbook_20261120/ready-runtime-2010/`（最终MP4、录屏时间点、GUI台账、资源净增、关闭开关、还原回执）；离线证据df目录及master-refresh-1933/master目录。唯一入口：`KB/产出-数值设计/X3_节日集卡册搬运/续册开发_20261120/README.md`。共享Unity已逐字节还原交回，9748文件/8016偏好/原MVID/HEAD/index/status九项true。

### 发布与接管
按x3-mr-effect-check当前精确SHA检查：**服务端部署重启 × 客户端DLC**，新增配置列和CSShared模型进主程序集，不能只推Hotfix；网络消息版本未变。保持开关0部署，先完成DLC覆盖与核验，再由用户另批开启开关及服务器范围。未合入、未部署、未启用。
依leader16:42授权去Draft并走当前SHA的AI重审；df审过由leader合，master交zhangli。本窗不合MR。
'''
    (root/f'mr-{iid}-ready-description.md').write_text(description,encoding='utf-8')
    (root/f'mr-{iid}-before-ready.json').write_text(json.dumps(before,ensure_ascii=False,indent=2),encoding='utf-8')
    payload={'title':re.sub(r'^(?:Draft:|WIP:)\s*','',before['title'],flags=re.I),'description':description}
    if iid==5957 and len(zhangli)==1:payload['reviewer_ids']=sorted(set([u['id'] for u in before.get('reviewers',[])]+[zhangli[0]['id']]))
    gitlab_mr._req('PUT',url,payload);after=gitlab_mr._req('GET',url)
    assert not after['draft'] and after['state']=='opened' and after['sha']==sha
    assert after['description'].rstrip()==description.rstrip()
    out['mrs'][str(iid)]={k:after.get(k) for k in ['iid','title','draft','sha','target_branch','state','has_conflicts','reviewers','web_url']}
    (root/'ready-receipt.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(iid,'Ready',sha,'reviewers',[(u['username'],u['id']) for u in after.get('reviewers',[])],flush=True)
