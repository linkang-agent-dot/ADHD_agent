---
name: reference_x3_tgs_mcp_login
description: X3 用 mcp-tgs skill 查 TGS 平台（OAP/pay2/入口等）的本机首次接入步骤和登录坑
metadata:
  type: reference
---

入口 skill = `C:\x3-project\.agents\skills\mcp-tgs\`（`scripts/tgs_call.py`）。X3 线上 = **goldus3**（tgsus3.a3games.com）。

首次接入（10-23 实测）：
1. `python tgs_call.py ensure-config goldus3` 报「X-TGS-ACCESS-KEY 缺失」= 本机没配 → `--repair`（只写本机 mcporter 配置，安全）。要先 `export PYTHONIOENCODING=utf-8`，不然中文报错是乱码。
2. `list-routes goldus3` 返回 Login required + 一条带 `x-tgs-access-key=<uuid>` 的链接。
3. ☠ **用户必须点这条带密钥的链接登录**。直接打开 TGS 后台登录不算：密钥没跟账号绑上，`list-routes` 照样 Login required（10-23 用户说「登录了」仍被拦）。
4. 用户确认后再调；登录前 skill 规定别重复调 MCP。

goldus3 实际开放服务：Name/auth2/gateway2/pay2/mailserver/message/collector（没有 OAP 累充活动）；pay2 商品组 1=充值中心(OAP 网页)。写操作一律先给用户看二次确认（goldus 是生产）。用途之一：查 OAP 网页累充档位，见 [[reference_x3_oap_topup_cumrecharge]]。

**控制台入口（11-19 实测更正）**：线上 goldus3 的网页后台=`https://tgs-console.a3games.com/`（独立的 TGS SSO，钉钉登录）；`console.tap4hub.com` 只有 dev / betaus2；`tgsus3.a3games.com` 是 MCP / 接口网关，打开只有 robots.txt，不是后台页面。
