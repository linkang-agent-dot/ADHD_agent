from pathlib import Path
import json,hashlib,subprocess,re
root=Path(__file__).parent;case=root/'续册开发_20261120';out=case/'定案_1345'
validation={}
for label,name in [('df','cardbook-prestige-20261120'),('master','cardbook-prestige-master-20261120')]:
    w=Path(r'D:\X3Worktrees')/name;logs=Path(r'D:\X3Export')/name
    head=subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()
    server=(logs/'server-final1345.log').read_text(encoding='utf-8')
    tests=(logs/'tests-final1345.log').read_text(encoding='utf-8')
    client=(logs/'client-final1345/client_compile.log').read_text(encoding='utf-8')
    export=(logs/'final1345.log').read_text(encoding='utf-8')
    assert '0 个错误' in server and not re.search(r'\berror (?:CS|MSB)\d+',server)
    assert re.search(r'通过:\s+30',tests) and re.search(r'失败:\s+0',tests)
    assert not re.search(r'\berror CS\d+',client)
    assert 'Official phase-B export + C# generation completed.' in export and 'Traceback' not in export
    validation[label]={'head':head,'export_exit':0,'server_errors':0,'client_errors':0,'tests_passed':30,'log_paths':{
        'export':str(logs/'final1345.log'),'server':str(logs/'server-final1345.log'),'tests':str(logs/'tests-final1345.log'),'client':str(logs/'client-final1345/client_compile.log')},
        'sources_sha256':{p:hashlib.sha256((w/p).read_bytes()).hexdigest() for p in ['client/Assets/Scripts/CSShared/Game/CardBookPrestigeState.cs','gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv','gdconfig/tsv/CardGallaryGroup__CardGallaryGroup.tsv','gdconfig/tsv/Reward__Reward.tsv','gdconfig/tsv/i18n/Text__Text.tsv','server/Tests/GameServer/CardBookPrestigeTest.cs']}}
    description=f'''黑五鉴藏册1081002增加玩家确认续册，总3轮含首轮。旧玩家不自动扣卡，无轮次旧档按R1；默认关闭，不部署不启用。当前源commit `{head}`。

11-20用户定：R2=R3同2R，每轮页奖合计酒4/信物2/自选券4，整本蓝64/紫26/橙18/1小时加速4。随后本会话用户明确取消新家具，续轮无铭牌82050、无首轮家具151110。两轮页GID共用826182～826187、册奖[826188,826188]，全部PrestigeOpen=0、max3。

主动切轮每种藏品只扣1张，余卡直接计入下一轮；自选券/回收币/未开包保留。首次卡奖与BP已领集合不重置，避免重复权益。每张卡原有3份即可连续毕业，已在方案披露。

兼容逐项：
- 线上收集中玩家不受影响，已领整本者仅主动确认续R2；登录不自动清档。
- bookRounds/completedBookRounds/bookRoundDeadlines仅DB，旧登录BSON不加字段；旧DLC首轮正值领奖不变，不发新续册语义就不会扣卡。
- 复用现有消息互斥负值编码，附expectedRound；没有网络proto/字段号/MESSAGE_VERSION改动。旧counter handler为空，会忽略新增负值状态。
- 保持同星独立抽df!5629/master!5630的原API，本次不更改抽取分布。
- 沿原Book.OpenReq AO106911/CardBookUnlockService截止，清新增轮次并保首轮已领防重；AO106113为页签入口。不扩大删除旧藏品。
- 续册前校验活动仍开、整本及待领奖领完、轮次上限、卡/组不跨册共享；缺卡/0张/重复ID/旧轮次均在扣卡前原子拒绝。
- 手册吸收!5941/!5944最终17行prefab引用并撤旧OnLoad3行，等leader通知目标合入再去重，不覆盖整文件。

本轮验证：本人稀疏WT官方ExportTable exit0；客户端与服务端离线编译0错；各30/30测试（新增余卡1→0、5→4、两次续轮、重放不多扣、缺卡/0张/重复ID无部分修改）；独立数值12/12、底层双WT46/46，0 blocker/0 warn；首轮/BP原源行保真，11新增Reward固定数量概率10000。导表无关输出已还原，未改C#编译源。

实机分栏：旧三轮/重连/关闭开关录屏592秒和资源展示99秒保留历史，它们测试的是“扣全副本”旧规则，不能证明本轮余卡规则。**本轮新确认文案、余卡结转与正式四资源奖排版尚待共享Unity交接后补验**；已请求归属确认，不抢其他窗口。旧DLC实包、真实BP购买和快进到期未核。当前没有生产验证结论。

发布口径：CSShared DataModel和配置类进入服务端主程序集，需要部署重启，Hotfix单独不足；客户端代码/配置/16语种通过DLC。先关闭状态部署、完成DLC覆盖及核验，再单独批准服务端开关；两个MR仅Draft，不合入不部署不启用。

方案：KB/产出-数值设计/X3_节日集卡册搬运/续册开发方案_20261120.md/html。
定案/独立验收/配置映射与新日志：续册开发_20261120/定案_1345；旧阶段A/旧录屏不得顶替本轮实机验收。
'''
    (out/(label+'-mr-description.md')).write_text(description,encoding='utf-8')
(out/'离线验证回执.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf-8')
manifest=json.loads((out/'gui-evidence.json').read_text(encoding='utf-8'))
inspection=json.loads((out/'inspection.json').read_text(encoding='utf-8'))
manifest['targets']={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in inspection['targets']}
manifest['build']={'status':'pass','path':validation['df']['log_paths']['client'],'exit_code':0}
manifest['runtime_pending_reason']='New carryover rule/confirmation and final four-resource UI require shared Unity handoff; ownership file has handoff_to=linkang-a6. Earlier videos are historical, not reused as new acceptance.'
(out/'gui-evidence.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:{'head':v['head'],'export_exit':0,'client_errors':0,'server_errors':0,'tests_passed':30} for k,v in validation.items()},ensure_ascii=False))
