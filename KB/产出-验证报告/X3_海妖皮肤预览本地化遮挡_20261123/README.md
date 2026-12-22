# 海妖皮肤预览本地化遮挡：候选修改，待实机验收

目标：属性说明完整可读，与 GO 按钮分开；预览主体、属性值与跳转行为保持原功能。

## 修改与原因

独立稀疏工作树 `C:/x3p-wt-mecha-preview-l10n-6a7`，分支 `fix/mecha-preview-l10n-20261123-6a7`；基线 `58a3eb22553517d32a323650d37de37eedd8c83d`。精确5文件已暂存，未提交、未推送、未合入主仓。

- `UIMechaSkinPreview.prefab`：弹窗高度1314→1400，属性容器宽880、高度交布局计算。
- 新增 `MechaPreviewAttributes.prefab` / `.meta` 与 `MechaPreviewAttributeUnit.prefab` / `.meta`：仅本弹窗引用；描述由固定355宽改为布局控制宽度，按内容计算高度，保留原名称、绑定、富文本、属性获取链。字号下限28、原36上限保持。
- 不修改公共属性Prefab、C#、本地化文案与数值。独立依赖用于隔离其他属性页面。

## 验证边界

已验证：序列化布局/绑定排查PASS；5份文件暂存完整；嵌套GUID与目标fileID均有效；`git diff --cached --check`通过；主仓宿主与公共模板SHA未变。
尚未验证：Unity导入、英文/俄文/德文/中文实际排版、GO显隐和画中画切换。布局几何计算不能代替运行时效果。未执行GUI finish/complete，未声明修复验收通过。

## 唯一续做入口

任务证据目录 `D:/CodexWork/MechaSkinPreview_Localization_20261123/`：`candidate.patch`完整候选、`layout-plan.json`源指纹与GUID、`inspection.json`布局与绑定、`offline_patch.json`静态结果、`gui-evidence.json`待实机记录。

当前外部阻塞：共享Unity所有权记录为用户续册按钮自测，handoff=null；需用户/当前owner正式交接后才能切换界面。D盘实查3.92GiB，未构建/渲染；不自行删除他人文件。已向leader回报并提出短时验收交接。

收到交接后：复核主仓目标最新SHA→备份并受控暂挂5份资源→使用现有HTTP DebugUtils桥、不开第二Unity、不改主仓C#→真实预览验证en_owned/ru_owned/de_owned/zh_owned/en_unowned/en_swapped→保存截图与边界/文本/资源/交互观察→恢复共享环境→GUI finish/complete通过后再提交交付。若主仓目标已经变化，先比对并适配，不覆盖其他窗口改动。

审批/交接须读当前记录：`C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/海妖拼图_20261030/共享Unity_20261102.json`。不依赖本文历史快照抢占。
