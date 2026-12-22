from pathlib import Path
W=Path('过程')
def original(n):return (Path('_v1_实心门')/W/n).read_text('utf-8-sig')
a=original('audit.py')
a=a.replace(" print('Wall span interior alpha',a[460:536,125:3320].min())\n assert (a[460:536,125:3320]>0).all()", """ span=a[460:536,125:3320]
 assert (span[:,:1515]>0).all() and (span[:,1695:]>0).all()
 assert (a[460:536,1675:1780]==0).all()
 print('Side spans opaque and open arch transparent')
 lines=(W/'gap.txt').read_text('utf8').splitlines()
 result={float(s.split()[0]):s.split()[1] for s in [r[2:].strip() for r in lines if r.startswith('x=')]}
 for x in [0.,.3,.5,.6,.7]:assert result[x][:21]=='.'*21
 print('gap.py five columns passed')""")
(W/'audit.py').write_text(a,'utf8')
s=original('report.py')
s=s.replace('窗内烛火、门扇把手和松针细节直接画在 GPT 纹理里。图标 3 取校准斜视渲染的原生 alpha。','窗内烛火和松针细节直接画在 GPT 纹理里。图标 3 以开洞后的斜视渲染为参考，门内暖光仅出现在 2D 展示图。')
s=s.replace('新门为整块静态装饰，双开门没有分离的可动扇。','开口贯穿前后，模型不包含门扇和室内背板。门图集保留原木门素材格以免其余 UV 变动，门体没有引用该格。')
s=s.replace('拼接图内部横带 x=125…3319、y=460…535 无透明孔。','拼接图 y=460…535 上，左右墙体 x=125…1639 和 x=1820…3319 无透明孔，门洞中部 x=1675…1779 全透明。')
s=s.replace("('bg','img_","('openbg','img_").replace("('pack','img_","('openpack','img_").replace("('flooricon','icon_", "('openhouse','icon_jiaju_xmas26_3.png'),('flooricon','icon_")
s=s.replace('### icon_jiaju_xmas26_3.png 与渲染图','### 渲染图').replace('门头图标直接缩放 render_28_28.png 的透明主体。','')
s=s.replace('## FBX 回读','''## 开洞修订 · FBX 射线复查

原版归档在 [_v1_实心门](_v1_实心门/报告.md)。移除门扇和后方贯通墙芯，左右墙脚与腰线断开，中央铺板顶面 z=0.040 m。树和礼盒外移，舵轮缩小并上提。两侧门框带蓝木内衬，椭圆拱券下沿补了连续的厚度面。保留同材质图集。

用原始 [gap.py](gap.py) 从 +Y 对成品目录重新导入的 FBX 发射射线。各行从左至右为 z=0.1 到 4.5，每格 0.1 m，点表示畅通，井号表示命中。x=0、0.3、0.5、0.6、0.7 前 21 格全部为点。x=0.8 处有门框柱脚和柱头，该列在要求范围以外。

```text
GAP_OUTPUT
```

另用 [clearance.py](过程/clearance.py) 加密测试 ±0.75 m 宽度内的通道。从 z=0.051 m 起，以 0.01 m 采样到 2.091 m，再测 2.1 m。共 31,106 条射线，0 命中。该通道体积与所有三角面的包围盒也完全分离。中心首个命中 z=2.363 m，左右 x=±0.75 m 处 z=2.191 m。扣除 4 cm 木地面后，两侧仍有约 2.15 m 净高。进深内 50 个侧壁点和 25 个拱底点均有朝内的表面。[详细输出](过程/clearance.txt)

## FBX 回读''')
s=s.replace('for f in re.findall(','''txt=txt.replace('GAP_OUTPUT',(W/'gap.txt').read_text('utf-8-sig').strip())
for f in re.findall(''')
(W/'report.py').write_text(s,'utf8')
a=original('layout.py')
b=a.index(" if n=='house':");c=a.index(" out=",b)
a=a[:b]+""" key={'bg':'openbg','house':'cut_openhouse','pack':'cut_openpack'}.get(n,'cut_'+n)
 src=Path(json.loads((W/'gpt'/(key+'.json')).read_text('utf8'))['files'][0])
"""+a[c:]
a=a[:a.index('    sky=a.crop')]+a[a.index(' else:\n    assert',a.index('    sky=a.crop')):]
(W/'layout.py').write_text(a,'utf8')
