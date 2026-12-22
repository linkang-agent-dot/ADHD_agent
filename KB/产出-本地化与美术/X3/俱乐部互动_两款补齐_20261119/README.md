# 两款俱乐部基础动作 · 唯一入口

11-20 用户授权的 master MR 已提交：[!5939](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5939)，分支 `feature/club-two-skins-master-20261120`，提交 `716260d67c26d370faf61de518400757c9fae59a`；仅40资源文件，远端SHA已实核。**未合并，由zhangli合；需随DLC发版生效。共享Unity实机核仍待leader排期。** 执行证据见 [master MR交付](master_MR_20261120/README.md)。

18:25 leader 已验两张九支首中尾总览，认可全部18支与df提交，造型、取景、脚底对齐通过。实机仍与钓鱼 !5908 BuildConfig 同段核，见 leader_approval_1825.json。

负责人关心：当前可用的是哪一版、怎么接入、还有什么没验。

当前 FINAL 为 [批量完成_交付说明](批量完成_交付说明.md)及 `payload/` 中 18 支专用 SBS、2 张点击遮罩、20 个 .meta；共 40 文件。已提交并推至 dev_festival：`9f87b21ea052c908d305f993d02d5674f2393a91`。

## 决策与复用

- 骨：现役俱乐部九动作命名、专用皮肤优先/原皮回退、R8 头手身体热区、按目录收集；不改代码、配置或 DK。
- 皮：103603 只用 Role_F_36_Skin03 造型，参考同英雄 103602 取景；101705 只用 Role_F_17_Skin05 造型，参考同英雄 101704。103405 是霍普金斯，不能当作哈妮真源。
- leader 16:39 通过哈妮 idle 与两款形象；17:38 通过赛米拉 idle v3（leader_approval_1738.json）。赛米拉 v1/v2 拒用，FINAL 为眼嘴固定、发梢衣料微动的 v3。其余八动作各用本皮肤真源生成，已全部交付。
- 流程：已确认自己的立绘锚点→公司 GRFal 生成→真实 Alpha 去背→原生 SBS→同英雄整体取景校准→按现行 video_policy 输出 30fps→专用热区遮罩→离线命名/目录收集/解码与差分验收。细节和任务映射见 batch_plan.json、source_review_map.json、production_manifest.json。
- 循环检查只用于 idle。脚底刚性漂移用 RGB 鞋底图案配准；透明边缘的最底像素不是刚性脚底位置，不用它驱动补偿。修正对 RGB 与 Alpha 同步平移，首末不改位置。

## 当前证据与历史

- FINAL：payload/、batch_qa/、两款9支首中尾总览、批量完成_交付说明.md、payload_validation.json、offline_loading_paths.log、registered_foot_audit.json、mask_final_validation.json、native_alpha_audit.json。
- 实际提交/远端核验：repository_delivery.json（提交后生成）；master合入方案.md 保留原方案，最新执行见 master_MR_20261120/MR交付回执.json（!5939，未合）。
- 历史审样：samples/、review/、样片交审.md、sample_phase_status.json；旧片和旧状态仅作审样记录，不能替代 FINAL。Honey 样片 24fps 获批，入仓依现行策略为 30fps。
- 历史未采用处理：history_24fps_payload/、history_before_foot_stabilization/、history_alpha_endpoint_stabilization/；所有源片和过程文件保留，不删除。

离线检查不代表 Unity、AB/DLC 或真机验收；本轮未占共享 Unity。正式包需完成资源分支接入及资源包发布。
