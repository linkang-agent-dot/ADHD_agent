# -*- coding: utf-8 -*-
"""
X3 节日美术单总览看板生成器（9-12月，四个月一页）
用法: python x3_art_ticket_board_gen.py
改状态/加单 = 直接改下面 DATA，重跑一条命令。
输出: KB\\产出-本地化与美术\\X3_9-12月美术单总览_<日期>.html（自包含单文件，无外部资源）
配套台账（编号真源）: KB\\产出-本地化与美术\\X3_9-12月美需缺口盘点_20260904.md
开单前必过: memory reference_x3_festival_art_type_checklist（20类清单）
"""
import io, os, re, base64, glob

# 图池（由 x3_art_board_imgpool.py 生成；命名 M##__序号__标签.jpg）
POOL = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\_美术单看板图池"


def load_pool():
    """扫图池 -> {单号: [(标签, dataURI), ...]}，按文件名里的序号排序"""
    d = {}
    for f in sorted(glob.glob(os.path.join(POOL, "*.jpg"))):
        name = os.path.splitext(os.path.basename(f))[0]
        parts = name.split("__")
        if len(parts) < 3:
            continue
        mid, seq, label = parts[0], parts[1], "__".join(parts[2:])
        b64 = base64.b64encode(open(f, "rb").read()).decode()
        d.setdefault(mid, []).append((seq, label, "data:image/jpeg;base64," + b64))
    for k in d:
        d[k].sort(key=lambda x: x[0])
    return d


IMGS = load_pool()


def pics(mid):
    """某单的缩略图条；无图返回占位"""
    lst = IMGS.get(mid)
    if not lst:
        return '<span class="nopic">—</span>'
    out = []
    for seq, label, uri in lst:
        out.append('<img class="tn" src="%s" alt="%s" title="%s" data-lbl="%s · %s">'
                   % (uri, label, label, mid, label))
    return '<div class="thumbs">%s</div>' % "".join(out)

STAMP = "20260904"
OUT = r"C:\ADHD_agent\KB\产出-本地化与美术\X3_9-12月美术单总览_%s.html" % STAMP

# 归属: art=提给美术组 / ai=AI管线自产
# 状态: done / inart(在美术手里) / wip(进行中) / todo(未提单) / block(卡住) / drop(不做) / hold(挂起等前置)
DATA = [
 dict(month="9月 · 周年狂欢", key="sep",
      d0="D0 = 09-04（4 周，节末 10-01）",
      ddl="美需 DDL 已过（8-26）· 状态口径来自 08-24~09-01 台账，D0 已开、部分需复核",
      rows=[
  ("M40","主城皮肤 · 二周年普通档","P2 海盗船 `PirateSkin2026Lv1` 搬运；外圈随机走量 $19.99","art","block","美需已提；🔴外显本体未建 ID——Skin 表只有 1012＝去年那张"),
  ("M41","主城皮肤 · 二周年高级档","`PirateSkin2026Lv2`；内圈固定收鲸 $99.99","art","block","⚠️美需只写了「只出 1 档」，**双档口径待补**。死线 09-18 W3 切池"),
  ("M42","海盗主题门头三件套","横梁（船首拱门）／地板（甲板+缆绳）／墙纸（藏宝海图）＋256 图标","art","inart","9 月美需②已提"),
  ("M43","鲨鱼装饰物","蓝色鲨鱼主体＋金球＋石座，单件 3D 装饰","art","todo","候选搬运源待确认：直接搬／周年换色／换件"),
  ("M44","周年行军特效 · 航迹","—","art","drop","⛔块A 已否决新建，改走复用 15093 庆典航迹＋15170／15165 榜奖"),
  ("M45","英雄皮 · 凌霜「鎏金纪年夜宴礼服」","$99.99 至尊档：武打女将首穿夜宴礼服，刺绣密度＋多层纱","ai","done","首帧／落库／至尊互动背景全齐"),
  ("M46","英雄皮 · 赛米拉「海盗船长盛宴礼服」","$19.99：船长礼服外套＋金肩章绶带，深蓝黑＋香槟金","ai","block","已落表 push；🔴任务书写的 101703 不存在（外显本体未建 ID）"),
  ("M47","英雄皮 · 柳柳「一周年盛宴礼服」","W3 池切换主推","ai","done",""),
  ("M48","英雄皮 · 玛琳娜（史诗礼包第二款）","$39.99 史诗礼包 ×2 的另一款；X3 首例史诗标签＋0 战力","ai","done","美术 8 件已落库，DK 8/8 绿"),
  ("M49","海妖皮 · 提亚马特「紫黑海盗」","人形＋**海兽**＋**拖尾光效**＋剧情 CG＋待机首帧","ai","done","FINAL 发出包已交；海兽／拖尾必拆两份 prefab；🔴周年进包口径**已剔除海妖皮肤**"),
  ("M50","至尊套装组件图标 ×3","高级皮肤／主题头像框／至尊头衔 三件组件，256×256","ai","done","已接入，绿边已清"),
  ("M51","至尊互动界面背景","1000×1600 RGB，凌霜至尊互动 CG 独立底图","ai","done","新列 `DK_InteractBackground`，空值回退 `DK_Background`"),
  ("M52","至尊头像框","与礼服同源的金线纱纹环","ai","done",""),
  ("M53","头衔框 ×2","凌霜「星辉之冠」／柳柳「盛宴之冠」，752×192","ai","done","☠头衔＝框 752×192 ＋道具图标 256×256 **两张两规格**"),
  ("M54","皮肤展示视频 ＋ SBS 导出","每款皮 1 支；$19.99 偏静态／$99.99 完整表演","ai","done","弹窗／文案／图标／SBS 已修（c6aa8cdd）"),
  ("M55","道具图标批次 5 张","庆典钥匙／纪念勋章／寻宝券／邀请函／星辉之冠，256×256","ai","done","FINAL，5/5 四角 alpha=0"),
  ("M56","万能互动信物图标","Item 1230","ai","done",""),
  ("M57","纪念卡道具小图标 ×3","卡 85 星海私宴／87 周年私誓／90 月下定心，从大卡面派生","ai","done","工具 `x3_card_item_icon_derive.py`"),
  ("M58","纪念卡卡面 ＋ 动态视频","face1／face2 双卡面","ai","wip","🟠凌霜缺 face2（`frost_t2_face2_dynamic.mp4`）"),
  ("M59","活动入口 HUD 图标 12 组","124×136：巡航 hub／珍宝集市／巡游集市／拼图／巡游BP／外圈内圈／扭蛋／签到／连锁／星光集结／大富翁","ai","wip","08-24 记待出；D0 已开，**需复核实际到位数**"),
  ("M60","特殊 BP 背景 · 星光集结","照马戏 `star_rally_bg` 同槽位","ai","wip","☠BP 背景是 540×**500**，给 540×960 会被硬拉伸"),
  ("M61","大富翁棋盘背景 ×4 期 ＋ 岛屿件 ×5","W1 凌霜／W2 赛米拉／W3 柳柳／W4 海盗","ai","done","W4 海盗 FINAL（09-01 按版式重出 v2）；W1-W3 复用现网真件"),
  ("M62","大富翁棋子模型","`DK_RoleMedel`，3D prefab 非跑图","ai","wip","四期都用通用 `DK_Role_Bunny`"),
  ("M63","块B 四个活动背景","累充／进度／许愿池／抢购，540×500","ai","done","已注册"),
  ("M64","许愿池喷泉主体","369×512","ai","done",""),
  ("M65","周年入口框架五件","ActvGroup 148 边框＋页签","ai","done","去年 1 周年那套（暖木彩旗＋蛋糕）已换新"),
  ("M66","拜访三件","icon 124×136／bg 540×500／pack","ai","hold","⏸️等 M42 海盗门头家具资源"),
  ("M67","活动包装换皮批次","约 16–22 个沿用活动（内外圈／开箱／扭蛋／抢购／签到…）","ai","wip",""),
  ("M68","礼包 banner／tab／主视觉批次","按档位数量出，预留文案+价格位","ai","wip",""),
  ("M69","周年动态表情","无角色星辉徽记；`Emoticons260`／`Item15477` → 补 3 组 `81325` 空外显位","ai","wip","独立于静态表情的另一条链"),
  ("M70","W4 海盗纪念卡","—","ai","block","⛔外显本体未建 ID；卡号要按 `origin/dev` 现查（84-90 已占）"),
  ("M71","W4 海盗主题皮","—","art","block","⛔外显本体未建 ID"),
      ]),
 dict(month="10月 · 万圣节", key="oct",
      d0="D0 = 10-13（09-04 拍板）· W1 10-13~10-19 ／ W2 10-20~10-26 ／ W3 10-27~11-02（正日 10-31 = D18）",
      ddl="美需 DDL 9-30 · ⚠️切换日从周五变周二；节日期跨月 2 天（D19／D20 收入记进 11 月）",
      rows=[
  ("M01","主城皮肤套装 · 首期","5 部位（基础主城／高级主城／组件1／组件2／主城特效）＋终极套装效果","art","done","✅已搬完（09-04）。源图读出来是 P2 蓝白科技／战机风 ⇒ 首期＝**搬原皮，不出万圣新图**"),
  ("M02","行军特效「南瓜恶作剧」","南瓜飞行载体＋紫红环形能量＋绿紫拖尾＋蝙蝠粒子＋末端星芒","art","done","✅已搬完（09-04）"),
  ("M03","城市装饰「南瓜马车」1~3 星","同一件装饰的三个升级外观，三个星级都要","art","done","✅已搬完（09-04）"),
  ("M04","万圣节门头套装","门／柱／墙成套，万圣主题","art","inart","⏳**唯一还在美术手里的单**，DDL 9-30；本月唯一非搬运项"),
  ("M05","英雄皮 · 阿迪娜「万圣稻草人新娘」","$19.99：麦秸粗麻缝线＋南瓜灯冠＋破纱裙","ai","wip","首帧已出，待落库"),
  ("M06","英雄皮 · 夜玫瑰「万圣橙金礼服」","$99.99 红色新品质档：橙金多层纱＋眼罩当假面，玫瑰改琥珀橙","ai","wip","首帧已出；**互动配套 6 底图＋12 视频＋6 热区遮罩产没产待确认**（功能单已提前完成）"),
  ("M07","活动包装 · 万圣三活动换皮","挖孔／开箱／内外圈 各一套","ai","todo",""),
  ("M08","万圣头像框 ＋ 夜玫瑰专属框","南瓜灯枯枝环（节日款）／琥珀玫瑰古金烛台环（专属）","ai","todo",""),
  ("M09","万圣头衔 ＋ 聊天表情一套","「万圣假面」橙金底暗紫边／南瓜鬼脸·蝙蝠·举杯","ai","todo","☠头衔要两张两规格"),
  ("M10","三阶礼包主视觉／tab 图","长桌烛光与南瓜堆，留价格文案位","ai","todo",""),
  ("M11","头像补位","现状 15 款 vs 头像框 96 款，同界面两个位严重不对称","ai","todo","规划挂「建议·2d」，从 7 月挂到现在"),
  ("M12","家具皮肤三档","青铜／白银／黄金（X3 已跑通的同外显分品质先例）","art","todo","○建议项，做不做待拍"),
  ("—","节日卡册卡面批次","—","ai","drop","⛔不做：09-04 拍板走联盟总动员·节日版"),
      ]),
 dict(month="11月 · 黑五 ＋ 感恩节（双主题）", key="nov",
      d0="D0 待定",
      ddl="美需 DDL ~10-31（3D 件建议与 12 月批同提，美术产能是共享的）",
      rows=[
  ("M13","钓鱼主城皮肤","钓鱼玩法的大奖载体，整岛 3D（Lv1 木质朴素／Lv2 蓝金华丽）","art","todo","✅源已定位＋参考图已归档（09-04）：`E:\P2\...\CityBuildingNew\FishingSkin2025\` 全套在本机，FBX×2档＋High/Low 双套贴图＋prefab＋官方 ICON×2 约 165MB。**源天然双档**⇒双档待拍基本自解。参考图 `KB\产出-本地化与美术\X3\钓鱼主城皮肤\refs\`"),
  ("M14","主城特效 · 一期（钓鱼线）","**青绿水波涟漪＋气泡＋水花**，地面环绕光效；X3 此前**没有这个外显位**","art","todo","✅**09-04 用户指定源图已归档**（见参考图第 1 张）。主题正好配 11 月钓鱼线。第 2 张是同族规格锚＝套装部位 5。⚠️用户口述为「行军特效」，但图是**主城特效**（地面光效）而非队伍拖尾——按主城特效开单，若确实要行军拖尾需另找源"),
  ("M30","钓鱼门头三件套","门／柱／墙成套，钓鱼主题","art","todo","**09-04 新增**；元素池用户自己找"),
  ("M31","钓鱼装饰物 · 章鱼海盗宝箱","青绿章鱼戴海盗帽＋触手举弯刀＋坐金币宝箱，单件 3D","art","todo","🔄**09-04 改「搬运」**（原记新做），源图已归档（用户指定）。⚠️**源资源路径待定位**：本机 `E:\P2\...\Res\Map\Decorations\` 下没有这件（只有 Atlas/Materials/Vegetation/Watertower）⇒ 取源时按「章鱼／宝箱」在 P2 客户端搜或走 LFS 拉，**别按图重建模**"),
  ("M32","感恩节门头三件套","丰收拱门／秋叶木地板／丰收挂饰墙；暖棕＋南瓜橙＋麦金＋枫红","art","todo","**09-04 新增**，与 M30 是两套独立需求。✅**设计方向已出**（元素池＋三件建议＋配色，见美术执行单）。现网 13 套门头主题里**没有感恩节／丰收** ⇒ 确认是新增主题。⚠️必须与 10 月万圣门头错开（不用紫黑/鬼怪元素）"),
  ("M15","黑五英雄皮 · 限定＋史诗双档","史诗＝$49.99 钩子／限定＝顶奖","ai","todo","角色未定"),
  ("M35","黑五英雄皮 · 配套外显","专属头像框／专属头衔（框+道具图）／专属纪念卡／至尊套装组件图标×3／至尊互动背景 1000×1600／展示视频＋SBS","ai","todo","**建议开单**·横比周年得出：一款皮实带 6–8 件配套，只写「主稿」会漏排"),
  ("M16","海妖皮肤 · 二期","系统 9 月已建成，纯内容","ai","todo","基线＝提亚马特紫黑海盗；海兽／拖尾必拆两份 prefab"),
  ("M17","钓鱼玩法 UI 包装","界面／HUD／道具图标，搬 P2","ai","todo",""),
  ("M33","钓鱼玩法 道具图标批次","货币／门票／碎片，256×256 走 `Path_Item`","ai","todo","**建议开单**·新形式必有新货币，周年同位是 4 张货币图＋互动信物"),
  ("M34","入口 HUD 图标 ＋ 活动背景批次","钓鱼／联盟总动员／黑五双轨各一套：124×136 入口图标＋540×500 背景","ai","todo","**建议开单**·周年这类出了 12 组是量最大的一类，M17 只盖了钓鱼一个"),
  ("M36","感恩节主题包装","入口图标／背景／头衔／表情","ai","todo","**建议开单**·M32 已确认要感恩节门头 ⇒ 双主题月，不止一套门头"),
  ("M18","黑五双轨礼包 banner／tab","小额宽入口 ×3（$0.99–4.99）＋终极连锁","ai","todo",""),
  ("M19","联盟累充 入口与进度视觉","累充改联盟版","ai","todo","轻量"),
  ("M20","黑五头衔／表情／航迹轻量款","黑五款","ai","todo","⚠️①头衔＝框 752×192＋道具图标 256×256 **两张两规格** ②表情分**静态 icon** 与**动态表情**两条链"),
      ]),
 dict(month="12月 · 圣诞", key="dec",
      d0="D0 待定",
      ddl="美需 DDL ~11-30，但 3D 件体量最大 ⇒ 建议与 11 月批同提",
      rows=[
  ("M21","行军套装（5 部位＋终极效果）","**红黄飞鱼／潜艇造型载体**＋河豚组件；城市 2 格＋组件 3 格","art","todo","🔄**09-04 改口径：原「主城套装 2 期」改做行军套装**，源图已归档（用户指定）。⚠️①P2 侧每款只有 3 个 prefab（Lv1/Lv2/All）但界面 5 格，搬前先拆清 ②**X3 只有 10 月建的「主城」套装系统，行军套装能否复用待确认——不能则程序侧要新开发，12 月产能表里没这项** ③与 M38 单件行军模型关系待定（合并？还是 M38 当套装的一个部位？）④源资源路径待定位"),
  ("M22","圣诞主城皮肤 · 直售","节庆港湾方向（雪覆屋顶＋花环红缎＋码头圣诞树＋暖黄串灯）","art","drop","⛔**09-04 关闭：不做**（原改为自己设计，后一并关掉）。原口径：不搬 P2、我方自己设计（原推荐源 `ChristmasSkin2025` 作废）。工时按**新做**估；档数（含不含染色/璀璨档）待数值侧定；配色深绿＋正红＋雪白＋暖金，要与 M37 冷蓝法阵能搭"),
  ("M23","圣诞门头三件套","门／柱／墙成套，圣诞主题","art","drop","✅**09-04 查证：现网已有，本单不做**。`FurnitureSkin` 三件齐＋DK 全：横梁 `1001011`「圣诞庆典」(`DK_Furniture_Door/Column/Wall_Skin10`)／地板 `2001016`(`DK_FurnitureFloor_Christmas`)／墙纸 `3001012`(`DK_Wallpaper_Christmas`)，图标 `DK_icon_jiaju_Christmas01/02/03`，TC 1512。⚠️复用前开图看一眼风格搭不搭；要出第二套需另拍"),
  ("M37","主城特效 · 二期（圣诞款）","**蓝色能量法阵＋箭头符文＋雪花飘落＋光柱**，地面环绕光效","art","todo","✅**09-04 用户指定源图已归档**。系统在 11 月 M14 建成 ⇒ 本单**纯内容**，符合「系统摊一次、内容复用多次」。⚠️若用户本意是让 M24 行军特效用这张图，则本单撤销、图移给 M24"),
  ("M24","圣诞行军特效（航迹／拖尾）","队伍移动时的拖尾光效，`Item.使用效果类型=14`","art","drop","⛔**09-04 关闭：不做**。（原待定搬运 or 新做；与 M38 船体、M37 地面光效是三个不同位）"),
  ("M38","圣诞行军模型（船只装扮）","队伍在世界地图上的**船体 3D 模型**，圣诞款","art","drop","**09-04 用户补充**。⚠️与 M24 圣诞行军特效是**两个外显位**：本单＝船体模型（`Item.使用效果类型=9` 行军船皮），M24＝航迹／拖尾特效（类型 14 主城航迹）。规划矩阵里「船只装扮」一直挂在「○与航迹成套投放」下没单独开单，属漏项"),
  ("M25","圣诞英雄皮 · 限定＋史诗双档","结构定死，每月只换美术","ai","todo","配套外显参照 M35 的 6–8 件清单"),
  ("M26","圣诞海妖皮","系统第三次复用，纯内容","ai","todo",""),
  ("M27","猜酒杯玩法 UI 包装","新形式：界面／HUD／道具图标，搬 P2","ai","todo",""),
  ("M28","弹珠／挖孔 换皮包装","两个复用形式换圣诞主题","ai","todo",""),
  ("M29","圣诞头像／头衔／表情／装饰轻量款","圣诞款","ai","todo","○填投放日历最便宜的料"),
      ]),
]

PENDING = [
 ("10月","M04 门头套装能不能按 DDL 9-30 交","唯一还在美术手里的单","美术组"),
 ("10月","M06 夜玫瑰互动配套（6 底图＋12 视频＋6 遮罩）产没产","功能单已提前做完，美术件状态未知","linkang"),
 ("11月","M13 只剩「X3 侧要不要真上两个档位卖」","✅源天然双档、参考图已归档，资源侧无阻塞；剩商业决定","linkang"),
 ("11月","M14 主城特效搬 P2 哪一款","用户自己去挑源","linkang"),
 ("11月","M30 钓鱼门头三件套的元素池","用户自己找元素","linkang"),
 ("11月","11 月大富翁在不在","在＝每期一套棋盘背景 540×960 ＋ 5 张岛屿件 184×224","linkang"),
 ("11月","11 月有没有 BP／通行证","有＝要 BP 背景 540×**500**（别给 540×960）","linkang"),
 ("11月","11 月纪念卡真不投吗","矩阵里 11 月＝「—」、12 月才回来；纪念卡是在投位","linkang"),
 ("12月","M21 套装 2 期从哪款 P2 拼装套装换皮","需先确认 M01 搬的是哪款以排除","linkang"),
 ("12月","M23 圣诞门头三件套做不做","○建议项","linkang"),
 ("11月","要不要也出行军模型（船只装扮）","**09-04 用户定＝待定**；12 月已开 M38，11 月按对称性可能也要，先不开单","linkang"),
]

SUITS = [
 ("ScienceSkin2025","科技节套装 2025","贴图 24 ／ FBX 3 ／ 328 MB"),
 ("PlanetSkin2025","星球套装 25.10","贴图 24 ／ FBX 5 ／ 264 MB"),
 ("MonkeyKingSkin","周年悟空套装","贴图 12 ／ FBX 4 ／ 218 MB"),
 ("MarchCitySkin2026","坦克套装（文件夹名 March 是残留）","贴图 27 ／ FBX 3 ／ 347 MB"),
 ("Mayskin2026","巨龙套装（文件夹名 May 是残留）","贴图 11 ／ FBX 3 ／ 165 MB"),
 ("AugustSkin2026","爆裂鼓手套装（模型未拼装）","—"),
]

ST = {
 "done":  ("已完成","st-done"),
 "inart": ("在美术手里","st-inart"),
 "wip":   ("进行中","st-wip"),
 "todo":  ("未提单","st-todo"),
 "block": ("卡住","st-block"),
 "drop":  ("不做","st-drop"),
 "hold":  ("挂起·等前置","st-hold"),
}
OWN = {"art":("美术组","ow-art"), "ai":("AI 自产","ow-ai")}


def md(t):
    t = (t or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    return t


CSS = """<title>X3 9-12月美术单总览</title>
<style>
:root{--bg:#f6f7f9;--card:#fff;--ink:#1b1f26;--dim:#6b7280;--line:#e3e6ea;--acc:#2f6fdb}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font:14px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif;margin:0;padding:24px}
.wrap{max-width:1400px;margin:0 auto}
h1{font-size:24px;margin:0 0 4px}
.sub{color:var(--dim);font-size:13px;margin-bottom:18px}
.tabs{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px}
.tab{padding:9px 18px;border:1px solid var(--line);background:var(--card);border-radius:8px;cursor:pointer;font-weight:600;font-size:14px}
.tab.on{background:var(--acc);color:#fff;border-color:var(--acc)}
.tab .n{font-weight:400;opacity:.75;font-size:12px;margin-left:5px}
.filters{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:14px;font-size:13px}
.fb{padding:6px 13px;border:1px solid var(--line);background:var(--card);border-radius:20px;cursor:pointer}
.fb.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.pane{display:none}.pane.on{display:block}
.head{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin-bottom:14px}
.head h2{margin:0 0 6px;font-size:18px}
.head .meta{color:var(--dim);font-size:13px}
.stats{display:flex;gap:22px;flex-wrap:wrap;margin-top:10px;padding-top:10px;border-top:1px dashed var(--line)}
.stat b{font-size:19px}.stat span{color:var(--dim);font-size:12px;margin-left:4px}
.tbl{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.tw{overflow-x:auto}
th,td{padding:10px 12px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top;font-size:13px}
th{background:#eef1f5;font-weight:600;white-space:nowrap;font-size:12px;color:#4b5563}
tr:last-child td{border-bottom:0}
tr.art{background:#fffdf5}
tr.hide{display:none}
td.id{font-weight:700;white-space:nowrap;font-family:ui-monospace,Consolas,monospace}
td.nm{font-weight:600;min-width:150px}
td.th{min-width:230px;color:#374151}
td.rk{min-width:200px;color:var(--dim);font-size:12px}
.bdg{display:inline-block;padding:2px 9px;border-radius:20px;font-size:11px;font-weight:600;white-space:nowrap}
.st-done{background:#dcf5e4;color:#166534}.st-inart{background:#fde9c8;color:#92400e}
.st-wip{background:#dbeafe;color:#1e40af}.st-todo{background:#eceff3;color:#4b5563}
.st-block{background:#fde0e0;color:#991b1b}.st-drop{background:#ececec;color:#9ca3af;text-decoration:line-through}
.st-hold{background:#f3e8ff;color:#6b21a8}
.ow-art{background:#fff0cc;color:#8a5a00}.ow-ai{background:#e8eaf6;color:#3f4a8a}
code{background:#eef1f5;padding:1px 5px;border-radius:4px;font-size:12px;font-family:ui-monospace,Consolas,monospace}
.box{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;margin-top:16px}
.box h3{margin:0 0 10px;font-size:15px}
.note{background:#fff8e6;border-left:3px solid #e6a817;padding:10px 14px;border-radius:6px;margin-top:12px;font-size:13px}
.legend{color:var(--dim);font-size:12px;margin-top:10px}
td.pic{width:1%;white-space:nowrap}
.thumbs{display:flex;gap:4px;flex-wrap:wrap;max-width:150px}
.tn{width:42px;height:42px;object-fit:cover;border:1px solid var(--line);border-radius:5px;cursor:zoom-in;background:#fff;transition:transform .12s}
.tn:hover{transform:scale(1.12);border-color:var(--acc);position:relative;z-index:2}
.nopic{color:#c7ccd3}
#lb{position:fixed;inset:0;background:rgba(15,18,24,.88);display:none;align-items:center;justify-content:center;z-index:99;cursor:zoom-out;flex-direction:column;gap:14px;padding:24px}
#lb.on{display:flex}
#lb img{max-width:min(88vw,760px);max-height:78vh;border-radius:10px;box-shadow:0 12px 48px rgba(0,0,0,.5);background:#fff}
#lb .cap{color:#fff;font-size:14px;font-weight:600;text-align:center;max-width:80vw}
#lb .hint{color:#9aa3ad;font-size:12px}
</style>
"""

JS = """<script>
document.querySelectorAll('.tab').forEach(function(t){
  t.onclick=function(){
    document.querySelectorAll('.tab').forEach(function(x){x.classList.toggle('on',x===t)});
    document.querySelectorAll('.pane').forEach(function(p){p.classList.toggle('on',p.id==='p-'+t.dataset.p)});
  };
});
var mode='all';
function applyF(){
  document.querySelectorAll('tr').forEach(function(tr){
    if(tr.querySelector('th'))return;
    if(!tr.classList.contains('o-art')&&!tr.classList.contains('o-ai'))return;
    var hide=false;
    if(mode==='art')  hide=!tr.classList.contains('o-art');
    if(mode==='open') hide=tr.classList.contains('r-done')||tr.classList.contains('r-drop');
    tr.classList.toggle('hide',hide);
  });
}
document.querySelectorAll('.fb').forEach(function(b){
  b.onclick=function(){
    document.querySelectorAll('.fb').forEach(function(x){x.classList.toggle('on',x===b)});
    mode=b.dataset.f;applyF();
  };
});
document.querySelector('.tab').click();
var lb=document.getElementById('lb');
document.addEventListener('click',function(e){
  if(e.target.classList&&e.target.classList.contains('tn')){
    lb.querySelector('img').src=e.target.src;
    lb.querySelector('.cap').textContent=e.target.dataset.lbl||'';
    lb.classList.add('on');
  } else if(lb.classList.contains('on')) { lb.classList.remove('on'); }
});
document.addEventListener('keydown',function(e){ if(e.key==='Escape') lb.classList.remove('on'); });
</script>"""


def build():
    P = [CSS]
    P.append('<div class="wrap">')
    P.append("<h1>X3 节日美术单总览 · 9–12 月</h1>")
    P.append('<div class="sub">过单用。<b>黄底行＝要提给美术组的（3D／特效／人工）</b>，其余是 AI 管线自产、不进美术排期。'
             '编号真源＝<code>KB\\产出-本地化与美术\\X3_9-12月美需缺口盘点_20260904.md</code>'
             '　·　生成器＝<code>KB\\方法论\\tools\\x3_art_ticket_board_gen.py</code>（改 DATA 重跑）</div>')

    tabs = []
    panes = []
    for m in DATA:
        rows = m["rows"]
        n_art = sum(1 for r in rows if r[3] == "art" and r[4] != "drop")
        n_ai = sum(1 for r in rows if r[3] == "ai" and r[4] != "drop")
        n_done = sum(1 for r in rows if r[4] == "done")
        n_open = sum(1 for r in rows if r[4] in ("todo", "inart", "wip", "block", "hold"))
        tabs.append('<div class="tab" data-p="%s">%s<span class="n">%d 单</span></div>' % (m["key"], m["month"], len(rows)))

        q = ['<div class="pane" id="p-%s">' % m["key"]]
        q.append('<div class="head"><h2>%s</h2><div class="meta">%s<br>%s</div>' % (md(m["month"]), md(m["d0"]), md(m["ddl"])))
        q.append('<div class="stats">'
                 '<div class="stat"><b>%d</b><span>总单数</span></div>'
                 '<div class="stat"><b style="color:#8a5a00">%d</b><span>提美术组</span></div>'
                 '<div class="stat"><b style="color:#3f4a8a">%d</b><span>AI 自产</span></div>'
                 '<div class="stat"><b style="color:#166534">%d</b><span>已完成</span></div>'
                 '<div class="stat"><b style="color:#991b1b">%d</b><span>未完成</span></div>'
                 '<div class="stat"><b style="color:#2f6fdb">%d</b><span>有参考图</span></div>'
                 '</div></div>' % (len(rows), n_art, n_ai, n_done, n_open,
                                   sum(1 for r in rows if IMGS.get(r[0]))))
        q.append('<div class="tw"><table class="tbl"><tr><th>#</th><th>单名</th><th>参考图</th><th>主题／内容</th>'
                 '<th>归属</th><th>状态</th><th>备注 · 坑</th></tr>')
        for rid, nm, theme, own, st, rk in rows:
            ol, oc = OWN[own]
            sl, sc = ST[st]
            cls = ("art " if own == "art" and st != "drop" else "") + "r-" + st + " o-" + own
            q.append('<tr class="%s"><td class="id">%s</td><td class="nm">%s</td><td class="pic">%s</td><td class="th">%s</td>'
                     '<td><span class="bdg %s">%s</span></td><td><span class="bdg %s">%s</span></td>'
                     '<td class="rk">%s</td></tr>'
                     % (cls, rid, md(nm), pics(rid), md(theme), oc, ol, sc, sl, md(rk)))
        q.append("</table></div>")
        if m["key"] == "dec":
            q.append('<div class="box"><h3>M21 源款候选 · P2 拼装套装族 6 款（每款都只有 3 个 prefab：Lv1／Lv2／All）</h3>'
                     '<div class="tw"><table class="tbl"><tr><th>文件夹</th><th>官方名</th><th>规模</th></tr>')
            for f, n, sz in SUITS:
                q.append('<tr><td class="id">%s</td><td>%s</td><td class="rk">%s</td></tr>' % (f, md(n), sz))
            q.append('<tr><td colspan="3" class="rk">六款的官方 ICON 见 M21 行的参考图（点开可放大对比）</td></tr>')
            q.append('</table></div><div class="note">☠<b>资源结构 ≠ 界面部位数</b>：这 6 款每款只有 3 个 prefab，'
                     '但 P2 套装界面是「集齐五个部位」＝城市 2 格（基础／高级主城）＋组件 3 格'
                     '（组件1／组件2／<b>第 3 格圆形＝地面光圈特效</b>）。组件 1／2 与光圈要么烘进 All 态、'
                     '要么是另挂件 —— 搬运前必须先拆清这层，否则套装系统会照 3 档建、和界面 5 格对不上。<br>'
                     '全在 <code>E:\\P2\\client\\client\\Assets\\P2\\Res\\Map\\CityBuildingNew\\</code>，'
                     '真源分支 <code>bugfix</code>。</div></div>')
        q.append("</div>")
        panes.append("".join(q))

    P.append('<div class="tabs">%s</div>' % "".join(tabs))
    P.append('<div class="filters"><span style="color:var(--dim)">筛选：</span>'
             '<span class="fb on" data-f="all">全部</span>'
             '<span class="fb" data-f="art">只看美术组</span>'
             '<span class="fb" data-f="open">只看未完成</span></div>')
    P.extend(panes)

    P.append('<div class="box"><h3>待拍板 ／ 待确认（挡着开单的）</h3><div class="tw"><table class="tbl">'
             '<tr><th>月</th><th>事项</th><th>影响</th><th>谁拍</th></tr>')
    for mo, it, imp, who in PENDING:
        P.append('<tr><td class="id">%s</td><td class="nm">%s</td><td class="th">%s</td><td class="rk">%s</td></tr>'
                 % (mo, md(it), md(imp), who))
    P.append("</table></div></div>")

    P.append('<div class="box"><h3>有意不做的（别浪费美术排期）</h3>'
             '<b>头像框</b>——96 款、深海款零成交＝死货架，结论是并进套装卖或砍掉，别再单独铺　·　'
             '<b>装饰升级</b>——只给已售出 146 款开续费口，不出新美术　·　'
             '<b>船只装扮</b>——系统已存在，本轮不新增　·　'
             '<b>周年航迹</b>——块A 已否决新建，走 15170／15165 现有件　·　'
             '<b>福箱宝箱箱体</b>——复用去年周年真件'
             '<div class="legend">开单前请对 memory <code>reference_x3_festival_art_type_checklist</code> 的 20 类清单'
             '逐类过一遍找漏项；标「搬运」的单开工前必须把参考图解出来验主题'
             '（<code>feedback_reskin_art_source_theme_check</code>）。</div></div>')
    P.append('<div id="lb"><img alt=""><div class="cap"></div><div class="hint">点任意处关闭 · Esc 也可</div></div>')
    P.append("</div>")
    P.append(JS)
    return "".join(P)


html = build()
tmp = OUT + ".tmp"
io.open(tmp, "w", encoding="utf-8", newline="\n").write(html)
os.replace(tmp, OUT)
print("OK ->", OUT)
print("大小 %.1f KB" % (len(html.encode("utf-8")) / 1024))
n = sum(len(m["rows"]) for m in DATA)
print("总单数 %d ｜ 提美术组 %d ｜ AI自产 %d" % (
    n,
    sum(1 for m in DATA for r in m["rows"] if r[3] == "art" and r[4] != "drop"),
    sum(1 for m in DATA for r in m["rows"] if r[3] == "ai" and r[4] != "drop"),
))
