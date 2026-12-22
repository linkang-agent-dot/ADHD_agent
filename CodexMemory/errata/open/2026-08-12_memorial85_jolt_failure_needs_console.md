# X3 导表 Jenkins FAILURE 不能只报终态

- 日期：2026-08-12
- 任务：赛米拉 85 号纪念卡剧情配置推送
- 现象：`jolt_verify.py feature/memorial-card-85-content` 触发 build #2624 后返回 FAILURE，但摘要未带具体失败行。
- 根因：仅有 Jenkins 终态不足以区分配置错误、分支拉取或公共构建环境问题。
- 处理：立即拉取该 build console，定位首个实际错误；本地 ExportTable 已 exit 0 作为配置语法对照证据。
- 定位结果：build #2624 的 `tsv-schema-gate` 明确显示本案 `Dialogue` 与 `Text` 均 `blocked=False reason=unchanged`；真正 blocker 是基线既有 `tsv/ActvOnline__ActvOnline.tsv (column order changed)`。
- 状态：已定位

- 再犯 2026-08-12：在feature/memorial-card-85-content重新导表并同步本地后，柳柳870101/870201从多节点剧情回退为旧单句。

- 再犯 2026-08-19：jolt_verify默认传code_branch=配置分支，Jenkins #2803因客户端仓不存在feature/t2-card88-89-20260819而失败

- 再犯 2026-08-19：配置MR与客户端MR使用不同feature分支名，jolt_verify固定把gdconfig branch同时作为code_branch，Jenkins找不到同名客户端分支而FAILURE

- 再犯 2026-08-26：172.20.110.33:8901 /api/login 60秒连接超时，未拿到新队列项，仅查到旧 lastBuild #3038 SUCCESS

- 再犯 2026-08-26：jolt_verify.py dev_festival两次连接172.20.110.33:8901超时，lastBuild #3043最终FAILURE

- 再犯 2026-08-26：jolt_verify登录172.20.110.33:8901超时并exit1，但lastBuild显示目标分支构建中

- 再犯 2026-08-27：两条配置feature分支运行jolt_verify均无法连接172.20.110.33:8901，exit1，只读到历史lastBuild 3116 SUCCESS

- 再犯 2026-09-02：jolt_verify.py 触发 feature/anniv-box-rank-gacha5000-qa-20260902 时连接 172.20.110.33:8901 登录超时，回退显示 lastBuild #3235 SUCCESS。
