from pathlib import Path
import json,re
from PIL import Image
D=Path('成品');W=Path('过程');G=W/'gpt'
report=Path('报告.md')
if report.exists() and '停止记录' in report.read_text('utf8'):raise RuntimeError('GRFal stopped')
txt="""# 极光圣夜馆 · 2026 圣诞拜访礼包

[斜视渲染](成品/render_28_28.png)　[正面](成品/render_0_0.png)　[墙柱拼接](成品/render_tavern.png)　[四套对照](成品/render_vs.png)　[2D 陈列](过程/ui_review.png)　[Blender 工程](成品/Skin16.blend)

新模型由 Blender 4.2.3 后台从顶点、截面和曲线构建。Skin06、10、13 只进对照场景，Skin15 未参与建模或贴图。按[原概念图](概念/house_0_1254x1254.png)把船艏式双翘檐、玻璃穹顶、金星、冰晶舵轮、弧窗、拱门和门前两组树与礼盒做成立体部件。窗内烛火、门扇把手和松针细节直接画在 GPT 纹理里。图标 3 取校准斜视渲染的原生 alpha。地板和墙纸沿用获准复用的上一轮 GPT 原图，按原版无缝处理结果入包。

## FBX 回读

[probe_bbox 原始结果](过程/probe_bbox.txt)与[精确顶点包围盒](过程/probe.json)。下表单位为米，分别在 Blender 空场景读取导出的 FBX。三角面以回读后的 loop_triangles 为准。坐标为 Z 向上、正面 +Y。

| 文件 | 实测三角面 / 预算 | X | Y | Z |
|---|---:|---|---|---|
"""
stats=json.loads((W/'probe.json').read_text('utf8'))
for part,limit in [('Door',6000),('Wall',600),('Column',800)]:
 name='Furniture_'+part+'_Skin16';q=stats[name];a,b=q['bbox']
 txt+='| ['+name+'.fbx](成品/'+name+'.fbx) | '+str(q['tri'])+' / '+str(limit)+' | '+' | '.join(f'{x or 0:g} 至 {y:g}' for x,y in zip(a,b))+' |\n'
txt+="""
每件一个 Mesh、一个材质槽、一套 UV，物体名和网格名均等于文件主名。三件零退化三角面。导出使用 -Z forward、Y up、FBX_SCALE_UNITS。墙柱两个 FBX 分别写入同一材质名称，同时导入 Blender 时重名材质会自动加数字后缀。工程已内嵌两张 1024 方图，可离线看。工程中墙柱为展示做了平移，导出时三件原点各自在地面中心附近。

[门图集](成品/Furniture_Door_Skin16.png)及[墙柱共用图集](成品/Furniture_Wall_Column_Skin16.png)取自下面四格材质原稿。按 4×4 分区，UV 留出内缩间距。门使用第一至第四组，墙柱替换其中暖窗、木门、冰晶、木纹格为圆窗、罗盘板、冰石、柱槽。Unity 仅需各自对应的一张 _BaseMap。渲染用同一贴图给自发光托底，仅用于模拟预览。

## 校验与限制

- 成品目录含 3 个 FBX、1 个 blend、14 张 PNG。逐个检查 PNG 规格，5 张透明 UI 的四角 alpha 全 0。背景 RGB 不透明。地板和墙纸对边完全相同，见[地板平铺](过程/tile_Furniture_Floor_15.png)与[墙纸平铺](过程/tile_Furniture_wallpaper_Base_15.png)。
- 28° 水平与 28° 俯视沿用旧案正交机位。正面为 0° / 0°。新旧均为 Standard、Emission 1、Sun 3、World 1，套用旧案 tone_match.py 和 tone_lut_unity_tavern.npy。对比图统一机位，裁掉透明留白后分别适配展示框，不能据此比较绝对高度。
- 拼接实测布局为门中心 0，柱中心 ±3.56 和 ±10.70，右墙中心 7.12、14.26，左墙中心 −7.14、−14.28。墙本地中心偏移 0.01 米已计入。门体接面 ±3.04，翘角最宽 ±3.08227，超出接面的部分高于柱帽。左右接缝特写未见露底或可见穿插。拼接图内部横带 x=125…3319、y=460…535 无透明孔。仅覆盖所示直墙，不代表 Unity 拐角或不同预制体偏移也验证过。
- 低模取舍包括翘角卷尖和冰凌略有棱角，穹顶栅格与松针在小图下较密。灯光由贴图表现，未另做动画或夜灯。新门为整块静态装饰，双开门没有分离的可动扇。
- 本轮没有开 Unity。接入时保留 FBX 根的 270° X 轴换向，不要把嵌套实例旋转清零。预制体中显式绑定材质并核对层 19，别只依赖 meta 的 externalObjects。实际游戏光照、消隐与角色通行尚待实机确认。

## GRFal 记录

模型名为实际提交给 generate_image 的 model 参数。每张图只请求一张。下列 prompt 由提交时记录原样写入。remove_background 是独立的图像处理工具，使用对应原图作为 image_paths，无文本 prompt。平台内部路由版本可能变化。

"""
tasks=[('metals','蓝瓦、银、缎金、雪'),('front','暖窗、木门、蓝木、琉璃'),('detail','雪徽、旗、松针、礼盒'),('stone','白石、腰线、冰晶、胡桃木'),('wall','墙柱专用四格'),('floor','Furniture_Floor_15.png · 上轮'),('paper','Furniture_wallpaper_Base_15.png · 上轮'),('bg','img_Activity_xmas26_visit_bg.png'),('pack','img_Activity_xmas26_visit_pack.png'),('flooricon','icon_jiaju_xmas26_1.png'),('papericon','icon_jiaju_xmas26_2.png'),('invite','icon_global_xmas26_invitation.png')]
for n,title in tasks:
 j=json.loads((G/(n+'.json')).read_text('utf8'));orig=G/Path(j['files'][0]).name
 txt+=f"### {title}\n\n- GPT 任务 `{j['id']}`，模型 `{j['model']}`，[原图]({orig.as_posix()})\n"
 if j['refs']:txt+='- 输入依次为 '+'、'.join(Path(f).name for f in j['refs'])+'\n'
 cut=G/('cut_'+n+'.json')
 if cut.exists():
    c=json.loads(cut.read_text('utf8'))
    txt+=f"- 去底任务 `{c['id']}`，[透明原图]({Path(c['files'][0]).as_posix()})\n"
 txt+='\n> '+j['prompt']+'\n\n'
txt+='### icon_jiaju_xmas26_3.png 与渲染图\n\n门头图标直接缩放 render_28_28.png 的透明主体。四张渲染展示图由 Blender 和对比排版生成，无独立 GPT 任务或 prompt。\n'
for f in re.findall(r'\]\(([^)]+)\)',txt):assert Path(f).is_file(),f
report.write_text(txt,encoding='utf8')
print('Report links',len(re.findall(r'\]\(([^)]+)\)',txt)))
