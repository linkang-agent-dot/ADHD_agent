---
name: reference_x3_repo_lfs_and_pipeline_pitfalls
description: X3 两个仓的三个假信号——PNG 走 Git LFS、管道推送不移动本地指针、jolt_verify 连不上会回落报旧构建 SUCCESS
metadata: 
  node_type: memory
  type: reference
  originSessionId: 2ac8ecfe-bb65-4765-9146-bdcad771a93d
  modified: 2026-08-26T00:59:53.750Z
---

X3 提交/推送/导表这条链上有三个**会给出假信号**的地方，各自都让我下过错误结论。

## ① `x3-project` 的 PNG 走 **Git LFS** ⇒ 字节比对是假信号
`.gitattributes` 把 `*.png`（及 fbx/mp4/7z 等）纳入 LFS。后果：
- `git show <ref>:path.png` 返回的是**指针文本**，不是图 ⇒ `cmp` / PIL 打开都会"不同/失败"
- 判「本地这张图和远端是不是同一张」要**比 LFS oid**：
  ```
  ptr=$(git show origin/<br>:<path> | grep '^oid sha256:' | cut -d: -f2)
  loc=$(sha256sum <path> | cut -d' ' -f1)
  ```
- **禁止用 `update-index --cacheinfo` 提交 PNG**：那样会把原始字节塞进 git 库、绕过 LFS。
  必须用 `git add`（clean filter 才会跑）。脏工作区的做法 = 临时索引 + `git add`：
  ```
  export GIT_INDEX_FILE=<tmp>; git read-tree origin/dev_festival
  git add -- <只挑我的文件>; TREE=$(git write-tree)
  C=$(echo "$MSG" | git commit-tree $TREE -p $(git rev-parse origin/dev_festival))
  git push origin $C:refs/heads/dev_festival     # pre-push hook 会顺带上传 LFS 对象
  ```

## ② 管道推送**不移动本地分支指针** ⇒ 别拿本地 HEAD 当基准
连续几轮用上面那套推送后，本地 `HEAD` 会落后远端一大截（我遇到过落后 12 个提交）。
症状：明明推过的图在 `git status` 里显示成 `??` 未跟踪，让人误判"上次提交丢了"。
⇒ **判「某文件提交了没有」一律跟 `origin/<branch>` 比，不跟本地 HEAD 比**；
⇒ 新提交也必须 `-p $(git rev-parse origin/<branch>)`，基于本地 HEAD 会把中间那些提交整体回滚掉。
（`git rev-list --left-right --count origin/<br>...HEAD` 先看一眼差多少。）

## ③ `jolt_verify.py` 连不上 Jenkins 时会**回落报上一次构建的 SUCCESS 并 exit 0**
实际输出长这样：
```
登录失败: 连接服务端失败: ... 172.20.110.33:8901 ... timed out
[!] 未拿到新队列项（可能已有构建在跑）。查 lastBuild 状态...
    lastBuild #3033 building=False result=SUCCESS
[exited with code 0]
```
**那个 SUCCESS 是上一次构建，不是本次**。exit 0 也不代表触发了。
⇒ 看到"登录失败/连接服务端失败"就当**未触发**，别报成功。
⇒ 快速分辨是网络还是服务：`curl --connect-timeout 20 http://172.20.110.33:8901/api/login`
   对照 `curl https://git.tap4fun.com/`（GitLab 正常返回 302 ⇒ 网络通，是 Jolt 那侧的问题）。

### ✅ 判「本次导表到底跑了没」的正解：查 lastBuild 的 **branch 参数 + 时间戳**，不看 result（2026-09-01 补）
Jenkins 匿名**可读**，所以不用 jolt 也能自查。`result=SUCCESS` 完全不说明是你那次：
```bash
JOB="http://172.20.110.29:8080/job/X3%E5%AF%BC%E9%85%8D%E7%BD%AE"
for n in 3190 3189 3188; do curl -s "$JOB/$n/api/json" | python -c "
import sys,json,datetime; d=json.load(sys.stdin); br=''
for a in d.get('actions',[]):
    for q in (a.get('parameters') or []):
        if q.get('name')=='branch': br=q.get('value')
print(br, d.get('result'), datetime.datetime.fromtimestamp(d['timestamp']/1000))"; done
```
**判据 = 有一条 `branch==你的分支` 且时间戳晚于你的 push/合并时间**。本次就是靠它发现
`jolt_verify.py` 打的 #3190 是 **qa** 的（15:49:40），我要的 dev_festival 一次都没跑。

### ★ 合并触发导表**只对 qa 生效，dev_festival 不会自动跑**（2026-09-01 实证）
MR !500 合进 qa（15:49:25）→ 15 秒后 #3190 branch=qa 自动起来 SUCCESS；
MR !499 合进 dev_festival（15:49:11）→ **最近 6 个构建里没有一条 dev_festival**。
⇒ **合完 dev_festival 别以为导表会自己跑，必须显式触发**（qa 可以省）。

### ☠ jolt 挂了时想绕过它直连 Jenkins 触发 = 死路，别浪费时间（2026-09-01 实测）
匿名只有读权限：`POST buildWithParameters` 裸打 403「No valid crumb」；
按规矩取 `crumbIssuer/api/json` 带 `Jenkins-Crumb` + cookie 再打，**仍然 403 跳 `/login`**。
⇒ 触发凭据只在 jolt 里，jolt 死了就只能**网页登录手动点**，或等服务起。
**顺带修正上面那条判法**：本次 `ping 172.20.110.33` 通（2ms）但 **8901/8080 端口全拒连**
⇒ 更准的判据是 **ping 通 + 端口拒连 = 服务死**（不是网络/VPN 问题），别去折腾网络。


相关：[[reference_x3_gdconfig_truth]] · [[workflow_x3_auto_jolt_export]] · [[reference_x3_project_repo]] · [[feedback_surface_problems_not_thrash]]

## 假信号④：`git show <ref>:<file> | grep` 对 LFS 文件永远 0（2026-08-26）

`.bytes`（配置产物）、`.png` 等走 LFS 的文件，**远端存的是指针文本**（`version https://git-lfs.github.com/spec/v1` 开头）。
`git show origin/dev:...bytes | grep "<新DK>"` 必得 0 —— 这**不是**「远端没这版」，是你 grep 到了指针。
本地工作树里的同名文件是**真内容**（protobuf 明文串可命中），所以「本地 grep 有效 + 远端 grep 无效」会让人得出完全相反的结论。
**正解**：远端判存在性用 `git log <ref> -1 -- <file>`（看最后改它的 commit）或 `git lfs pull` 后再 grep；
判指针 vs 内容用 `git show <ref>:<file> | head -c 60 | xxd`。
细节与最小补齐配方见 [[reference_x3_local_server_truth]] 三节。

---

## ☠☠ plumbing 推送在 **worktree** 里会推成「删除远端分支」（2026-08-27 真删过一次）

### 出事经过
在 `C:\x3\gdconfig-anniversary-20260824`（这是个 **git worktree**）里跑惯用的最小提交姿势：

```bash
export GIT_INDEX_FILE="$PWD/.git/tmp-index-xxx"     # ← 这行是雷
git read-tree origin/dev_festival
git add tsv/Reward__Reward.tsv
TREE=$(git write-tree)
SHA=$(git commit-tree "$TREE" -p origin/dev_festival -m "...")
git push origin "$SHA:refs/heads/dev_festival"
```

worktree 的 `.git` 是**文件**不是目录（内容 `gitdir: C:/X3/gdconfig/.git/worktrees/<name>`），
所以 `$PWD/.git/tmp-index-xxx` 这个路径的父目录不存在 ⇒
`read-tree` / `add` / `write-tree` 全部 `fatal: Unable to create ...lock`，
`TREE` 和 `SHA` **都是空串**。而下一行就变成：

```
git push origin ":refs/heads/dev_festival"     # 空冒号左侧 = 删除远端引用
```

远端返回 `- [deleted] dev_festival` —— **分支被真删了**。
（本次两个提交都还在本地，`git push origin 944235bd:refs/heads/dev_festival` 秒恢复，零丢失。）

### 三条防线（一条都别省）
1. **index 路径用真实 gitdir**：`GD=$(git rev-parse --absolute-git-dir)`，
   `export GIT_INDEX_FILE="$GD/tmp-index-xxx"`。**永远不要写 `$PWD/.git/...`**。
2. **每步都断言非空 + 树必须真变**：
   ```bash
   [ -n "$TREE" ] || { echo "TREE 为空,停"; exit 1; }
   [ "$TREE" != "$(git rev-parse origin/<br>^{tree})" ] || { echo "树没变,停"; exit 1; }
   [ -n "$SHA" ]  || { echo "SHA 为空,停"; exit 1; }
   ```
3. **push 的 refspec 左侧写成变量前先确认它非空**。`git push origin "$X:refs/heads/y"`
   在 `$X` 为空时**不是报错，是删除**——这是 git 的设计，不是 bug。

### 顺带：这仓 push 会超时
`git push` 到 `git.tap4fun.com` 单次可能跑满 10 分钟被 kill，**但提交对象已在本地**。
☠ **别给这仓的 push 套 timeout**（2026-09-15 又踩）——`timeout 280 git push` 会在传到一半时
把它 SIGTERM 掉（exit=143），看着像失败、实际只是被自己掐断，远端分支半个都没上去，白等 5 分钟。
实测一次 push 3-10 分钟是常态。**正确姿势＝`run_in_background` 丢后台、不设任何超时**，
判成败只认 `git ls-remote --heads origin <分支>` 有没有出现，别看命令退出码。

超时后不要重跑整条 plumbing 链（会重算 SHA），直接 `git push origin <已知SHA>:refs/heads/<br>`，
并用 `git ls-remote origin refs/heads/<br>` 跟目标 SHA 比对判成败（别看本地 HEAD，
plumbing 推送不移动本地指针）。长推送直接丢后台跑。

## 第四个假信号：`git push` 报成功 ≠ 那个提交还在远端（2026-08-27 实证）

`git push` 打印 `944235bd..44ef2338 dev_festival -> dev_festival` 之后，**别人（甚至自己另一个窗口）
一次 force-push 就能把它从分支上抹掉**，而你本地毫无感知——remote-tracking ref 还停在旧值，
`git log` 看着一切正常。本次实测：11:31 推上的 i18n 提交，13:16 再看时远端已不含它，
覆盖它的提交还是同一个账号（自己另一条会话）推的。

**判据（和本文前三条同源）：判「我的改动还在不在」，永远拿内容跟 `origin/<branch>` 比，别信 push 输出、别跟本地 HEAD 比。**

```bash
git fetch origin <br> --quiet
git merge-base --is-ancestor <我的提交> origin/<br> && echo 在 || echo "❌ 被冲掉了"
git show origin/<br>:<文件> | grep -c '<我改的特征串>'      # 内容级复核，最可靠
```

发现被冲掉：**别 force-push 抢回去**（会把对方的也冲掉）——重新在当前远端 tip 上落一次，
commit message 里写明「本提交是重新落地，原 XXX 被 force-push 冲掉」。


## jolt 挂了怎么办：本地 ExportTable.py 兜底（2026-09-01 实证）

`jolt_verify.py` 报 `连接服务端失败: 172.20.110.33:8901 ... connect timeout` = **jolt 中间层挂了，导表根本没触发**
（它接着会去查 lastBuild，那是别人的构建，别当成自己的结果——就是本文记的「假绿」）。

**Jenkins 本体（172.20.110.29:8080）和 jolt 是两个东西，jolt 挂了 Jenkins 通常还活着**，直接查：
```bash
curl -s "http://172.20.110.29:8080/job/X3%E5%AF%BC%E9%85%8D%E7%BD%AE/api/json?tree=builds%5Bnumber,result,building,timestamp%5D%7B0,8%7D"
```
有没有**晚于你 push 时间**的 build，没有就是没触发。

**兜底验证 = 本地跑一遍导表**（校验逻辑与 Jenkins 同源，纯 Python）：
```bash
cd <worktree>/Tools/table_exporter && python ExportTable.py
```
成功签名 = 尾部 `protoc 编译成功` + `generate localization bytes success` + `MD5 values generated`，且全程零 Exception。
外键 / depend_checks / PostProcessData 的 ActvType 硬校验都能在这里复现。

⚠️ 本地通过 ≠ 可以跳过 Jenkins：**合入目标分支后仍要补跑一次导表**，产物 bytes 是 Jenkins 出的。

## jolt 挂了照样能验导表：直查 Jenkins API + 比时间戳（2026-09-01 实操，jolt 8901 全天不通）

`jolt_verify.py` 触发失败时会**回落打印 `lastBuild`**，那是**别人的构建**——同一天误报过两次
（`#3191 SUCCESS` 被当成本次证据）。正确的绕行：

```bash
python - <<'EOF'
import json, urllib.request, datetime
u=("http://172.20.110.29:8080/job/X3%E5%AF%BC%E9%85%8D%E7%BD%AE/api/json"
   "?tree=builds[number,result,building,timestamp,actions[parameters[name,value]]]{0,14}")
for b in json.load(urllib.request.urlopen(u,timeout=40))["builds"]:
    P={p["name"]:p["value"] for a in (b.get("actions") or []) for p in (a or {}).get("parameters") or []}
    ts=datetime.datetime.fromtimestamp(b["timestamp"]/1000).strftime("%m-%d %H:%M:%S")
    print(b["number"], ts, b["result"], P.get("branch"))
EOF
```

**判据**：存在一条 `params.branch == <目标分支>` 且**构建时间晚于你的 push / 合入时间**的 build，
它的 result 才是你这笔的证据（构建取的是 build 启动时刻的分支 tip）。

☠ **取参数名要精确取 `branch`**，别用「名字里含 branch 就要」——参数里还有一个 `code_branch`，
多数构建为空，会把 `branch` 的值覆盖成空串，看起来像「所有构建都没有分支参数」（我第一次就这么误判了）。

配套：合入后源分支被 `remove_source_branch` 自动删除 ⇒ worktree 的 `git status -sb` 显示 `[gone]`，
这是**已合并**的信号，不是「没推上去」。判「提交了没」要跟 origin 的**目标分支**比内容，别看本地 tracking 状态。

### ☠ 判 `ExportTable.py` 到底过没过：别只 `tail`（2026-09-02）

`ExportTable.py` 尾部会刷一大堆逐表 INFO 日志，**`tail -3` 经常拿到的是某张无关表的转换日志**，
看不到成功签名就容易误判（我当天就差点把一次未确认的运行当成通过报出去）。

**验收三件套，缺一不算过**：
```bash
python ExportTable.py > /tmp/exp.log 2>&1; echo "exit=$?"     # ① exit 必须 0
grep -icE "exception|traceback|error" /tmp/exp.log            # ② 必须 0
grep -cE "protoc|localization bytes success|MD5 values generated" /tmp/exp.log   # ③ 必须 3
```
输出重定向到文件再 grep，别直接看 stdout —— Windows 控制台是 GBK，中文成品报错会变乱码看不清。

## ☠ 第四个假信号：`git push` 客户端卡死 ≠ 没推上去（2026-09-07 gdconfig 实证）

`git push origin HEAD:dev_festival` 走 HTTPS 时，`git-remote-https` 进程 **0 CPU 挂住 18 分钟不返回**，
同时 `git ls-remote` 秒回（网络是好的）⇒ 看着像「网络挂了、没推上」。
我掐掉重推、又换 SSH URL 重推（也超时 300s），第三次带 `--progress` 跑完，
输出是 **`Everything up-to-date`**，而 `git ls-remote origin dev_festival` 已经是我的最新提交
⇒ **前面那几次里已经有一次真的推成功了，只是客户端没收到收尾响应**。

**判据（唯一可信的）**：`git ls-remote origin <分支>` 的 sha 跟本地 `git rev-parse HEAD` 比 ——
**别看 push 命令有没有退出、有没有打「Writing objects」**。
（同本文「判提交了没跟 origin 比」那条，这里是它在 push 侧的版本。）

**处置顺序**：卡住先 `ls-remote` 对一次 sha；
- 已等于本地 HEAD → **已推上，别再推**（重推只会多跑一遍 pre-push 审计）；
- 不等于 → 掐掉重推，**别加 `--no-verify`**（会跳掉 gdconfig 的 pre-push 双向丢行 + i18n 审计，
  那是这仓最后一道自动闸）。
⚠️ 重推是幂等的（第二次会报 Everything up-to-date），所以「怕重复推坏」不是理由；真正的成本是审计重跑的几分钟。

**补（2026-09-07 同日）**：gdconfig 的 **HTTPS push 当天全程不可用**（连挂 4 次，`git-remote-https` 0 CPU 卡 18~25 分钟），
而**同一时刻 SSH 正常**（x3-project 走 SSH 秒推）。绕法＝显式给 SSH URL，不用改 remote 配置：
`git push git@git.tap4fun.com:x3/gdconfig.git HEAD:<分支>`。
⚠️ 每次重推都会重跑一遍 pre-push 审计（这仓的钩子要几分钟），所以别连点重试；
先 `git ls-remote` 对 sha，确认真没上去再重推。

### ☠ 判「导表过没过」：阈值必须取 MR 的 `merged_at`，别手填时间（2026-09-08 差点误报）
jolt 报「已加入队列排队」但**等不到 build 号**是常态（队列项不保证成活）⇒ 必须直查 Jenkins API 复核。
复核时要挑出「**晚于本次合并/推送**」的那个 build，我手填了个时间戳阈值，填早了，
于是匹配到**合并前**的旧 build `#3345 SUCCESS`，脚本欢天喜地报"构建完成"——**假绿**。

✅ 正确姿势：阈值取 GitLab MR 的 `merged_at`（或 push 时刻），别拍脑袋填：
```bash
MT=$(curl -s ".../merge_requests/<iid>" -H "PRIVATE-TOKEN: $TOKEN" | python -c "import sys,json;print(json.load(sys.stdin)['merged_at'])")
# 再拉 job/.../api/json?tree=builds[number,result,building,timestamp,actions[parameters[name,value]]]
# 只认 branch==<目标分支> 且 timestamp > merged_at 的 build
```
⚠️ jolt_verify.py 的 `force` 参数会被 jolt 拒（`忽略无效参数: force (格式应为 key=value)`）——
120 秒内重触发实际是靠「已有构建在跑就排队」兜底，别以为 force 生效了。

## 第四个假信号：`ExportTable.py` 在**仓根**跑 = exit 0 的假绿灯（2026-09-08 实证）

「jolt 挂了用本地 `ExportTable.py` 兜底」这条**兜底本身也会假绿灯**：
脚本 `__main__` 写死 `export_tables(r'../../temp_dev', r'../../tsv', [])`，
**路径相对 cwd 不相对脚本**。在仓根（`C:\x3\gdconfig`）跑 → 解析成 `C:\tsv` → 
`INFO: 源文件夹不存在，退出` 然后 **exit 0**，看 exit code 会当成"导表通过"。

✅ 必须 `cd <repo>\Tools\table_exporter` 再 `python ExportTable.py`。
✅ 判过没过看四样，缺一不可：
   1. `InputPath:` 那行指向**你这个 worktree 的 tsv**（不是 `C:\tsv`）
   2. exit 0
   3. 零 `Exception` / `Traceback` / `ERROR`
   4. 三个尾部签名：`protoc 编译成功` / `generate localization bytes success` / `MD5 values generated`
   真跑一次日志约 **5900 行**；只有 3~5 行就是没跑（本案第一次只有 3 行）。

## 第五个假信号：`&&` 链被「无改动的 git commit」截断 ⇒ 导表压根没跑（2026-09-08 亲踩）

`git add -A && git commit -q -m ... && cd Tools/table_exporter && python ExportTable.py > log`
——当 commit **没有任何改动**时（本案：合并结果恰好已等于目标内容）`git commit` 返回**非零**，
`&&` 链在这里断掉，**导表和日志都没产生**，而我已经按"跑过了"往下走并把分支推了上去。

判别信号：**日志文件根本不存在**（不是内容不对）。
✅ 姿势：导表这一步**不要挂在 commit 后面的 `&&` 链里**，单独一条命令跑；
或者用 `git commit ... || true` 让链继续。收工前对着日志确认四要素（见上一节）。

### 附：qa 并发直推的安全边界（2026-09-08 实证，不用怕覆盖）

节日期 qa 一天被推很多次，「本地合好→推 qa」经常撞上别人先推。**落后的那次会被服务端 ref lock 直接拒**：
`remote: error: cannot lock ref 'refs/heads/qa': is at <新> but expected <旧>` ⇒ `! [remote rejected]`。
所以**排队中的旧推送不会把新内容盖掉**，看到这条报错是安全网生效，不是事故；重新 `fetch + merge + 审计 + 推` 即可。
⚠️ 但也因此：qa 变动快时**别把三分钟的全量 ExportTable 塞在 merge 和 push 之间**必然输掉竞速。
折中＝内容本身已全量导表验过、这次 merge 只带进别人已验过的提交时，跑**秒级定向审计**
（i18n 逻辑行 +N/-0、Reward 组连续性、行 id 唯一、`x3_ref_integrity_check --table X --ids`）后立刻推，
再用 jolt 那次构建做最终门禁。

## ☠ 补第一个假信号：**走 LFS 的不只 PNG，`ProtoGen/*.bytes` 也走**（2026-09-08 实证）

`git show <branch>:client/Assets/Res/Config/ProtoGen/Item.bytes | grep "DK_xxx"` → **恒 0 命中**，
不是因为内容没进去，而是 `git show` 给的是 **131 字节的 LFS 指针文本**：
```
version https://git-lfs.github.com/spec/v1
oid sha256:69b09e19d3dd82f79b38edb58572d2197d02e76d2e83886f4f517adf3bb1abb0
size 169777
```
⇒ **「size 才一百多字节」就是指针的特征**，看到就别再往「配置没生效 / 导表没跑」上想。

**正确核法（两条都行）**：
```bash
# ① 比 sha256：指针里的 oid vs 已 checkout 出来的实文件
git show <branch>:<path> | grep oid          # oid sha256:xxx
sha256sum <worktree>/<path>                  # 相等 = 分支上的内容就是你手里这份
# ② 直接在有 smudge 的 worktree 里查内容
python -c "print(b'DK_xxx' in open(r'<worktree>/<path>','rb').read())"
```
本次实测：`Item.bytes 69b09e19…` / `HeroClubInteract.bytes 45002d79…` 指针与实文件一致，
实文件里能查到新 DK 和两处 `4000`（varint `a0 1f`）—— 这才算验过。

## ☠ 假信号之四：`ProtoGen/*.bytes` 也走 LFS，`git show` 拿到的是指针不是内容（2026-09-09 实证）
不只是 PNG——`client/Assets/Res/Config/ProtoGen/*.bytes`（导表产物）在远端同样是 LFS 对象。
- `git cat-file -s origin/dev_festival:client/.../ActvGroupSchedule.bytes` 返回 **129**，
  而真实内容是 **1541 字节** ⇒ 129 是那行 `version https://git-lfs.github.com/spec/v1 ...` 指针文本的长度。
- **危险点**：把它直接重定向成文件拷进本地服/客户端，**不报任何错**，服务端读到一坨文本、配置静默不生效。
- **正确取法**：`git cat-file -p <ref>:<path> | git lfs smudge > out.bytes`
- **自证拿对没拿对**：算内容 md5，对同分支 `client/Assets/Res/Config/ProtoGen/AllTableDataMd5.txt` 里
  `<表>.bytes : <md5>` 那行，一致才算权威产物。已固化进 `KB\方法论\tools\x3_local_cfg_sync.py`（强制校验，不一致就中止）。
- 判据速记：**文件大小 ~128-130 字节且开头是 `version https://git-lfs`** = 指针，不是内容。

## 2026-09-15 反向假信号：`jolt_verify.py` 报「bytes 可能没进 client 仓」也可能是误报（2026-09-15）

构建 **SUCCESS**，但工具打：
```
🔴 构建 SUCCESS 但 console 里**没找到 `<sha>..<sha> HEAD ->` 推送行** —— bytes 可能没进 client 仓。
```
本次实际**已经进了**：client 仓 `origin/dev` 上 `d36dd4dacfe`（c6robot，导表结束后 ~0 分钟）
就是该次产物，commit message 里能看到本次合并带进去的每条提交名。
⇒ 工具是按 console 里的推送行文本匹配的，格式不符就报警，**不等于没推**。

**核实方法（别只看工具结论）**：
```bash
git -C C:/x3-project fetch origin <code_branch> --quiet
git -C C:/x3-project log origin/<code_branch> -3 --date=format:"%m-%d %H:%M"     --format="%h %ad %an%n  %s" -- client/Assets/Res/Config/ProtoGen
```
判据 = **最新一条的时间落在本次构建结束前后**，且 message 含本次的提交名。
（前三个假信号——LFS 指针 / jolt 回落假 SUCCESS / 判提交要跟 origin 比——见上文）

## ☠ 第四个假信号：合并把 LFS 文件提成「指针的指针」（2026-09-17 实证，dev_festival 8d0db228eb9）
- 症状：`git status` 干净、`git lfs ls-files` 显示 `*`（对象在），但工作区 `*.bytes` 只有 270 字节、开头 `version https://git-lfs`；`git lfs checkout`/`git lfs pull` 都不动它；服务端起服 `LocalizationInnerDictMessage.GetValueOrDefault … ArgumentNullException('dictionary')`、`Server Start Failed`。
- 根因：同事解决 bytes 冲突时把指针文本当内容提交，HEAD 里的 LFS 指针 `size 270`——指向的"对象"本身就是一段指针文本。判据一行：`git cat-file -p HEAD:<file> | grep size` 是 270 而不是几 MB。
- 修法：`git log --format=%h -- <file>` 往回找第一个 `size` >1000 的提交，`git checkout <那个提交> -- <19 个文件>`（会正常 smudge），单独一笔 commit 推回；再重跑一次导表把之后的配置补回来。别手工 `git lfs smudge`（同样吐 270）。
- 顺手：本地服同步 bytes 前先 `grep -l '^version https://git-lfs' ProtoGen/*.bytes ProtoGen/i18n/*.bytes`，命中就别拷，否则把坏文件带进服务端。

## ☠ 第四个假信号：合并把 LFS **指针当内容提交**（2026-09-17 挖孔实证）
同事解 bytes 冲突时把 19 个 `ProtoGen/*.bytes` 的**指针文本本身**作为文件内容提交（8d0db228eb9），
远端再套一层指针 ⇒ `git lfs` 拉下来的"文件"就是 `version https://git-lfs...` 几行字（指针里 `size 270`）。
症状：本地服起服 `ArgumentNullException('dictionary')`（LocalizationMgr 读不到文案表），Unity 配置读空。
**检测**：`grep -l '^version https://git-lfs' Assets/Res/Config/ProtoGen/*.bytes Assets/Res/Config/ProtoGen/i18n/*.bytes`（正常应为 0 个）。
**修法**：找最近一个指针 `size` >1000 的提交（`git show <c>:<path> | head -3`），`git checkout <c> -- <19 个文件>` 提交推回（7ed4857b32f）。
**铁律**：同步 bytes 到本地服前先跑上面的 grep；pull 后 HEAD 变了也跑。

## 2026-10-22 Reward 整组改号：本地 tsv3way「col0 漂移配对」会把改号还原
- 把 92508 整组从 16166224-226 改号到 16166235-238 后，本地 `git merge-tree`（带 tsv3way）打印「col0 漂移配对: 还原 3 行」，结果变成 16166235 + 16166224-226（组内不连续）。plain `git merge-file` 合得正确。
- GitLab 服务端没有这个驱动，同一张表两边都改过（哪怕行不相邻）就报 cannot_be_merged。处置＝在最新目标 tip 上重建分支（目标侧这张表没有新改动 → can_be_merged），不要依赖本地 driver 合改号的提交（!4235→!4241 实证）。

## 2026-11-12 新增资源进不进包：先查 BundleConfig，编辑器本地资源模式掩盖问题
- `client/Assets/TFWConfig/BuildConfig/BundleConfig.asset`：`Res/Video/HeroClubVideo` 规则只收 `*.mp4;*.mov;*.webm` 且 **`subdirs: 0`（不递归）**，`HeroClubPuzzleVideo` 同；`DownloadVideo` 才递归。⇒ 俱乐部视频必须平铺在根目录，放子目录 / 放 json 音频都不进包。
- `Res/Audio` 没有按文件夹打包的规则 ⇒ 运行时**按裸路径加载、无 DK / prefab 引用**的资源，标准做法＝登记进 `client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/Tools/Tools.cs` 的 `PathLoadedAssetFolders`（整目录）/ `PathLoadedAssetFiles`（单文件）表——HeroClubVideo、俱乐部图、海妖遮罩、聊天背景视频都这么进包。登记后由既有规则按类型分包：VideoClip→CollectVideos、Texture2D→UI 散图、AudioClip→CollectAudios；☠ **TextAsset（json）没有通用规则，只登记不接住会让 `Context.End` 抛 `Unbundled assets` 整包失败**，要另写收集器（范例 `AssetBundleCollect.HeroClubQte.cs`，照 CollectAudios 调 `CollectPerFileAuxiliaryAssets`）。驻包 / 按需下载由 `TFWConfig/BuildConfig/BundleMarkConfig.asset` 的文件夹 GUID 标记决定（markType 1 = DOWNLOAD，keys / values 两段按下标配对）。改这些都是打包代码，需打包负责人 akedia 过目。
- 编辑器 LocalAsset 模式下任何路径都能读到 ⇒ **实机 Editor 能播 ≠ 出包能播**；新增资源目录前先查这两个配置。俱乐部 QTE 案据此把时间轴与音频放到 `Res/Audio/HeroClubQte/<皮肤>/`、成片平铺 `HeroClubVideo/`。
- ☠ 2026-11-12 编辑器里 `ResourceMgr.Exists(path)` 在 LocalAsset 模式下**不只看 File.Exists**，还过 `EditorBuildConfigValidator.IsAssetInBuildConfig`（规则来自持久化的 `BundleConfig.asset`，开关在菜单 Framework/Bundle/BuildConfigValidator），不在里面就返回 False 并打 `[BuildConfigValidator] ... 手机端无法加载`。新在 `PathLoadedAssetFolders` 登记的目录要等下次真收集打包写回 BundleConfig 后才过 ⇒ 按路径加载的新功能在编辑器里会表现为「文件在却判不存在 → 走回退」。临时验证只往校验器内存缓存 `s_Cache[path]=true`（反射，退 Play 失效），别关校验开关（EditorPrefs 持久）；进包是否生效以真打包为准。「生成进包资源全量缓存」菜单走 BundleBuilder 读现有配置，验证不了新收集代码。
