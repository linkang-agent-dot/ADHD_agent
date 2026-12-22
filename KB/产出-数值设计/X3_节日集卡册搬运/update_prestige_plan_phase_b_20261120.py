"""Reconcile the user's three-round/Black Friday decisions into the reviewable plan."""
from pathlib import Path
import shutil

root = Path(__file__).resolve().parent
path = root / '续册开发方案_20261120.md'
history = root / '续册开发_20261120/首版留底'
history.mkdir(parents=True, exist_ok=True)
for suffix in ['.md', '.html', '.png']:
    source = path.with_suffix(suffix)
    backup = history / source.name
    if source.exists() and not backup.exists(): shutil.copyfile(source, backup)
text = path.read_text(encoding='utf-8')
changes = {
'毕业后还能再收一轮，但控制奖励总量；今天先做默认关闭的功能骨架，数值和上线节日另定。': '11-20 用户定：总共 3 轮（首轮 + 续册 2 次），直接用于现役黑五节日册 1081002 / 入口 AO 106113；开关仍默认关闭，奖励数值与多余卡处理待定。',
'先只给节日册开放，建议共 2 轮，避免无限重复领取。': '本次先对黑五节日册实现总共 3 轮（11-20 用户定），轮数仍可配置；是否推广到其他册待拍。',
'只开节日册，共 2 轮（含首轮）；开关默认关闭，上限读配置。今天占位值不代表数值定案。': '现役黑五节日册首发已定，总共 3 轮（含首轮，11-20 用户定）；配置默认上限 3，开关默认关闭。仅节日册的长期适用范围仍可调。',
'第 2 轮页奖用已有 `CardGallaryGroup.RewardsFollow`，整本奖新增后续轮奖励配置。': '第 2 轮页奖用已有 `CardGallaryGroup.RewardsFollow`；第 3 轮起新增 `RewardsFollowExtra` 列表（索引 0 对应第 3 轮）。整本奖 `PrestigeBookRewards` 的索引 0/1 对应第 2/3 轮。',
'节日结束沿用原清册时机，新轮次记录同步处理。': '节日结束按现役册截止时间清理新增轮次记录，并恢复首轮已领奖的防重标记；不额外删除原有藏品/首次奖记录。',
'页奖复用 `CardGallaryGroup__CardGallaryGroup.tsv` 的 `RewardsFollow`。': '页奖第 2 轮复用 `CardGallaryGroup__CardGallaryGroup.tsv.RewardsFollow`，第 3 轮起用尾追加的 `RewardsFollowExtra` 列表。',
'状态同步与客户端发布必须配套，不能只热更服务端就开功能。': '服务端下发可续册上限控制入口；旧 DLC 不发新的续册语义请求，服务器不会自动清其收集进度，旧客户端首轮领奖路径不变。状态同步与客户端发布必须配套。',
'结束后禁止续册；按原周期清除当前节日数据，保留应留历史荣誉；跨节日不能继承错误轮次或复领旧奖。': '结束后禁止续册；沿现役册截止时间处理新增轮次记录。现查原系统只有限时自选券到期链，没有整册清空回调：本次不扩删旧藏品，清续轮记录时保留首轮已领奖事实，防止轮数回落到 1 后复领。跨期复用同一 BookID 仍须专项核验。',
'默认关闭、奖励/轮数标“待用户定”': '默认关闭、轮数 3（用户已定）、奖励标“待用户定”',
'完成代码与离线编译；共享 Unity 未授权，不占用主仓做实机验收。': '完成代码与离线编译后，按 10:40 已送达授权登记共享 Unity、最小叠加实机验证。',
'待安排独立测试环境，覆盖旧档、两轮领奖、防重、回收、关闭开关、节日结束。': '共享 Unity 已获准；覆盖旧档、三轮领奖、防重/重连、回收、开关关闭与节日结束，连续实机录屏并逐字节还原。',
'今天目标是可审代码骨架、配置导出和离线编译，不把实机/上线写成已完成。': '今天先交可审实现，再跑获准的共享 Unity 实机；部署和 MR 合入由用户/leader 决定，不把离线通过写成已上线。',
'**① 共 2 轮还是更多；② 第 2 轮页奖/整本奖提高多少；③ 是否仅节日册；④ 首次上线是否圣诞。** 以上未拍不阻塞默认关闭的骨架开发；启用与上线另行确认。': '**已定：总共 3 轮；黑五现役节日册首发（11-20 用户定）。仍待拍：第 2/3 轮页奖和整本奖递增幅度、是否仅限节日册的长期范围、多余卡的消耗/保留口径。** 两档黑五数值建议另页给出，保持配置关闭直至定案。',
'不改主仓、不部署、不合 MR；本地提交逐块回报，**push 前请 leader 确认目标分支**。': '已获 leader 授权仅 push 同名功能分支并开默认关闭的 df Draft MR；另从最新 master 独立逐文件搬运备 master Draft MR，均不自行合并。共享 Unity 仅在登记后最小叠加、录屏并逐字节还原。'
}
for old, new in changes.items():
    assert old in text, old
    text = text.replace(old, new)
section = '''
## 上线步骤与兼容（按 x3-mr-effect-check）

1. **服务端需部署重启**：新增配置列及 `CSShared/Game/DataModel` 字段进入主程序集；只推 Hotfix 不足。默认保持 `PrestigeOpen=0`，在部署时保留老存档，无轮次字段按首轮，已毕业玩家也不自动清空。
2. **客户端发 DLC**：轮次/入口/确认、页册奖预览、新配置列和多语言均在可热更代码/Res 配置范围；本功能不改网络 proto、旧字段号或 MESSAGE_VERSION。仍需按实际发版区间检查是否被其他改动带成整包，不能由本功能结论替整批背书。
3. **先 DLC 覆盖，再开服务端开关**：确定第 2/3 轮奖励随 DLC 发布，核新版覆盖及旧 DLC 首轮可领，再热更服务端黑五册开关。入口由服务端下发的上限控制，客户端本地配置不能自行开；续册只响应带预期轮次的新语义请求（复用旧消息壳，旧 DLC 不会发送）。
4. **现役时间来源不改**：AO 106113 是节日页签/每日礼包入口；Book 1081002 的 `OpenReq` 现役绑定 AO 106911（全程预购）。续轮结束处理沿这个相同截止时间；没有另写一套黑五结束日期。
5. **上线前必核**：老收集中/已毕业/无字段旧档；旧 DLC 无入口不自动清；同星独立抽（df !5629/master !5630）叠加；总共 3 轮的上限、防重与重连；结束轮次清理。与另窗“鉴赏家手册卡位点击修复”逐文件合流，禁止覆盖。

当前只有本地提交与离线证据；MR、实机、部署、DLC、开关分别记账。服务器部署和 DLC 的具体执行人/时间仍由 leader 安排，本窗口不自动上线。

'''
text = text.replace('## 需用户拍板\n', section + '## 需用户拍板\n')
path.write_text(text, encoding='utf-8')
print(path)
