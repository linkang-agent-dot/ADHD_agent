用户要求用真正 Claude 独立只读复核。请复核本轮 V7d 接入最终版，只读，不控制电脑、不写文件、不生成素材。
旧报告：C:\ADHD_agent\KB\产出-交互原型\X3_2026黑五钓鱼_20261111\claude-review\review-catch-v7d.md。
修复：先前录像首绘同步误差已改预热500ms后将现有8px标记从magenta变cyan，以单次小重绘同步，交付头部只裁掉setup、三竿无剪切。旧时间轴图已废弃。当前正确图 final-handoff-contact.jpg，不读旧clean-handoff-contact.jpg/warm-sync-contact.jpg。
路径根：C:\ADHD_agent\KB\产出-交互原型\X3_2026黑五钓鱼_20261111\reports\catch-v7d
请读 delivery-summary.json、results.json(可只读关键段)、source-pts.json、source-info.json、final-handoff-contact.jpg、clean-preview.png、frame26-measured.png。真实源无鱼V7d 35帧，26/24秒从(755,392)源坐标/(503.333,261.333)720舞台处出现本竿图鉴鱼。结尾4帧自带溶解，ended不再叠加。已48项断言通过。
旧三keyframe飞鱼顶点折角已改连续二次Bezier，以65个等距时间keyframes、linear easing，660ms，保留原落点。只看native.js的flyToBasket、playRodLift、motion.show相关片段，禁止读32MB内嵌index。
检查：1) 旧P1时间轴在最终图中是否闭环，起飞负.083/0/+.083序列与实际fish一致；2) 连续三竿归零/实际鱼/出水点/末尾零额外溶解；3) 飞行曲线是否速度连续且不越60pxHUD；4) 干净视频无右侧说明、GM仅录屏上下文隐藏，网页GM不删；5) 静态奖励提案仍未集成，此轮不提接入要求。
给出P0/P1是否存在、具体证据，保留剩余P2；不要把已被用户接受的竿梢0.83~1.25s出顶当阻塞。不要把源码24fps等同60fps或声称全页性能达标。