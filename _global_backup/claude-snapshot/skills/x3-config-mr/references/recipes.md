# x3-config-mr 配方

所有 git 命令都在 `C:\x3-project` 根（或从它建出的 worktree）里跑，**不要**在 `C:\x3-project\gdconfig` 里跑（那是老仓嵌套 checkout）。
来源 memory：`reference_x3_gdconfig_truth.md`「sparse worktree」节、`workflow_x3_protected_branch_mr.md` 首节与「磁盘满」节、
`reference_x3_repo_lfs_and_pipeline_pitfalls.md`「plumbing 推送在 worktree」、`reference_x3_project_repo.md`「GitLab API 访问」。

## §1 sparse worktree（只改 tsv，约 600MB，秒级）

```bash
cd /c/x3-project
git fetch origin <目标分支>
git worktree add --no-checkout -b feature/<名>-<目标>-<日期> C:/x3p-wt-<短名> origin/<目标分支>   # 大仓建 worktree 放后台跑
cd C:/x3p-wt-<短名>
git sparse-checkout init --cone
git sparse-checkout set .githooks gdconfig/tsv gdconfig/Tools gdconfig/data scripts   # scripts 缺=pre-commit 静默中止commit(10-08)； 导表三目录缺一不可；.githooks 缺了 pre-commit/pre-push 静默不跑(10-08 实证)
git checkout
git remote -v | head -1        # 必须 x3/x3-project；出现 x3/gdconfig = 建错仓，停
```
- commit 前 `git add <指定 tsv>` + `git diff --cached --numstat`；`.githooks/*` 显示被改是 sparse 副作用，别 add（要清就 `git checkout -- .githooks`）。
- 盘满 `No space left on device` 会留半成品：`git worktree prune` + `git branch -D <分支>`；之后改走 §2。
- 用完的 worktree 按 CLAUDE.md「删文件前列清单」给用户确认后 `git worktree remove --force <dir>`。

## §2 plumbing 造提交（零工作区、零落盘；也用于「重做 MR」的 blob 复制）

```bash
cd /c/x3-project
git fetch origin <目标>
GD=$(git rev-parse --absolute-git-dir)                 # ☠ 别写 $PWD/.git/...，worktree 里会得空 SHA
export GIT_INDEX_FILE="$GD/tmp-index-mr"; rm -f "$GIT_INDEX_FILE"
git read-tree origin/<目标>
# 方式 a：整文件换成已验证的新内容（Bash 保字节，别用 PS 重定向）
blob=$(git hash-object -w <本地改好的文件>)
# 方式 b：从另一分支原样取 blob（前提：该文件净差只有你的改动）
# blob=$(git rev-parse <旧分支或源分支>:gdconfig/tsv/<表>.tsv)
git update-index --cacheinfo 100644,$blob,gdconfig/tsv/<表>.tsv      # 新增文件加 --add
TREE=$(git write-tree);                    [ -n "$TREE" ] || { echo TREE空; exit 1; }
[ "$TREE" != "$(git rev-parse origin/<目标>^{tree})" ] || { echo 树没变; exit 1; }
SHA=$(git commit-tree $TREE -p origin/<目标> -m "X3NEW-<描述>");   [ -n "$SHA" ] || { echo SHA空; exit 1; }
unset GIT_INDEX_FILE
git diff --stat origin/<目标> $SHA         # 只含你的表
git push origin $SHA:refs/heads/feature/<名>    # $SHA 为空时这行 = 删远端分支，上面断言不能省
```
- commit-tree 绕过 commit-msg/pre-commit，message 自己守 `X3NEW-`/`X3-<单号>`。
- PNG/`.bytes` 等 LFS 文件**别用 hash-object**（会把原始字节塞进库），配置 MR 本来也不该带它们。
- 推完 `git status --porcelain | wc -l` 与 `git branch --show-current` 应与开工前一致（证明没碰工作区）。
- 纯 API 替代：`x3_config_api_commit.py` 的 `commit_actions(branch, actions, message, start_branch=...)`；内容用 `io.open(p, encoding='utf-8', newline='')` 读以保行尾，提交后 `GET /repository/commits/<sha>/diff` 回核。

## §3 MR 500 时查状态（GraphQL）+ 发 note

GitLab 12.10；REST 单条 GET 500 时用 GraphQL（无 `conflicts`/`author` 字段）。2026-09-23 对 !2699 实测可用：

```python
import os, json, urllib.request
TOK = os.environ['GITLAB_TAP4FUN_TOKEN']
def gql(q):
    r = urllib.request.Request('https://git.tap4fun.com/api/graphql', method='POST',
        data=json.dumps({'query': q}).encode('utf-8'),
        headers={'PRIVATE-TOKEN': TOK, 'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(r, timeout=30))
print(gql('{ project(fullPath:"x3/x3-project"){ mergeRequest(iid:"<N>"){ state sourceBranch targetBranch mergeStatus updatedAt notes(last:8){nodes{body system createdAt}} } } }'))
```
- 「被关过没有」看 notes 里 `system=True` 的 closed/reopened；审查结论看最新一条非 system note。
- 发 note（留关闭说明）：`POST /api/v4/projects/2859/merge_requests/<N>/notes`，body 用 `json.dumps({'body': text}).encode('utf-8')` + `Content-Type: application/json`。PowerShell `Invoke-RestMethod -Body @{}` 发 PUT 会报参数缺失，别用。

## §4 i18n key 集合比（替代暂时读不了真源的 x3_i18n_key_diff.py）

```python
import subprocess
P = 'gdconfig/tsv/i18n/Text__Text.tsv'
def keys(rev):
    t = subprocess.run(['git', '-C', r'C:\x3-project', 'show', f'{rev}:{P}'], capture_output=True).stdout.decode('utf-8', 'replace')
    s = set()
    for ln in t.splitlines():
        k = ln.split('\t')[0].strip()
        if k.startswith(('TXT_', 'Text_', 'LC_', 'lc_')):
            s.update(p.strip() for p in k.split('|') if p.strip())   # 首列可能 | 打包多 key
    return s
src_new = keys('<源head>') - keys('<源base>')          # 本次新增的 key
print('目标缺:', sorted(src_new - keys('<目标分支tip或新提交>'))[:50])   # 应为空
```
- 行数 diff 上万 ≠ 丢 key（行序重排是常态），只认 key 集合差。

## 卡死/落后很多的旧 MR 要「合」之前：先判内容是否已在目标分支（2026-11-11 !5172 实例）
- 旧 MR 可能已被别的提交顺带带进目标分支（!5172 纪念卡满级修复随老虎机 R6 基座 f28549cb5ef 进了 df）。重做前先：`git diff <MR源分支> origin/<目标> -- <MR改动的每个文件>` 代码 0 行差 + tsv 按 key 比行一致 ⇒ **不重做，MR 留说明（哪个提交带进的）后关闭**，回报用户「已在目标分支、未另合」。
