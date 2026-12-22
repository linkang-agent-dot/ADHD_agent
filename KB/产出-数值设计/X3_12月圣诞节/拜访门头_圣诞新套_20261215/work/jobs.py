from gr import *
style='高预算航海SLG的圣诞活动美术，精致半写实手绘、锐利清晰的彩色倒角，深海蓝珐琅、银白雕花包边、通透青蓝水晶和极光紫，强烈冷暖对比，非照片非扁平卡通。无文字数字logo水印。'
building='极光圣夜馆是一座宽而低的海港酒馆，一艘冰蓝古帆船的船尾改建成圆弧形吧台立面。两头上翘的弧形船舷托住双层覆雪蓝瓦弯顶，中央矮圆形观星穹顶顶端北极星，中央大圆形银舵轮镶六枝冰花徽记，正下方双扇圆拱木门，两旁各一扇宽大的多格弧面暖金海景凸窗，深蓝木板上有银色铆钉和竖向冰晶，屋檐下垂雪花燕尾旗、冰凌、银铃和小串灯，门旁两棵小圣诞树、少量红果礼物。绝对禁止三角山墙、卷草、四扇尖拱窗、红毯、护栏、金属围挡、商店购物袋。'
def job(n):
 if n=='bg':submit(n,style+building+'竖版9:16游戏活动背景插画，严格正面平视，完整建筑紧贴上部，横向占画宽88%，顶星在画面高4%，台阶底不超过画面高39%。夜空青紫极光，细雪，远处港湾帆影。下方整整60%只画空旷蓝黑结冰码头地面，微弱金色灯光倒影很快向深海军蓝渐暗虚化，留给UI，禁止任何前景物品、边框或UI。',ar='9:16')

 if n in ['door','wall']:
    uv='EDIT the attached square UV texture atlas directly, pixel-registered 1:1. This is an unwrapped 3D diffuse map. Trace EXACT boundaries of every single UV island. Keep every object, orientation, empty gutter, strip, notch, size, and position fixed; never rearrange or straighten. Edge to edge square. Do NOT draw a building, no mockup. Surface painting only. '+style+'极光圣夜馆，冰雪圣诞船舱酒馆。将米褐材料变为深海蓝上漆橡木和青蓝冰晶嵌板，银白镶条、镜面青紫渐变高光、精雕六枝雪花与冰霜边沿，金色块变为抛光银，保留深暗接缝和体积感。所有原本的红白蓝字母旗、星条图案、三角旗就地替换成深蓝渐变布面银边六枝白雪花，绝无字母或美国国旗，不能改变旗帜形状。窗玻璃亮琥珀金色，窗内柔和灯火。'
    detail='左下横向拱窗朝右，不能转正。中下竖门板、右下矩形窗格、右上三角屋檐原位，屋檐内部卷纹改为冰晶羽状浮雕。右上两排共八面燕尾旗及下面三旗，旗尖方向逐一照原图。' if n=='door' else '最左四个横放的尖窗全部朝左，各自的横向窗框保持不动。中央纵向柱线连续贯通。右上柱头、右侧的三枚三角旗、右下四分之一圆形扇旗位置严格固定。'
    submit(n,uv+detail,['ref/Furniture_'+('Door' if n=='door' else 'Wall_Column')+'_Skin06.png'])
 if n=='floor':submit(n,style+'Orthographic seamless tileable albedo map. 极光圣夜馆室内地面，一块完整方形海蓝晶石地砖，深蓝细碎天然石纹有内透极光。薄薄的银色内嵌金属边框距四周约6%，外圈留同质海蓝石材以便连续平铺。正中直径占55%的精致八向航海罗盘，中心是六角通透浅青雪晶。四角小银星，雕刻清晰，对称，高级华丽且有大片深蓝留白。无透视、无侧面、无场景、无外阴影，四边满版可无缝重复。')
 if n=='paper':submit(n,style+'Seamless repeatable square wallpaper texture full bleed, strict orthographic. 极光圣夜馆的高雅海军蓝织锦墙纸，整图2列×2排等距重复的细腻银蓝雪花菱形织纹，雪花之间连接极细的暗青色北极星、霜枝和冰晶流苏，克制且暗，低对比，丝绒质感。四边都在图案间隙以便无缝平铺，无边框无房间无透视无中心主标无展示架。')
 if n=='invite':submit(n,style+'单个精致手游道具图标：一封蓝色天鹅绒圣诞酒馆邀请函，信封正面微微顺时针斜放，占画布85%，厚实清晰。银色滚边刺绣，中央一枚通透青蓝六角冰雪花舵轮封印，银线流苏，侧面松叶红果、金色小铃和红丝带点缀。大轮廓强，缩小仍清楚，只有一个物件，完整不裁剪。纯白背景，无投影无文字。')
if __name__=='__main__':
 for n in sys.argv[1:]:job(n)
