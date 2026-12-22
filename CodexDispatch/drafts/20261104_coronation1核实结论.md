# LEADER_DISPATCH 2026-11-04 18:00 !5055 AI审查「coronation_1 未注册」leader 已核实——不阻塞
df11 现状：DK_video_siren_gold_tiamat_coronation_1 在 Path_Video（client/Assets/Res/Config/DisplayKey/Path_Video.asset，3处）和 Display_Video（第1719行）**都已登记**，AI 只看了 diff 附近的 1809 行所以误判；仅 tableResInfo.txt 白名单没有它。gdconfig/tsv 里**没有任何表引用 coronation_1**（用户 11-02 定的传奇版用 coronation_0/2/3/4 + idle_v5，_1 被 idle_v5 替代），所以运行时不会请求它，无业务影响。这是 df11 既存状态，不是合并引入。
处理：!5055 **不为此改动**，照常回合 df11 最新 tip 后交验收；在 MR 描述里写一句该结论即可。（孤儿 DK 清理以后另说。）
