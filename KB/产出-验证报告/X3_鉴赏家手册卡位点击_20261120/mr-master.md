修复金秋黑金鉴藏册（节日册1081002/AO106113）鉴赏家手册点击藏品卡图打不开详情的问题。普通/黑金页及所有章节使用同一个卡位模板，本次在克隆前补上其现有EventTriggerListener引用，由MiniGameCardItem.Start沿用原来的详情、点击埋点及音效回调。

## 改动

- `client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs:111-113`：OnAutoLoad后取`m_GoSlot/Card`的MiniGameCardItem，赋值同节点已有的TriggerListener；两行代码和一行原因注释。合计1文件、3增0删。
- 不改共享MiniGameCard.prefab、MiniGameCardItem及奖励/许愿/分享业务。两个页签按钮本身在Auto_UICardBookHandbook已有绑定，无需另补。全章节通过RefreshPage使用相同m_GoSlot模板，因此同一次修复覆盖所有卡位。
- 并行开发提示：B的`feature/cardbook-prestige-20261120`也在改本文件，吸收本修复时只保留OnLoad这3行，不整文件同步；由leader通知B。

## 验证与边界

- 基于最新origin/master `0d72afd148032389b014d84ef6c4fbd86b36db6a`。
- 修前静态检查证实MiniGameCardItem.TriggerListener=fileID0，但同根已有启用的EventTriggerListener；Start只有非空引用才注册详情回调。手册仅一个共享Slot/Card模板。修前断言失败、修后通过。
- 冻结本提交树`c7546e3e540eee8e7c2fe3bb6089792a293e7172`，Unity自带Roslyn离线全量编译：7724源文件，exit0、0错误；未连接或占用共享Unity。日志`D:/HandbookClick_20261120/master/compile.log`，输入SHA与依赖快照见同目录result.json。
- `git diff --check`通过；push经过原有钩子，未用--no-verify；ls-remote回读与本提交一致。
- **未实机复现、未验证修后游戏交互、未录屏。**派单所述4812起暴露/4818仍在/两位玩家共245次点击属于上游调查结论，本轮未重新取得原始线上UI记录、构建源码/CDN清单，不能作为本轮新鲜实机证据。已核的是当前分支源码、prefab绑定和编译。
- 合后验法：普通/黑金页分别点击已拥有/未拥有卡，切章后重复并退出重进；确认详情的许愿/分享及频道选择仍遵循现有业务条件。未购买黑金页的遮罩原行为保留。

## 生效与合入

- `x3-mr-effect-check`判定：**服务器不用动；客户端需发DLC**（GameMainLogic热更C#）。不用导表、不改协议，不因本补丁单独要求整包。
- 当前只是提交MR，**未合、未发DLC、线上未生效**。master交zhangli合入；发布后用`x3_dlc_has_fix.py --fix fc8086f8bf55e33696280e57b5411e4aac2122b6`核所发DLC含修复，再验客户端更新与重启。
- 证据入口：`C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/README.md`。
