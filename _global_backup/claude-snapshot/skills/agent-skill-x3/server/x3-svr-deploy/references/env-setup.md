# 环境配置与前置

> 所属 skill：`server/x3-svr-deploy`，主文件见 `../SKILL.md`。
> 何时读本文件：`check-env` 报 missing 时，要换环境、取或续 Kadmin 令牌时，或排查 401 / 403 / 登录异常时。

## 凭据：零新增，复用 x3-svr-hotfix 那套

本 skill **不引入任何新凭证**，直接用仓库根 `.env` 里已有的 igame 凭据：

| Key | 用途 |
| --- | --- |
| `X3_IGAME_TOKEN_<ENV>` | igame 网关 `Authorization: Bearer` |
| `X3_IGAME_CLIENTID_<ENV>` | igame 网关 `clientId` 头 |
| `X3_IGAME_GAMEID` | 可选。覆盖默认 gameId（默认 1090，见 SKILL.md 的裁定说明） |

`<ENV>` = `DEV` / `BETA` / `GOLD`，三套独立。如果你已经跑过 `x3-svr-hotfix`，
这些值**已经在 `.env` 里了，不用再配**。

`.env` 由 `init.py` 生成/维护，位于仓库根，已 gitignore。脚本按 `__file__` 向上锚定仓库根
（以同时存在 `init.py` 和 `SKILL.md` 为标志），与 cwd / worktree 无关。

### 获取方式

```
token:    登录对应 igame 前端 → F12 Console → localStorage.getItem("ark_token")
clientId: F12 Network 面板任意请求的 Header 里的 clientid 字段
```

igame 前端：

- dev  → https://igame-dev.tap4fun.com
- beta → https://igame-qa.tap4fun.com
- gold → https://igame.tap4fun.com

### 三个必须知道的坑（均来自 x3-svr-hotfix 实测）

1. **clientId 不在 localStorage / sessionStorage / cookie 任何一处**，只存在于运行时请求头。
   别去翻 storage。

2. **token 与 clientId 必须取自同一浏览器会话。** JWT payload 含 `clientIdHMAC`，混用即 401。

3. **配错 clientId 与 token 过期返回同形**（都是 401「请登录」）。排查顺序：
   解 `ark_token` 的 JWT `exp` → 过期就换 token；未过期仍 401 → 先重取 clientId → 还不行再重取 token。

   clientId 疑似账号级稳定（同人同天 3 个会话一致，取一次可复用），换人/换设备/长期后会失效。

## Kadmin 登录、令牌与权限

只有 CLI 部署 `master`（要冻结构建）才用到 Kadmin；在 iGame 网页上做维护本身不需要。
**Gold 是 iGame 的目标环境；Release 构建工作流在 Kadmin Inner。不要因为部署 Gold 就切到 Kadmin Gold。**

### 两种凭据分别验证

| 操作 | 凭据 / 接口 | 判据 |
| --- | --- | --- |
| 查询 Release 工作流及构建历史 | openapi accessKey；`workflow-key/query`、`workflow-key/history` | `build status --env gold` 返回工作流和构建记录；只证明这些查询可用 |
| 关闭或恢复自动触发 | `X3_KADMIN_WEB_TOKEN`（前端登录令牌）；`PUT /api/workflow/active` | 实际 freeze / thaw 时接口成功，且回读 `activeStatus` 与目标一致 |
| 恢复后补构建 | openapi accessKey；`workflow-key/execute` | 受理后返回 historyId；构建是否成功继续看 history |

网页能登录、能看到工作流、查询成功，都不能替代开关或执行权限的验证。不要为了验证权限提前切全组的构建开关或触发构建，
在已授权的实际部署动作里验证。`check-env` 只检查 token 是否存在及剩余有效期，不联网验权。
实现入口是 `build_gate.py` 的 `_ka`（accessKey）、`_web_put` / `set_active`（前端令牌 + 回读）。

accessKey 有内置默认（与 hotfix 的 `KA_CONF["dev"]` 同一把），`.env` 的 `X3_KADMIN_KEY_DEV` 可覆盖，key 轮换时才需要设。
键名里的 DEV 指构建平台所在的环境，部署 Gold 也用这一把。

### 获取与续期

- 自动：`python <agent_skill>/server/x3-svr-hotfix/scripts/hotfix_cli.py refresh-kadmin-token`，写仓库根 `.env`。
  它用**专用浏览器 profile**（`~/.x3-hotfix/kadmin-browser/`），与日常浏览器的登录态互不相通：
  日常浏览器里已登录，不代表工具弹出的窗口已登录。细节见 hotfix 的 `references/env-setup.md`「kadmin token 自动续期」。
- 手工：浏览器打开 <https://kadmin.tap4fun.com>，环境选 **Inner** 并登录 → F12 Console 执行
  `localStorage.getItem('token')` → 写进仓库根 `.env` 的 `X3_KADMIN_WEB_TOKEN`。
- Kadmin 的存储键是 `token`，iGame 的是 `ark_token`，两者不能互换。

### 到期与异常

- 到期时间以 JWT 的 `exp` 为准；解析 `exp` 只是预检，不验签也不验权限。浏览器里继续使用不会更新 `.env` 里的那份。
- `freeze` 关开关前要求 token 剩余不少于 12 小时：关和开用的是同一个 token，中间隔着整个部署。
- 401 /「请登录」：先分清出错的接口属于 iGame 还是 Kadmin，再核对各自的环境和凭据，不要混用 token。
- 403 /「权限不足」：记下失败的接口和工作流名，请管理员核对该动作的权限。另一个接口可读不能证明这个接口可写。
- SSO 页面报错或接口返回非 JSON：只说明这次登录或请求失败，不能据此判定 token 过期、密码错误或缺权限。
  重新进 Inner 登录；仍失败就保留时间、页面路径和错误响应（隐去凭据）交管理员排查。
- 工具开关不了时，按输出的人工步骤处理并重跑原命令，让工具回读确认；不得跳过冻结直接发单。详见 `build-freeze.md`。

## 环境差异

| | dev | beta | gold |
| --- | --- | --- | --- |
| igame 前端 | igame-dev | igame-qa | igame |
| **igame 网关** | ms-inner-gateway-dev | ms-inner-gateway-qa | **webgw-cn**（外网） |
| token | 独立 | 独立 | **必须单独取** |
| 镜像 tag | dev / Debug | 各服各 tag / Debug | **master / Release**（覆盖式构建） |

**gold 必须走外网网关 `webgw-cn.tap4fun.com`。** 内网 `ms-inner-gateway` 对 bi-web SSO 签发的
token 一律返 401，与 igame 前端 axios 的实际行为一致（2026-07-16 实测，见 `hotfix_cli.py:105-111`）。

## 其他前置

| 项 | 说明 |
| --- | --- |
| `curl` | 必需。脚本所有 HTTP 走 curl 子进程 —— 本机 Python 直连部分 tap4fun 域名会 DNS 失败（`hotfix_cli.py` 实测） |
| `python3` | 3.8+ |
| 编码 | 脚本自己把 stdout 切到 UTF-8，Win 控制台 cp936 不会崩，无需设 `PYTHONIOENCODING` |

## 状态文件

```
<仓库根>/.x3_deploy_state.json
```

按 env 分 key，但整个 JSON 文件的读改写没有进程锁（`state_put` 是读全文件 → 改一个键 → 写全文件），
**不同 env 并行写也会互相覆盖**（写入是原子替换，不会读到半截，但后写的会盖掉先写的）。同一工程同时只跑一个会写状态的部署进程。

`--force` 越过门禁的记录会追加到 `_force_log`，含时间、越过了什么、理由。定期看一眼：
频繁出现同一条 force 说明那个门禁设计得不对，该改门禁而不是一直 force。

重新开始一轮：先核对真实维护单和轮次状态，用 `round abort --reason` 收尾后再 `round start`。
不要靠删 env 的键或删整个文件来跳过门禁——轮次、阶段登记和 `_force_log` 留痕会一起丢。

构建冻结记录不在这里，在 `<仓库根>/.x3_build_freeze.json`（与 x3-svr-hotfix 共用，见 `build-freeze.md`「本地记录」）。
删它不会打开 kadmin 上的开关，只会让工具忘了谁该负责打开；要清就用 `build thaw --apply`。
它旁边的 `.x3_build_freeze.json.lock` 是读改写这份记录时用的跨进程锁文件，空文件，留着即可。
