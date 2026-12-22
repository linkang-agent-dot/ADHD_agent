# Seedance 2.x 三方 API 接入对比：Comfy / fal.ai / PiAPI

> 调研日期：2026-08-16  
> 范围：只研究接口、授权、自动化、价格与素材留存；本轮未上传素材、未产生调用费用。  
> 风控：个人项目严禁经过公司 GRFal、x3-media 或公司网络。任何真实素材上传第三方前，必须由用户明确确认具体服务商与素材范围。

## 一句话结论

当前项目主线建议选 **Comfy Cloud API + ByteDance Partner Nodes**：不是靠网页手点，而是直接提交 workflow JSON；它也是目前三者中唯一在公开文档里明确提供“真人活体验证 → Group ID / Asset ID → 后续复用”完整授权链的方案。

- **Comfy**：负责已授权真人、参考视频复刻、首尾帧和长期自动化主线。
- **fal.ai**：负责 AI 人物或不需要保持真人身份的动作/运镜复刻，SDK 和异步队列最成熟。
- **PiAPI**：负责合成/已授权素材的低成本 A/B 测试；价格低，但真人授权链、上游模型快照和素材治理透明度弱于 Comfy。

## 能力对比

| 项目 | Comfy Cloud + ByteDance 节点 | fal.ai | PiAPI |
|---|---|---|---|
| 接入形态 | `POST /api/prompt` 提交工作流 JSON | Python/JS SDK 或 REST 异步队列 | REST task API |
| Seedance 路由 | 2.0、2.0 Fast、2.0 Mini；当前节点也已有 2.5 | 2.0 Standard / Fast R2V | 2.0 / Fast / Mini，另有 less-restriction 路由 |
| 图片参考 | 支持 | 最多 9 张 | 支持 omni reference |
| 视频参考 | 支持；真人素材可先建 Asset | 最多 3 段，总时长 2–15 秒 | 支持 omni reference |
| 真人授权 | **公开完整链路**：首次活体，得到 Group ID / Asset ID；同一人后续可匹配复用 | 公共 Schema 未公开等价的活体/Asset ID 流程 | 公共文档未公开等价的活体身份链 |
| 自动化 | 强；工作流可版本化，节点参数可直接改写 | 强；SDK、队列、Webhook 清楚 | 强；创建任务、轮询、私有素材库都较直接 |
| 本地安装 | 非必需，可直接走 Comfy Cloud API | 不需要 | 不需要 |
| 主要风险 | Cloud API 仍标记 experimental；需订阅、API Key 和积分；真人 Asset 删除/保留策略文档不够清楚 | 上传文件 CDN 在有效期内是公开 URL；真人是否能过仍由上游安全策略决定 | less-restriction 不等于无授权/无审核；服务商与上游快照透明度较弱 |

## Comfy：最适合当前问题的原因

### 1. 它补齐了官方 Ark 缺失的真人授权入口

官方 Comfy 工作流使用：

1. `ByteDance Create Image Asset` 或 `ByteDance Create Video Asset` 上传人物素材。
2. 首次运行返回字节提供的 H5 活体验证链接。
3. 验证后得到：
   - `Group ID`：已授权的人物身份，可长期复用。
   - `Asset ID`：某张图或某段视频对应的素材资产。
4. 同一人物换新素材时填写已有 Group ID，字节侧做人脸匹配，通过后可免重复活体。
5. 下游 `ByteDance 2.0 Reference` 节点用 `@asset_1` 等引用素材。

这解释了“即梦能用真人参考、直接 Ark 请求却被拦”的核心差异：不是模型本身不会，而是授权资产链不同。

### 2. 可以纯 API，不依赖网页端

Comfy Cloud API 支持：

- 上传输入：`POST https://cloud.comfy.org/api/upload/image`
- 提交工作流：`POST https://cloud.comfy.org/api/prompt`
- 查询任务状态：`GET /api/job/{prompt_id}/status`
- 下载工作流输出

认证头为 `X-API-Key`。Partner Node 工作流还需在请求体 `extra_data` 中传入同一个 Comfy API Key。当前 Cloud API 官方标注为 experimental，并要求有效订阅。

### 3. 推荐工作流

工作流必须按身份类型分流，不能混用：

- **已获本人授权的真人**：使用官方真人模板；真人参考视频为 `api_seedance2_0_r2v_real_human.json`，真人首尾帧为 `api_seedance2_0_flf2v_real_human.json`，由 Create Asset 节点进入活体验证。
- **AI 生成人物或不对应真实身份的虚拟人物**：使用普通 Seedance 2.0 reference 工作流和普通 image/video reference 输入，不经过真人 Create Asset 节点，也不声称拥有真人 Group ID。

现有 Comfy 节点源码中的模型映射：

- Standard：`dreamina-seedance-2-0-260128`
- Fast：`dreamina-seedance-2-0-fast-260128`
- Mini：`dreamina-seedance-2-0-mini`
- 2.5：`dreamina-seedance-2-5-260628`

### 4. 当前样片的正确引用方式

- 原竞品视频：先在本地用于人工拆解动作、镜头、节奏和场面调度。**若没有上传、处理该视频及其中可识别人物的权利，不得把原片上传 Comfy、fal 或 PiAPI**；改用自行重演、已授权演员素材，或不含可识别身份的自制动作参考。
- 人物：使用 AI 生成的 18+ 人物，或经过本人活体授权的演员。
- 商品：正面图、背面图分别作为商品外观参考；产品展示关键帧继续单独锁图。
- Prompt：明确每一份参考的职责，避免模型把竞品产品外观一并复刻。

## fal.ai：工程体验最好，但不解决真人授权本身

R2V 接口：

- `bytedance/seedance-2.0/reference-to-video`
- `bytedance/seedance-2.0/fast/reference-to-video`

输入支持 prompt、最多 9 张图片、3 段视频、3 段音频，总文件数不超过 12；通过 `@Image1`、`@Video1`、`@Audio1` 在 prompt 中引用。异步流程为 `submit → status → result`，也支持 webhook。

素材风控要点：

- `upload_file()` 返回 CDN URL，该 URL 在存活期内可公开访问。
- 默认媒体至少保留 7 天。
- 可通过 `X-Fal-Object-Lifecycle-Preference` 缩短生命周期。
- 可通过 `X-Fal-Store-IO: 0` 禁止保存请求 JSON 历史；这不等于自动删除已上传输入文件。

适用：AI 人物、商品、动作和镜头复刻。若输入真实人物，不能假设 fal 会绕过字节安全策略。

## PiAPI：适合低成本试验，不作为真人主线

接口：

- 创建：`POST https://api.piapi.ai/api/v1/task`
- 查询：`GET https://api.piapi.ai/api/v1/task/{task_id}`
- 认证：`X-API-Key`
- 模式：`text_to_video`、`first_last_frames`、`omni_reference`

私有素材库：

- 上传后使用 `asset://<asset_id>`。
- `asset://` 仅在文档列出的 less-restriction 路由可用，strict 路由会拒绝。
- `auto_upload_assets=true` 可把普通 URL 自动转成短期素材，文档标注约保留 3–8 小时，并增加首次任务等待。
- 套餐素材 TTL 不同，调用前需再次核对。

风险判断：less-restriction 只是平台路由名称，不代表可以绕过肖像授权、安全审核或第三方权利。

## 成本基准（2026-08-16 页面价，只用于选型）

价格会变，正式调用前以任务报价/页面实时价格为准。

| 服务 | 720p 公开价/估算 | 5 秒最小测试判断 |
|---|---:|---:|
| Comfy Seedance 2.0 Standard | 按视频 token 计费；211 credits = 1 USD | 5s 输出、无视频输入约 1.08 USD；5s 输入 + 5s 输出约 1.33 USD |
| Comfy Fast | 按视频 token 计费 | 5s 输入 + 5s 输出约 1.02 USD |
| fal Standard | 0.3024 USD/s；含视频输入时页面另有倍率规则 | 以调用前估价器为准 |
| fal Fast | 0.2419 USD/s；含视频输入时页面另有倍率规则 | 以调用前估价器为准 |
| PiAPI Standard | 0.20 USD/s | 约 1.00 USD，再叠加输入视频计费 |
| PiAPI Fast | 常规价 0.16 USD/s；页面当前促销 0.128 USD/s | 促销期 5 秒输出约 0.64 USD，再叠加输入视频计费 |
| PiAPI Mini | 常规价 0.14 USD/s；页面当前促销 0.084 USD/s | 促销期 5 秒输出约 0.42 USD，再叠加输入视频计费 |

PiAPI 页面标注上述促销截至 **2026-09-07 06:00 UTC**；到期或页面变更后不得沿用促销价。

## 统一接入设计

不要让业务脚本直接绑定某一家字段。统一输入：

```json
{
  "provider": "comfy|fal|piapi",
  "model_tier": "standard|fast|mini",
  "prompt": "...",
  "references": [
    {
      "kind": "image|video|audio",
      "path_or_url": "...",
      "role": "motion|camera|product_front|product_back|actor",
      "identity_mode": "none|synthetic|verified"
    }
  ],
  "duration": 5,
  "resolution": "720p",
  "aspect_ratio": "9:16",
  "generate_audio": true,
  "retention_hours": 24
}
```

适配器只负责四件事：素材上传、生成请求、异步轮询、结果下载与本地台账。真人验证单独作为 `create_verified_asset` 流程，禁止伪装成普通素材上传。

## 推荐落地顺序

1. **先判身份与上传权**：AI/虚拟人物走普通 reference workflow；已获本人授权且需保持身份的真人，才走真人 R2V workflow 和活体验证。未取得上传、处理权的竞品真人原片不得发给任何第三方。
2. **Comfy Cloud API 主线**：按上一步选定的工作流，先跑 5 秒 Fast 720p。
3. **fal Fast 对照组**：使用同一段自制或已授权动作参考、同一 prompt、同一商品正背面图，验证工程稳定性与画面差异。
4. **PiAPI Fast/Mini 成本组**：只使用合成或明确授权素材，验证低成本批量 A/B 的可用下限。
5. 统一验收：镜头节奏、痛点表达、商品正反面一致性、白 T 无痕、人物身份合规、输入输出留存时间。

## 还缺的前置条件

- Comfy Cloud：有效订阅、`COMFY_CLOUD_API_KEY`、足够 credits。
- fal：`FAL_KEY`。
- PiAPI：`PIAPI_API_KEY`。
- 用户明确确认允许上传到哪一家第三方，以及允许上传哪几份素材。
- 若保留真实人物身份：必须由本人完成活体授权。
- 竞品真人视频即使只想参考动作，也必须先确认拥有上传与处理权；没有权利时仅限本地人工拆解，第三方生成改用自行重演、已授权演员或虚拟人物素材。

## 官方资料

- Comfy 真人支持：https://docs.comfy.org/zh/tutorials/partner-nodes/bytedance/seedance-2-0-real-human
- Comfy Cloud API：https://docs.comfy.org/development/cloud/api-reference
- Comfy Partner Node 定价：https://docs.comfy.org/zh/tutorials/partner-nodes/pricing
- fal Seedance 2.0 R2V：https://fal.ai/models/bytedance/seedance-2.0/reference-to-video/api
- fal 素材留存：https://fal.ai/docs/documentation/model-apis/media-expiration
- PiAPI Seedance 2：https://app.piapi.ai/docs/seedance-api/seedance-2
- PiAPI Private Asset：https://app.piapi.ai/docs/seedance-api/private-asset
