修复节日集卡册鉴赏家手册藏品卡位漏绑点击引用，恢复现有卡详情入口。普通/黑金页与所有章节共用同一个Slot模板，初始化模板后再由现有克隆与刷新逻辑使用。

## 改动与并行开发

- 仅`client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs:111-113`，OnAutoLoad后为`m_GoSlot/Card`的MiniGameCardItem.TriggerListener赋同节点已有EventTriggerListener；2行代码+1行注释，1文件3增0删。
- 不改共享卡片prefab或奖励/许愿/分享流程。两个页签本身已有点击绑定，本修复通过共同卡位模板覆盖两页和所有章节。
- B的`feature/cardbook-prestige-20261120`也改本文件：由leader通知B rebase/吸收本修复的3行，禁止整文件覆盖。

## 验证

- 基于最新origin/dev_festival `c9f29fb577bb39ccaa5570e15187ce86cdddbcb5`，修复与master版相同。
- MiniGameCardItem引用fileID0且同根现有EventTriggerListener已启用；Start非空才注册UIFirstGetCard回调；共享Slot模板确认。修前静态断言失败，修后两支通过。
- 冻结提交树`d45d54caa4d58ee44e8ea80d044574c3024018fa`，Unity自带Roslyn离线全量编译7729源文件，exit0、0错误。日志`D:/HandbookClick_20261120/df/compile.log`；依赖快照/逐源SHA见result.json。未占共享Unity。
- diff --check通过，正常push钩子未跳过，ls-remote匹配源提交。
- **未实机复现、未做修后游戏交互/录屏**。派单中的4812/4818和两位玩家245次点击为上游结论；本轮尚未取到原始UI记录、构建源码/CDN清单，未冒充为本轮亲验。当前依据为分支源码、prefab绑定及离线编译。
- 合后需普通/黑金两页、已拥有/未拥有卡、切章/退出重进，验证打开详情及后续许愿/分享/频道选择；保留现有资格与遮罩限制。

## 生效与合入

服务器不动；客户端**发DLC**（GameMainLogic热更代码）。本补丁不改配置/协议，不跑导表或Jenkins。
本MR不自行合；df审查过由leader合。**未合、未发DLC、未实机验收**。发布后核DLC包含514c545c4d5f9cd1aae700c8d2a87a38ffb37e0e。
证据入口：`C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/README.md`。
