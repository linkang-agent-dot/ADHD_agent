# 全局参考

## 认证

```bash
# 首次: 扫码登录（设备授权码模式，扫码选对应组织）
dws auth login

# Headless 环境（服务器）
dws auth login --device   # 输出授权码，手机扫码确认

# 查看状态
dws auth status

# 退出
dws auth logout
```

登录后自动管理 token 刷新，日常使用无需重复登录。

| Token | 有效期 | 说明 |
|-------|--------|------|
| Access Token | 2 小时 | 调用 API 的凭证，过期自动刷新 |
| Refresh Token | 30 天 | 换新 Access Token，使用后轮转 |

30 天内使用一次即自动续期。

### 当前认证状态（2026-04-24 更新）

- **版本**：dws v1.0.15（单一本地版本，PC SSH wrapper 已退役）
- **路径**：`~/.local/bin/dws`（直通 dws.local）
- **登录组织**：成都创人所爱科技股份有限公司（tap4fun）
- **Token 类型**：用户级 PAT（通过 device flow 扫码授权），非 app-level token

> ⚠️ **PAT vs App Token 区别**：
> - App token（appKey/appSecret）：权限受限于应用申请的 scope，`oa approval list-forms`、`list-initiated` 等接口会返回 200002（权限不足）
> - 用户 PAT（device flow 登录）：以用户身份调用，权限更广，上述接口均可用
> - **结论：必须用 `dws auth login --device` 扫码登录，不能只用 app credentials**

### 认证失败处理
- 命令返回 `AUTH_TOKEN_EXPIRED` / `USER_TOKEN_ILLEGAL` / "Token验证失败" → 执行 `dws auth login --device` 重新扫码登录
- 返回 `200002`（权限不足）→ 通常是用了 app token 而非用户 PAT，重新 `dws auth login --device` 扫码

### Headless 环境 (CI/CD)

```bash
# 导出凭证（PC）
dws auth export credentials.json

# 服务器导入
dws auth import credentials.json
```

> refresh_token 单设备独占，远程刷新后源设备凭证失效。

## 全局标志

| 标志 | 短名 | 说明 | 默认 |
|------|:---:|------|------|
| `--format` | `-f` | 输出格式: json / table / raw | table |
| `--verbose` | `-v` | 详细日志 | false |
| `--debug` | | 调试日志 | false |
| `--yes` | `-y` | 跳过确认提示 | false |
| `--dry-run` | | 预览操作不执行 | false |
| `--timeout` | | HTTP 超时 (秒) | 30 |
| `--token` | | API Token（覆盖配置） | 无 |
| `--mock` | | Mock 数据（开发用） | false |
| `--client-id` | | 覆盖 OAuth Client ID | 无 |
| `--client-secret` | | 覆盖 OAuth Client Secret | 无 |

## 输出格式

### --format json（Agent 必须使用）

```json
{"success": true, "body": {...}}
```

### --format table（默认，人类可读）

```
已创建 AI 表格 "项目管理" (UUID: abc123)

下一步:
  dws aitable base get --base-id abc123
```

## 环境变量

| 变量 | 说明 |
|------|------|
| `DWS_CONFIG_DIR` | 覆盖默认配置目录 |
| `DWS_SERVERS_URL` | 自定义服务发现端点 |
| `DWS_CLIENT_ID` | 覆盖 OAuth Client ID (DingTalk AppKey) |
| `DWS_CLIENT_SECRET` | 覆盖 OAuth Client Secret (DingTalk AppSecret) |

凭证优先级: `--token` > `DWS_CLIENT_ID`/`DWS_CLIENT_SECRET` > OAuth 加密存储 (.data)
