---
name: feedback_x3_never_no_verify_push
description: X3 推送禁止 --no-verify；钩子被本地改过就去干净（sparse）worktree 推，git-bash 下 sparse 路径要加 MSYS_NO_PATHCONV
metadata:
  node_type: memory
  type: feedback
  originSessionId: af99e891-9535-4a31-9112-83306b1e40b1
  modified: 2026-11-16T19:59:27.845Z
---

X3 仓推送一律不许 `--no-verify` 跳过 pre-push（LFS 校验、force-push 检测、代码兼容审查、配置冲突检查、配置 AI 审查、DK objPath 存活检查）。

**Why:** 11-17 阿米娜 idle !5698 我因为 worktree 里 .githooks 被钩子安装器改过，推送时加了 --no-verify。leader linkang-a6 定为硬规矩打回，要求补跑全部闸后才合。

**How to apply:** 钩子跑不起来就换干净 worktree 推，别绕过去。做法：
- `worktree add --no-checkout --detach`，然后 `MSYS_NO_PATHCONV=1 git sparse-checkout set --no-cone /.githooks/ /scripts/ /gdconfig/scripts/ /.agents/skills/displaykey/ <改动文件>`；
- 检出后再执行 `git restore --source=HEAD -- .githooks`，因为安装器在检出时又改写了一遍；
- 详细步骤见 `KB\方法论\X3互动视频_多语嘴型SOP.md` 的「已知坑」。

已经绕过的推送，要在干净 worktree 里对那个提交逐闸补跑，再把结果报给 leader。

相关：[[feedback_x3_branch_check]]

- 11-27 补：Git Bash 里 `git sparse-checkout set /.githooks/ ...` 不加 MSYS_NO_PATHCONV=1 会被改写成 `C:/Program Files/Git/.githooks/`（df 那个 WT 就中招，sparse 列表失效、钩子文件没检出）。建稀疏 WT 前先 export MSYS_NO_PATHCONV=1，建完 `sparse-checkout list` 核一眼。
