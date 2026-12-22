> 最新用户修正：鱼竿已恢复原整页美术，性能只修两处同步PNG编码。当前SHA `a1a71d517fc1df4bc3d1c4015e2fbc6fce237110f4ad1604eec67dec11c97c9e`，新干净片73.60秒。以[性能与鱼竿收口](performance-recheck/收口报告.md)为准（根目录文件请按reports/x3-subviews/performance-recheck/收口报告.md定位）；下文旧SHA/时长仅历史。

# 钓鱼大师网页 · 唯一入口

打开 [index.html](index.html)。当前只保留钓鱼大师，图片/字体/视频全内嵌，可单独转发。

最新交付：[子界面对齐、连续录屏、时间点与剩余清单](reports/x3-subviews/交付与剩余清单.md)；[逐界面X3参照/改法](reports/x3-subviews/子界面对齐总表.md)。当前SHA `177dbc7f0fd31c4f912f4b72c92e40140a46cfe907a7d5852653dcc30b05dbb7`。

保留用户批准的after结算、正式A渔夫猪、V7d无鱼拉线、甲板鱼篓、X3摆钩和0.17秒定稿短溶解。三档猪业务已定，不再等待单/三档确认。

当前唯一源码：revision-v2/native.js、native.css、reward.js、reward_modules.py、x3_views.js、x3_views.css、x3_view_modules.py、x3-model.json、app_v2.html、build_v2.py。构建 `python -X utf8 revision-v2/build_v2.py --only-delivery`。不要从根目录旧build或index-v2.html恢复历史版本。

## 决策与复刻入口

X3子页用选美参考页原生九宫格/标题/关闭/页签/按钮，道具格用冻结DK图和P2Burbank；图鉴/结算仍为整块原子位图，只在完整数据模块里绑定状态。数据真源冻结f6c7136e730，三档猪采用11-10用户已定方案；旧单罐与piggy_mock不是目标基线。

后续Unity复刻先读本轮总表、source-index.json/config-proof.json和inspection.json，再读对应frozen/code，不用猜视觉/业务。换皮只替换正式A图/底座、同名DK切图和配置数据；视频与关键时间、篮口锚点、状态规则属于骨，不能按皮随意改。

FINAL：index.html、reports/x3-subviews及其最新干净MP4。历史：reports/master-only、piggy-native、legend-weather-fix、reward-runtime-v1等仍保留取证，旧指纹/录像不证明当前构建。完整旧README保留于reports/x3-subviews/README-before-x3-subviews.md。

用户16:05裁定：抛竿及待机→咬钩连续演出不做，保持现状，不再向c6派片。
