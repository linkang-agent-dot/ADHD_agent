# MR 快检（quick-check）

MR 推上来几分钟内，在 MR 页面给出一条 `quick-check` commit status：服务端编不编得过、相关单元测试过不过、几道提交闸有没有拦下的问题。
确定性检查，不调 AI，**只提示、不拦合并**（项目没开「流水线必须成功」）。

为什么要有：x3-project 没开 GitLab CI，MR 上原有的 `compat-review` / `config-review`（AI 兼容审查）和 `atlas-paging` 都不编译、不跑测试；
本地 `.githooks` 又会被 Commits API 提交（gmr.py）和网页合并绕过。

## 查什么

按 MR 改到的路径挑选（映射在 `scripts/mr_quick_check_map.json`；`agent-entries` 的触发路径内置于脚本，map 里同名键可覆盖），没命中的不跑：

| 检查 | 什么时候跑 | 内容 |
|---|---|---|
| `server-build` | 改了服务端、链进服务端的共享代码（CSShared*/Protos/TFWCore Common…），或要跑的测试需要编译 | 受影响的 `*.Hotfix` 项目与测试工程一次 msbuild；服务端 RA 分析器和 `.editorconfig` 里 error 级规则随编译生效 |
| `test:<工程>` | 改到该测试工程编译或运行时读取的目录 | `dotnet test --no-build`，按 trx 判失败用例 |
| `dk-integrity` / `objpath-alive` / `proto-gen` | 同 pre-commit / pre-push 对应闸的触发路径 | 调用仓库现有脚本 |
| `link-path` / `removed-font` / `large-file` / `submodule` | 每个 MR | pre-commit 第 10/11/13/2 道闸的 range 版 |
| `agent-entries` | 改到 `.agents/skills/*/SKILL.md`（含 `.disabled`）、`.claude/skills/`、`.agents/manual-skills.md` 或 `.agents/scripts/manage_skill_entries.py` | pre-commit 第 18 道闸的 MR 版：对 MR head 树跑该提交自带的生成器 `--check`（薄入口 / 手动索引与真源一致性） |

**不查客户端 Unity 程序集编译**（调度机没有 Unity 工程缓存），status 描述里写明「未含客户端 Unity 编译」。
只改了 `VersionControl.cs` 的 `TABLE_DATA_VERSION`（导表机器人每次都改）不触发任何检查。

## 怎么读结果

| status | 描述开头 | 含义 |
|---|---|---|
| success | `快检通过：编译 N 项 / 测试 N 个 / 提交闸 N 道…` | 都过了；「目标分支已有 N 处，不计」是 base 上同样失败的存量 |
| success | `快检无可检项` | 改动不落在任何检查范围（纯美术、纯客户端 UI 等） |
| failed | `快检未通过：<检查> N 处` | 本 MR 引入了问题，MR 下有一条快检评论列明细（每个 MR 只保留一条，原地更新） |
| success | `闸未运行（不影响合并）：MR 快检：…` | 快检自己没跑成（NuGet 还原失败、超时等），不是你的问题；下一轮会重跑 |

**存量口径**：某项在 MR head 上失败时，回到 base（merge-base）重跑同一项。base 上也有的编译错误（按文件 + 错误码 + 消息比，不看行号）、
也失败的用例记为存量，不算本 MR 引入。base 自己编不过时，测试失败一律按本 MR 引入算（偏严）。

## 本地复跑

```bash
python3 scripts/mr_quick_check.py --base $(git merge-base origin/dev HEAD) --local HEAD            # 跑一遍，打印同一份报告
python3 scripts/mr_quick_check.py --base ... --local ... --plan-only                                 # 只看会跑哪些检查
```

需要 .NET 8 SDK、git-lfs。工作树默认建在仓库旁边的 `x3-quick-wt`（`--worktree` 或 `QUICK_CHECK_WORKTREE` 可改），
稀疏检出；每次换提交都清掉 `server/`、`qa/` 下的编译产物重新编译（持久工作树里的残留产物曾造成误报），
NuGet 包缓存和 git 对象保留。单个测试用例 90 秒无输出会被终止并记为该用例失败（`--blame-hang-timeout`），不拖垮整个快检。
退出码：0 通过 / 1 本 MR 引入问题 / 2 快检自身没跑完。

## 调度

Jenkins job `x3-mr-quick-check`（`scripts/Jenkinsfile.mr-quick-check`），节点 mac-mini（不用 mac-m4：它的 2 个执行器常被出包、回归占满；mac-mini 用 `~/.dotnet` 下的 .NET 8 SDK，git-lfs 由 brew 安装），每 2 分钟扫一次 open MR（目标 dev/master），
已有结论的 head 跳过。与兼容审查 job 分开 clone、分开 status 名，不排在 AI 审查后面、不抢仓库锁。

- **观察模式**（`OBSERVE=true`，上线首日）：照常跑，结论只写进 `x3-project/.git/quick-check-observe.jsonl`，不写 status、不发评论。
  核对没有误报后把参数改成 false。
- **安全**：快检会编译、运行 MR 里的代码。子进程环境去掉令牌 / 密钥类变量；快检自己的 git 调用禁用钩子
  （MR 里的 `EnsureGitHooks` 会把 `core.hooksPath` 设成 `.githooks`）；clone 里不存令牌。

## 改映射

新增测试工程、或测试改了 Link / 运行时读取的目录时，同步 `scripts/mr_quick_check_map.json` 的 `tests`；
工作树缺目录时（测试报「源文件未找到」）补 `sparse`。漏登记只会少跑、不会误报；`python3 scripts/test_mr_quick_check.py` 覆盖规划口径。
内置静态项（目前是 `agent-entries`）不在 map 里也有默认触发路径，map 写同名键会覆盖内置值。