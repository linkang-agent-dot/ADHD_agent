# 环境配置与前置

> 所属 skill：`server/x3-svr-hotfix`，主文件见 `../SKILL.md`。
> 何时读本文件：每次开跑 Step 0 之前，或补 `.env`/认网关/Loki/工具链时。
> 门禁唯一真相源是 `hotfix_cli.py state --env <env>` 的输出，本文只讲操作，不复述门禁判定细节。

## 环境配置(每次开跑前 agent 必先自检)

skill 所有凭据/配置统一走**仓库根 `.env`**(与本仓库其他 skill 一致,由 `init.py` 生成/维护,已 gitignore)。`.env` 与 `.x3_hotfix_state.json` 均按脚本 `__file__` 向上锚定到 agent_skill 仓库根,与 cwd / x3-project worktree 无关——所有 worktree 共享同一份(换 worktree 可接着跑);state 按 env 分 key,但整个文件的读改写没有进程锁(`state_put` 读全文件 → 改一个键 → 写全文件),**不同 env 并行写也会互相覆盖**(原子替换不会读到半截,但后写的盖掉先写的),**同一工程同时只跑一个会写状态的热更进程**。agent 每次接到热更请求,**Step 0 之前**必须先跑:

```bash
python <skill目录>/scripts/hotfix_cli.py check-env --env <目标环境>   # dev/beta/gold
```

- **exit 0 / `result: PASS`**:环境齐备,进 Step 0。
- **exit 2 / [missing]**:脚本会打印缺哪几个 env 变量 + 每个的获取方式(浏览器 URL、F12 Console 命令)。此时 **agent 用 AskUserQuestion 让用户提供缺失值**(建议 multiSelect + 分别问 token/clientId,secret 值提示用户可脱敏粘贴),拿到值后 **append 到仓库根 `.env`**(不覆盖已有行),然后重新 check-env 复验直到 PASS,才继续。
- **exit 0 但 `result: DEGRADED(...)`(降级模式)**:判读必须 grep `^result: DEGRADED` / `^result: PASS`,**禁止只 grep `PASS`**(DEGRADED 行内不再含 PASS 子串,但旧习惯仍会误判)。同样**必须在 Step 0 处理,不得默认跳过**(2026-09-18 翻车:check-env 报两个 warn,agent 回"环境 PASS"直接往下,到 Step 2 才发现 oops-recap/task-log 全断)。**按 key 分项处理,不要打包成一个"补/缺席"二选一**:
  - 【可补】`X3_KADMIN_WEB_TOKEN` / `X3_OOPS_COOKIE`(F12 可补):用 AskUserQuestion 问补还是缺席。问法:①补(kadmin token 直接跑 `refresh-kadmin-token`,见下文「kadmin token 自动续期」;oops cookie 告诉用户开哪个页面、F12 拿哪两个值,拿到 append 到 `.env`;之后重跑 check-env)。⚠ `X3_OOPS_COOKIE` 已设但报「本机连不上」时是网络问题不是 cookie 问题,重取 cookie 无用:**先按 troubleshooting #47 手工复核并重跑 check-env,确实连不通才进本条问补还是缺席**(缺席 ack 只对本轮 plan 生效,但会豁免本轮全服门禁的 `recap_ok_ts`,一次网络抖动不值得丢掉铁律 7 的兜底)②缺席继续(明确代偿:oops-recap 缺席→跨主机一致性只剩 gold 强制 md5+verify-all 覆盖率;task-log 缺席→Step 3 路径 A 不可用,只能走 B/C,且钉钉通知不可靠不能当独立源**;接受"Step 1 的 md5→commit 对齐走不通、`C_prev` 可能长期 UNKNOWN、大范围结构变更阻断结论下不了,只能走小口径核单号"**)。
  - 【仅告知】`wss`(本机 curl 未编译 WebSocket):**告知用户两条路:① 装 `winget install --id cURL.cURL --exact --scope user` 后重跑 check-env(装完即消失);② 本轮走 B/C + `references/task-log-browser.md`。不要用 AskUserQuestion 问"补不补"**(有意为之:装软件是改用户机器,由用户自己决定,agent 不代装;且缺 wss 只影响 Step 3 路径 A,B/C 照常可用,不值得阻断 Step 0)。不要因为 wss 缺席而连带对 oops 也选缺席。
   - 用户选缺席继续才往下,且以 `--degraded-ack <缺席key,逗号分隔>` 记进 `plan`(例 `--degraded-ack X3_OOPS_COOKIE,wss`;大小写不限,`X3_` 前缀可省,未知 key 直接 die),`state` 可见,并在最终汇报 `铁律 7 缺席` 一节复述。**全服 reload 门禁会核对本机缺席项是否被 `plan.degraded_ack` 覆盖,未覆盖直接拒绝**(须 `--force` 越过);试水/释放仍靠流程自觉。注意:ack 覆盖判定的"本机缺席"指**跑全服门禁的这台机器当前 env**,state 跨机拷贝或中途增删凭据会改变门禁结论,属预期行为。

### 必需 env(按目标环境)

| Key | 用途 | 获取方式 |
| --- | --- | --- |
| `X3_IGAME_TOKEN_<ENV>` | igame 网关 Authorization Bearer(热更 GM 提交必需) | 登录对应 igame 前端 → F12 Console → `localStorage.getItem("ark_token")` |
| `X3_IGAME_CLIENTID_<ENV>` | igame 网关 clientid Header | F12 Network 面板任意请求 Header 里的 `clientid` 字段值 |

`<ENV>` = `DEV` / `BETA` / `GOLD`,三套独立。**gold token 必须单独获取**(dev/beta token 打 gold 网关返 401,实测)。igame 前端:

- beta → <https://igame-qa.tap4fun.com>
- gold → <https://igame.tap4fun.com>
- dev  → <https://igame-dev.tap4fun.com>

⚠ **clientid 不在 localStorage / sessionStorage / cookie 任何一处,只存在于运行时请求头,别去翻 storage**。JWT payload 含 `clientIdHMAC`——**token 与 clientid 必须配套取自同一浏览器会话**,混用即 401。**配错 clientid 时网关同样返 401「请登录」,与 token 过期同形**:解 `ark_token` 的 JWT `exp` 只能排除"过期"这一种,过期先换 token;**`exp` 未过期 ≠ token 有效**(2026-09-18 实证:exp 到 11-22 仍 401,重取后发现 clientid 没变、变的是 token 里 `clientIdHMAC`,即服务端侧已提前失效)。所以**未过期仍 401 时不要单换 clientid,优先成对重取同一会话的 token+clientid**,一次到位。疑似账号级稳定(同人同天 3 会话一致,取一次可复用),换人/换设备/长期后失效时回退重取。

### 其他 env(按需)

| Key | 说明 |
| --- | --- |
| `X3_PROJECT_PATH` | x3-project 本地 clone 路径,Step 1 改动范围 diff 用。缺失时 check-env 只警告不阻断,但 Step 1 会跑不了 |
| `X3_KADMIN_KEY_<ENV>` | kadmin access_key 覆盖(内置默认见 `hotfix_cli.py` 的 `KA_CONF`);access_key 轮换时才需要设 |
| `X3_OOPS_COOKIE` | oops 平台 session cookie,**强烈建议配**。用途:`oops-recent`/`oops-cmd`/`oops-recap` 从 release 实际执行平台拿逐主机 PLAY RECAP —— 是"部分主机没释放"最直接的兜底(不需要等 Loki verify 反推)。获取:F12 → Application → Cookies → `oops.tap4fun.com` → 复制 `poker-uid` 和 `poker-uid.sig` 拼成 `poker-uid=<值>; poker-uid.sig=<值>`(Keycloak SSO)。⚠ 有效期未知,以实测为准(文档别处几天/24小时/长期有效的说法互相矛盾,均不可信);过期重取。`check-env` 会对 oops 做一次实际 HTTPS 探测,cookie 在但连不上同样按缺席报(只查连通,不验 cookie 有效性)。 |
| `X3_KADMIN_WEB_TOKEN` | kadmin **前端登录态** token(`task-log` 子命令用)。**⭐ Step 3 路径 A(取 md5 主路径)依赖它,建议常备**;另用于 release 核验/构建溯源。**获取/续期:`python hotfix_cli.py refresh-kadmin-token`**(见下节「kadmin token 自动续期」);手工后备:登录 <https://kadmin.tap4fun.com> → F12 Console → `localStorage.getItem('token')`。JWT 约 3 天过期,**`.env` 里这份不会续期**:它是浏览器 localStorage 的一次性快照,浏览器里的滚动续期带不到 `.env`(2026-10-08 实测两边 exp 相同),kadmin 用得再勤也是约 3 天必过期。与 accessKey 是两套认证(accessKey 只能打 `-key` 系列 openapi,不含任务日志)。⚠ `task-log` 需要带 wss 的 curl(Git for Windows 与 System32 的都不带):`winget install --id cURL.cURL --exact --scope user` 安装;装不了则改走`references/task-log-browser.md`,此时 token 不必写进 `.env`。WebSocket 升级报 `401` = token 过期,重取即可。`check-env` 会解析 JWT exp:已过期按**缺席**处理(与未设同等,进 Step 0 问补还是缺席;降级门禁同口径),24h 内到期 warn —— 09-24 曾出现过期一天仍报 `[OK]`、到 Step 3 才 401 |
| `X3_WSS_CURL` | 可选。手动指定带 wss 的 `curl.exe` 绝对路径;不配时脚本自动遍历 PATH(含注册表用户/系统 PATH)探测 |

### kadmin token 自动续期(`refresh-kadmin-token`)

```bash
python <skill目录>/scripts/hotfix_cli.py refresh-kadmin-token   # 默认最多等 300s,--timeout 可调
```

- 不依赖 wmux / MCP,只用 stdlib + 本机浏览器。选浏览器:**Windows 默认浏览器是 Chrome/Edge 就用它,否则 Chrome → Edge**(Firefox 等已无 CDP,跳过);都没装则直接给手工 F12 后备。
- 用**专用 profile**(`~/.x3-hotfix/kadmin-browser/<chrome|edge>`,按浏览器分目录,两者 cookie 加密密钥不通用)拉起浏览器,经 CDP 读 `localStorage.token`,写入 `.env` 的 `X3_KADMIN_WEB_TOKEN`(只替换这一行)后关闭浏览器。token 不打印,只显示打码值 + exp。
- **首次使用**:窗口会停在 Google 登录页,终端提示「请在弹出的浏览器窗口里…登录」,用户登录一次即可。之后 Google 会话留在 profile 里,token 过期时工具自动代点 kadmin「谷歌账户登录」免密换新(实测约 20s,全程无需人工)。Google 会话本身失效时回到「首次使用」。
- 浏览器里的 token 剩余不足 24h 会被清掉强制重登,保证续出来的 token 不会一写入就触发 check-env 的到期 warn。
- 何时跑:`check-env` 报 `X3_KADMIN_WEB_TOKEN` 已过期/未设/24h 内到期,或 `task-log` 报 401。Step 0「补还是缺席」选**补**时,agent 直接跑本命令(需要用户登录时把终端提示转告用户),跑完重跑 check-env 复验。

### 凭据半自动获取(chrome-devtools MCP 可用时)

- clientid 可半自动拿:新开 igame 页面(独立 profile,不共享日常浏览器登录态,需用户登录一次)→ 页面内触发同源请求 → `list_network_requests`(`resourceTypes:['fetch','xhr']`)→ `get_network_request` 读 `clientid`。判登录态看有无 `generate_qrcode` / `login_with_qr [pending]`(页面标题恒为「游戏运营支撑平台」,标题不可信)。插件缺失时让用户跑 `/reload-plugins` 后再探一次。
- oops cookie 拿不到:含 HttpOnly session cookie 的头会被 harness 凭据分类器拒绝(与 allow 规则正交,加 allow 无效)→ 直接退人工 F12,或缺席执行(见铁律 7)。
- 无 chrome-devtools 时退行到人工 F12(上表获取方式),流程不变。

## 其他前置

留痕通道在 Step 0 一起核对，操作细节见 [release-trace.md](release-trace.md)：

- `python <skill目录>/scripts/record-release.py --check`：只读检查 DLC 的 Sheets OAuth、发布文档与服务器页签；页签不存在时由首次获授权的 `--apply` 创建。
- 钉钉复用同仓 `qa/x3-dlc-update/config.json` 的正式发布群和 `scripts/notify-dlc.js`，需要 Node.js；核对可选 `.env` 是否覆盖了 webhook，避免发错群，不打印 webhook/手机号/凭据。
- 操作人按本次实际负责人填，不能套用客户端 DLC 的默认操作人。缺失信息并入 Step 1 确认；OAuth `invalid_grant` 按 DLC 的 `reauth_gsheet.py` 重授权。
- 留痕通道问题优先在释放前解决。Sheets `--check` 不过、本轮又补不好凭据（缺 `credentials.json`，或 `invalid_grant` 重授权不成）时，本轮登记改走 [release-trace.md](release-trace.md)「备用路径」用浏览器写表，不能只标待补。
- 已经释放/reload 后才遇到登记或通知故障，继续按原安全流程处理热更：登记同样改走浏览器备用路径，浏览器也写不进才标待补；通知故障如实标待补。不得为补留痕重新 release/reload。

| 项 | 说明 |
| --- | --- |
| 工具脚本 | 本 skill `scripts/hotfix_cli.py`(python3,HTTP 全走 curl —— 本机 Python 直连 gold kadmin 域名会 DNS 失败,实测) |
| 系统工具 | curl / python / git 必需;logcli 可选(`hotfix_cli.py` 自己走 curl 查 Loki,只有文档里手工分段扫描等命令用到 logcli,check-env 缺失只告警),未装参考 `server/x3-logcli/SKILL.md` |
| Loki | 已内置(beta/prod 共用 endpoint,靠 env 标签区分),无需凭据 |

## 环境差异速查

| | gold | beta | dev |
| --- | --- | --- | --- |
| kadmin 查询 | kadmin-api.a3games.com | api-kadmin-beta.tap4fun.com | api-kadmin-inner.tap4fun.com |
| 工作流提交 | 一律 dev-inner(x3-hotupdate-flow) | 同左 | 同左 |
| igame 网关 | **webgw-cn.tap4fun.com**(token 单独;bi-web SSO token 打 ms-inner-gateway 一律 401,实测) | ms-inner-gateway-qa.tap4fun.com | ms-inner-gateway-dev.tap4fun.com |
| Loki | 47.254.84.111:3100 env=prod | 同左 env=beta | loki-query-cn.tap4fun.com(org 冒号分隔) |
| md5 校验 | **强制**(传错即失败) | 服务端不强制校验 | 服务端不强制校验 |
| 镜像 tag / 构建 | master / Release(Hotfix 在 Hotfix/Release) | 各服各 tag(dev 等)/ Debug | dev / Debug |
| 试水服 | 2300 | 320/330(310 挂载不同,勿用) | — |

(`reload` / `verify` 的 `--md5` 在三个环境都是必填参数,beta/dev 也传真实值,verify 靠它匹配 `Reload Start`。)
