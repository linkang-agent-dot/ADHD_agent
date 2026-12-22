# leader 17:55第二轮补验 · 当前优先入口

新版92.8秒连续MP4包含弹窗/页签的中文、德语、俄语各停留，完整28秒换装接舞与双入口预览返回。两片全片解码exit0；实际采样约25.1fps、输出30fps；不作真机性能结论。

## 本轮新增修正
- 鉴赏证从裸图改为与宝箱/钻石相同ItemUnitView，保留各自图标品质底框；三格统一尺寸、数量位置，证书明确x1。证书使用专用权益气泡，没有伪造库存道具。真实Raycast首命中Img_quality后可打开“价值$19.99/21天重计”的原提示。
- 页签加赠栏改跟随预览按钮定位：预览下缘398、加赠上缘434，净空36；替代旧底部对齐导致约557空档。CN/DE/RU实际均36。
- 上轮已修的单行缩字、视频左上金底黑字标签、纯视频/标题独立区域保留；两入口6态均单行量宽入框。剩余购买次数不显示；加赠只图标及数量，不加说明文字。

## 价格事实（不是只换字）
4,999+金条来自服务端purchaseMode=2（金砖商店模式），并非Editor特例；真机处于金砖模式也显示4,999并走金砖购买。代码链：PayMeta.IsGoldBrickMode → UIHelper.GetGiftFormattedPriceByPrice → UIBtnPurchase.Refresh 与 GiftMeta.ReqBuyGift，显示和支付模式一致。
本轮通过原生RequestSwitchShopMode切至现金mode=1，服务端18:28:23 ChangePurchaseModeReq/Ack errCode0及ChangeShopMode日志已存server_cash_mode_focused.log；实际UI显示$49.99且金砖图标关闭。没有ForceCashDisplay伪装美元、没有改全局支付逻辑；未购买未发奖。
现金价格来源Pack.Price=116 → CPackPrice.Dollar=4999。Editor无SDK商店价时显示USD后备$49.99；真机现金模式取SDK本地化商店价。Editor现金下单走调试BuyGiftReq、不是实际扣款；本轮没有点购买。
500由UIBtnPurchase.RefreshIntegralDisplay/GetRechargePoint显示为TaskType900/902累充积分，不是VIP点；按用户待定要求保留且未遮挡。若业务要本礼包绕过账号金砖模式、强制仅现金，属于支付路由策略，不能仅强制美元文案；本轮保持现役真实双模式。

## 验证与版本
6态显示、4次预览/返回首命中、证书首命中/即时气泡通过；两个程序集exit0，GUI inspect/finish/complete通过。气泡默认10秒自动关闭，须即时检查，不在多次工具往返后把自动关闭误判成点击失效。
本轮3文件已镜像main/礼包WT，当前尚未提交，基线MR4801/c669e207。补丁与源码快照供MR owner追加。旧114秒片证明上一版，不能代表本轮证书格与间距；本目录优先。正式数值/GSheet/DLC/真实支付不在本轮UI验收范围，人物手办质感属源视频另项。

## 换皮 / 接管
保留同一ItemUnitView格与数量布局、单行翻译后量宽、视频9:16和首帧封面、现役支付模式。替换片源/皮肤/翻译key/赠品数量后重验格数和长文本。权益格仅表现权限，不伪造物品ID，点击沿用权益说明。
