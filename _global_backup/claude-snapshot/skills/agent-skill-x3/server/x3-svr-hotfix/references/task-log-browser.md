# task-log 浏览器路径（curl 无 wss 时）

> 所属 skill：`server/x3-svr-hotfix`，主文件见 `../SKILL.md`。
> 何时读本文件：本机 curl 不支持 wss、`task-log` 被拒绝，且暂时装不了带 wss 的 curl 时（装法见下）。curl 支持时不读。
> 门禁唯一真相源是 `hotfix_cli.py state --env <env>` 的输出，本文只讲操作，不复述门禁判定细节。

## task-log 浏览器路径(curl 不支持 wss 时)

`task-log` 走 curl 的 WebSocket,而 **curl 的 wss 是编译期特性(`--enable-websockets`),与版本号无关** —— 实测 Git for Windows 的 curl 8.7.1 与 System32 的 curl 8.4.0 **都不带**。此时子命令会直接拒绝并提示改走本路径(不再像旧版那样误报成"token 过期")。

**首选修复:装一个带 wss 的 curl**,装完 `task-log` 直接可用,不必走本路径:

```bash
winget install --id cURL.cURL --exact --scope user   # 官方包 8.11 起默认带 ws/wss(实测 8.22.0)
```

winget 只把 bin 目录加进用户 PATH;脚本会逐目录遍历 PATH(含注册表里的,装之前已开的终端也能找到),也可在 `.env` 设 `X3_WSS_CURL=<curl.exe 绝对路径>` 手动指定。**不要用裸 `curl --version` 自查**:Windows 上它永远解析到 System32 的 8.4.0。以 check-env 为准:

```bash
python scripts/hotfix_cli.py check-env --env gold   # 有 "curl wss: 支持(<路径>)" = 可用,不必读本文
```

浏览器路径仍保留作备选:装不了 curl,或不想把 token 写进 `.env` 时用。本路径**不需要把 token 写进 `.env`**(token 不离开浏览器,更安全)。前两步仍走 openapi accessKey:

```bash
python -c "
import sys; sys.path.insert(0, '<skill>/scripts')
import hotfix_cli as h
res = h.ka_post('dev', '/api/workflow-key/history', {'page':1,'limit':1,'workflowExecuteHistoryIds':[<historyId>]})
hh = ((res.get('info') or {}).get('list') or [{}])[0]
print('taskResultId =', (hh.get('tasks') or [{}])[0].get('taskResultId'))
q = h.ka_post('dev', '/api/workflow-key/query', {'page':1,'limit':100})
print('workflowId =', next((w['id'] for w in (q.get('info') or {}).get('list', []) if w.get('name') == hh.get('name')), None))
"
```

第 3 步在**已登录 kadmin 的浏览器**(<https://kadmin.tap4fun.com>;`kadmin-inner.tap4fun.com` 返回 502,不是前端)里执行(F12 Console 手动粘贴即可;有 wmux 时用 `wmux browser eval` 驱动同一段 JS):

```javascript
// ① 启动接收。**必须用 IIFE + window 赋值,不要顶层 const** ——
//    顶层 `const t/ws` 第二次执行会报 "Identifier has already been declared"(实测),
//    而下面判读说"还没收完就继续等",人很容易重跑本段撞上它,报错还跟 WebSocket 毫无关系。
(() => { if(window.__ws){ try{ window.__ws.onmessage=null; window.__ws.close(); }catch(e){} }   // 幂等:先关上一次的连接 ——
  //   `onmessage=null` 不能省:close() 是**异步**的(readyState 先进 CLOSING,发完 close frame 才断),
  //   这期间到达的消息仍会触发旧 onmessage、写进刚重置的新 __buf。置空才是确定性消除。
  //   否则重跑本段会有两个 WebSocket 同时往 window.__buf 写(重置 __buf 只是换了个新数组,
  //   旧连接的 onmessage 仍指向 window.__buf 这个属性),结果行数与命中数翻倍(实测 1320→2640、3→6)
  window.__buf=[]; window.__done=false; window.__err=null; window.__code=null;
  const t=localStorage.getItem("token");
  window.__ws=new WebSocket("wss://api-kadmin-inner.tap4fun.com/api/workflow/stage/task/result"
                            +"?taskResultId=<ID>&workflowId=<WF>&token="+t);
  window.__ws.onmessage=e=>window.__buf.push(e.data);
  window.__ws.onclose=e=>{window.__done=true; window.__code=e.code;};
  window.__ws.onerror=()=>{window.__err="ws-error";};
  return "started"; })()

// ② 等 10~15 秒(日志约 2.5MB / 14~15 帧)后,在浏览器内过滤,不要把原始 2.5MB 传出去
(() => { let logs=[]; for(const f of window.__buf){ try{ const a=JSON.parse(f); if(Array.isArray(a)) logs=logs.concat(a);}catch(e){} }
  const hit=logs.map(l=>l.log||"").filter(l=>/md5-info/.test(l)).map(l=>l.trim());
  return JSON.stringify({done:window.__done, code:window.__code, err:window.__err,
                         lines:logs.length, hits:hit}); })()

// ③ 取完清理(2.5MB 否则一直驻留页面内存;window 赋值才删得掉,顶层 const 删不掉)
(() => { delete window.__buf; delete window.__ws; return "cleaned"; })()
```

判读:

| 返回 | 含义 | 动作 |
| --- | --- | --- |
| `done=true` `code=1000` | 正常收完 | 读 `hits` |
| `done=false` `err=null` | 还在收 | 继续等,**重跑 ② 不要重跑 ①** |
| `err="ws-error"` | **连不上**(token 过期 / 网络) | 别干等,重取 token |

- 用 wmux 驱动时,结束后 `wmux browser back --surface <id>` 还原用户原来的页面

### 通道实测数据(2026-09-04)

同一 workflow(`Dockerfile-构建服务器镜像-Release`,`workflowId=1345`)、同一查询路径、同一 grep,唯一变量是 master 上有没有那行 print:

| 构建 | commit | `PyBuild` 命中 | `md5-info` 命中 | 日志量 |
| --- | --- | --- | --- | --- |
| 389425(改动前) | `3b44d3e87c28` | 3 | **0** | 15 帧 / 2.545 MB / 1423 行 |
| 389535(改动后) | `e3e7623c3492` | 3 | **3** | 14 帧 / 2.542 MB / 1320 行 |

> 测量来源:**帧数 / 字节数 / 命中数 / 三个 script_md5 由两方独立测量、逐项一致**;**行数为单方测量**(389535 的 1320 复测三次一致,389425 的 1423 为单次),引用时注意证据强度不同。

`PyBuild`(`common.targets:54` 的 `<Message Importance="high">`)作**对照组**两次都是 3,排除了通道与抓取方式变化的干扰;`md5-info` 从 0 到 3,唯一解释是改动生效。

由此确认:docker BuildKit 的 stdout 被 kadmin **完整捕获、无折叠截断**(日志行带 `buildkit logs:` 前缀),且这两个标记出现在构建**中后段**(构建 08:23 起,`PyBuild` 08:30),不存在"只保留早期层"的问题。
