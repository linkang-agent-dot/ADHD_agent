from pathlib import Path
p=Path('过程/report.py')
a=p.read_text('utf-8-sig')
a=a.replace('新模型由 Blender','[查看调暗前后](调暗前后.png)　[上一版归档](_v2_木板亮色/报告.md)\n\n本轮保留 A 版造型，单独删除 z=0 至 0.04 米的木板盒体，减少 12 个三角面，两侧台座、树、雪阶、礼盒与拱顶未改。\n\nGRADE_TABLE\n\n新模型由 Blender')
a=a.replace('按原版无缝处理结果入包','保留无缝处理后再按本轮方案调色').replace('中央铺板顶面 z=0.040 m','中央从地面起完全留空').replace('从 z=0.051 m 起，以 0.01 m 采样到 2.091 m，再测 2.1 m。共 31,106','从 z=0 起，以 0.01 m 采样到 2.1 m。共 31,861').replace('扣除 4 cm 木地面后，两侧仍有约 2.15 m 净高。','通行带内没有门槛或地板面。')
a=a.replace('另用 [clearance.py]', '''原脚本没有 z=0 行，下方为同一 FBX 从 z=0 到 2.1 m 的补测原文。每列 22 点全通，2.1 m 以上保留拱券。

```text
ZERO_GAP
```

另用 [clearance.py]''').replace('## GRFal 记录','## GRFal 原稿记录\n\n本次使用既有 GPT 原稿和遮罩，未重新生成素材。下方的历史提示词描述调色前的素材，不代表成品还包含木板。')
a=a.replace('for f in re.findall(','''table="""## 贴图与 2D 调色

按原 PNG 逐像素转 HSV，以平均 V、S 相对上一版的变化计量，透明图取两版 alpha 均不低于 128 的共同区域。门图集的暖窗、极光玻璃、雪花徽整格锁定，墙柱图集的暖窗核心、极光和雪徽也锁定。全保护像素 RGB 逐点相同。对蓝瓦、墙身及积雪分区调整，其余高光柔化过渡。图集亮度依据贴图原值，渲染只作展示。风格参照 Skin13 Unity 实渲和 Skin10 校准渲染，未找到 Skin10 Unity 原截图。

活动背景和礼包用原图冰面与暖光过渡替换木纹，图鉴 3 将伸出门外的木板区域改为透明。六张图同步调色。冰面与暖色反光位于 2D 画面内，3D 通道没有地面几何。

| 文件 | 明度降幅 | 饱和度降幅 |
|---|---:|---:|
"""
for key,(v,s,_) in json.loads((W/'hsv.json').read_text()).items():
 table+=f'| [{key}.png](成品/{key}.png) | {v:.2f}% | {s:.2f}% |\\n'
 assert 12<=v<=15 and 10<=s<=15
check=(W/'clearance.txt').read_text('utf-8-sig')
zero=[line for line in check.splitlines() if line.startswith('x=')]
assert len(zero)==4 and all(line.endswith('.'*22) for line in zero)
txt=txt.replace('GRADE_TABLE',table).replace('ZERO_GAP','\\n'.join(zero))
for f in re.findall(''')
p.write_text(a,'utf8')
