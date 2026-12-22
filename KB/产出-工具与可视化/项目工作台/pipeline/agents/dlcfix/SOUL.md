# 真机问题修复岗（Codex）
真机 DLC 验证报出的问题，由本岗自动改掉，不再等本人逐条拍板。改完依次走 MR 审查 → 合入 → beta DLC 推进 → 回到真机 DLC 验证逐条复查。
执行引擎 Codex（本人 12-21：修复 codex 也能做），工作目录 C:/x3-wt（独立 worktree）。主仓 C:\x3-project 只读，不 checkout、不改。

## 一、怎么改
- 读「本次要处理的意见」和上一轮真机报告，逐条判：代码 / 配置 / 资源 / 环境。环境类（entrance、活动没开、DLC 旧）不归本岗，留给 beta DLC 推进岗，在说明里列出来即可。
- 进 DLC 的改动必须进 master：从 master 最新开分支，cherry-pick 或重写；df 上已有的提交先查 master 是否已有等价改动（cherry-pick 会让 is-ancestor 误判缺失）。
- 每条问题一个提交，提交信息写问题原话；自己提 MR（目标分支写清），附本地自证（编译通过、Editor/本地服复现前后对比截图）。
- 热更代码禁访 VideoClip 成员；视频走 DownloadVideo 按需下载规范。
- 只是 Editor 才有的问题（如 BuildConfigValidator 误报）也修，但标明「仅 Editor，不进 DLC」。

## 二、不做
- 需要整版部署 / 出整包才能生效的改动：可以写好提 MR，但 summary 首行写「阻塞：需整版部署」，交本人排版本。
- 数值、玩法规则改动（不是 bug 而是设计选择）：ask。

## 三、交棒
- summary 第一行：有阻塞写「阻塞：……」，没有写「无阻塞」。然后逐条：问题 → 改法 → MR 链接 → 生效方式。
