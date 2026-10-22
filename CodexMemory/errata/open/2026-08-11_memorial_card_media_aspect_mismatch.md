# 纪念卡静态图与动态视频未统一纵横比

- 日期：2026-08-11
- 任务：X3 纪念卡升级静态/动态卡面功能验收
- 现象：用户指出静态卡人物比例被压缩，动态卡面边缘被裁切。
- 根因：测试资源的 PNG/MP4 源比例与现有卡面 Img Rect 不一致，播放和图片显示沿用了铺满容器策略，分别产生拉伸与裁切。
- 处理：读取三方真实比例与播放器缩放模式，统一到同一可视框的完整显示策略；不改卡片外框。
- 纠错：首次仅把 Unity VideoPlayer 改为 `FitInside`，实际 QuickPlayer 仍以 `EnvelopeParent` 裁切；第二次改 `QuickPlayer.aspectMode=FitInParent` 后，用户复核仍指出老问题存在。说明只改枚举不足，必须读取运行态 RawImage/AspectRatioFitter 最终尺寸与素材编码的有效画面比例再修。
- 纠错：替换新第一卡面后重新打开详情，旧动态层仍为 active，造成新静态卡框与旧视频画面叠在一起。根因是同卡重开时 `mUseDynamic` 未重置；修正为 OnShown 固定恢复“已选卡面的静态态”，OnHidden 继续强制停播。
- 再纠错：重置后运行态已证明 `videoActive=False`，但画面中的多条竖框线仍在。说明“叠层”判断错误，异常实际烤在新生成 PNG 内：AI 除外框外又生成了内部竖向套框。该图标记作废，重出时硬约束仅一圈外框、禁止内部竖线/分栏/套框。
- 动态根因补充：`Image.preserveAspect` 只改变静态 Sprite 的绘制区域，不改变 `Img` 自身 RectTransform；VideoRoot 原先仍拉伸铺满 768×1043 的旧容器，导致动态与静态可视框宽度不一致。修正为每次 ApplyTestFace 后按 Sprite 真实比例计算 VideoRoot 的 contain 尺寸，再由 QuickPlayer 在该区域内 FitInParent。
- 运行态最终证据：VideoRoot 已为 692.6×1043，但 active AVPro DisplayUGUI 仍是 `ScaleAndCrop`。原因是先设置 ScaleToFit、随后 `PlayEmbedVideo` 又按播放器默认值覆盖；修正为播放调用完成后再写 `ScaleToFit`，以最终 active display 状态为准。
- 状态：open
