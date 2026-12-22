# -*- coding: utf-8 -*-
"""
X3 美术单看板 · 图池收集器
把散在各处的参考图（P2 图库内嵌 base64 / 美需 HTML 内嵌 / KB 里的 png）
统一抽成 360px 宽的 JPEG 缩略，落到图池目录，命名 M##__序号__标签.jpg。

图池 = C:\\ADHD_agent\\KB\\产出-本地化与美术\\X3\\_美术单看板图池\\
看板生成器 x3_art_ticket_board_gen.py 会扫这个目录，按 M## 前缀挂到对应行并 base64 内嵌。

以后要给某个单加图：把图丢进图池、命名成 M13__03__说明.jpg 即可，或在这里加一条 SPEC 重跑。
用法: python x3_art_board_imgpool.py
"""
import io, os, re, base64, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from PIL import Image

POOL = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\_美术单看板图池"
W = 360          # 缩略宽
Q = 82           # JPEG 质量

P2LIB = r"C:\ADHD_agent\KB\产出-本地化与美术\P2\主城皮肤图库\P2主城皮肤图库_资源结构全集.html"
HALLO = r"C:\ADHD_agent\KB\产出-本地化与美术\X3_2026十月万圣节_主城皮肤套装+门头_美需.html"
PIRATE = r"C:\ADHD_agent\KB\产出-本地化与美术\X3_2026九月海盗节_主城皮肤+三件套_美需.html"
KBART = r"C:\ADHD_agent\KB\产出-本地化与美术\X3"

# ---- 图源规格 ----
# ("p2lib", 款名)         → P2 图库里该款的 icon（图在款名文本之前，向前找最近一张）
# ("html", 文件, 索引)     → 该 HTML 里第 N 张内嵌图
# ("file", 绝对路径)       → 直接拿本地文件
SPEC = [
 # ---- 11 月 M13 钓鱼（用户当下关注）----
 ("M13", "01", "P2源 Lv1 木质朴素档", ("file", os.path.join(KBART, r"钓鱼主城皮肤\refs\P2_FishingSkin2025_Lv1_官方ICON_dk151104045.png"))),
 ("M13", "02", "P2源 Lv2 蓝金华丽档", ("file", os.path.join(KBART, r"钓鱼主城皮肤\refs\P2_FishingSkin2025_Lv2_官方ICON_dk151104047.png"))),
 # ---- 9 月 M40/M41 二周年主城皮 ----
 ("M40", "01", "P2源 PirateSkin2026（低级木船／高级黑金双档）", ("p2lib", "PirateSkin2026")),
 ("M41", "01", "同源 Lv2 高级黑金档", ("p2lib", "PirateSkin2026")),
 ("M42", "01", "海盗船主城皮（同期主稿）", ("html", PIRATE, 0)),
 ("M42", "02", "X3 现行三件套图标样例（横梁／地板／墙纸 256×256）", ("html", PIRATE, 1)),
 # ---- 9 月 英雄皮 / 海妖 ----
 ("M45", "01", "凌霜 鎏金纪年夜宴礼服 首帧", ("file", os.path.join(KBART, r"周年+万圣皮肤首帧图\Frost_104301_周年鎏金纪年夜宴礼服_首帧_v1.png"))),
 ("M46", "01", "赛米拉 海盗船长盛宴礼服 首帧", ("file", os.path.join(KBART, r"周年+万圣皮肤首帧图\Samira_101703_周年海盗船长盛宴礼服_首帧_v1.png"))),
 ("M48", "01", "玛琳娜 周年黑潮舰长 首帧", ("file", os.path.join(KBART, r"周年+万圣皮肤首帧图\Marina_周年黑潮舰长_普通传说皮_首帧_v1.png"))),
 ("M49", "01", "提亚马特 海妖人形定稿 v2 贝壳抹胸", ("file", os.path.join(KBART, r"海妖皮肤\提亚马特_紫黑海盗\FINAL\提亚马特紫黑海盗_海妖人形设计定稿_v2_贝壳抹胸.png"))),
 ("M49", "02", "配套海兽设计定稿（拖尾另拆一份 prefab）", ("file", os.path.join(KBART, r"海妖皮肤\提亚马特_紫黑海盗\FINAL\提亚马特紫黑海盗_海兽设计定稿.png"))),
 # ---- 10 月 M01 套装 5 部位 + 终极 ----
 ("M01", "01", "套装总览（源套装界面：城市 2 格＋组件 3 格）", ("html", HALLO, 0)),
 ("M01", "02", "集齐 5 部位 · 终极套装效果", ("html", HALLO, 1)),
 ("M01", "03", "部位 1 · 基础主城", ("html", HALLO, 2)),
 ("M01", "04", "部位 2 · 高级主城", ("html", HALLO, 3)),
 ("M01", "05", "部位 3 · 组件 1", ("html", HALLO, 4)),
 ("M01", "06", "部位 4 · 组件 2", ("html", HALLO, 5)),
 ("M01", "07", "部位 5 · 主城特效（地面能量光圈）", ("html", HALLO, 6)),
 ("M14", "01", "★P2源 青绿水波涟漪＋气泡（用户 09-04 指定·配钓鱼线）", ("file", os.path.join(KBART, "主城特效", "refs", "P2源_主城特效_青绿水波涟漪_11月钓鱼线.png"))),
 ("M14", "02", "规格锚：套装部位 5 的地面光圈（同族外显位）", ("html", HALLO, 6)),
 ("M37", "01", "★P2源 蓝色能量法阵＋箭头符文＋雪花飘落（用户 09-04 指定·圣诞款）", ("file", os.path.join(KBART, "主城特效", "refs", "P2源_主城特效_蓝色法阵雪花_12月圣诞.png"))),
 ("M02", "01", "「南瓜恶作剧」原游戏内效果", ("html", HALLO, 7)),
 ("M03", "01", "南瓜马车（美需内顺序 1）", ("html", HALLO, 8)),
 ("M03", "02", "南瓜马车（美需内顺序 2）", ("html", HALLO, 9)),
 ("M03", "03", "南瓜马车（美需内顺序 3）", ("html", HALLO, 10)),
 # ---- 10 月 英雄皮 ----
 ("M05", "01", "阿迪娜 万圣稻草人新娘 首帧", ("file", os.path.join(KBART, r"周年+万圣皮肤首帧图\Adina_102202_万圣稻草人新娘_首帧_v1.png"))),
 ("M06", "01", "夜玫瑰 万圣橙金礼服 首帧", ("file", os.path.join(KBART, r"周年+万圣皮肤首帧图\Nightrose_104201_万圣橙金礼服_首帧_v1.png"))),
 # ---- 12 月 M21 已于 09-04 改口径：主城套装 2 期 -> 行军套装 ----
 ("M21", "01", "★P2源 行军套装 5 部位界面·红黄飞鱼潜艇（用户 09-04 指定）", ("file", os.path.join("C:/ADHD_agent/KB/产出-本地化与美术/X3","行军套装","refs","P2源_行军套装_红色飞鱼潜艇_5部位界面_M21搬运源.png"))),
 ("M31", "01", "★P2源 章鱼海盗宝箱（用户 09-04 指定·改搬运）", ("file", os.path.join("C:/ADHD_agent/KB/产出-本地化与美术/X3","钓鱼主城皮肤","refs","P2源_装饰物_章鱼海盗宝箱_M31搬运源.png"))),
 # 旧的 6 款主城套装候选源已注释（图移至图池 _备查 子目录，主城套装 2 期若复活再取）
# ("M21", "01", "候选 科技节套装 ScienceSkin2025", ("p2lib", "ScienceSkin2025")),
# ("M21", "02", "候选 星球套装 PlanetSkin2025", ("p2lib", "PlanetSkin2025")),
# ("M21", "03", "候选 周年悟空套装 MonkeyKingSkin", ("p2lib", "MonkeyKingSkin")),
# ("M21", "04", "候选 坦克套装 MarchCitySkin2026", ("p2lib", "MarchCitySkin2026")),
# ("M21", "05", "候选 巨龙套装 Mayskin2026", ("p2lib", "Mayskin2026")),
# ("M21", "06", "候选 爆裂鼓手套装 AugustSkin2026", ("p2lib", "AugustSkin2026")),
 # ---- 12 月 M22 圣诞皮 ----
 ("M22", "01", "推荐源 ChristmasSkin2025（5 档带染色）", ("p2lib", "ChristmasSkin2025")),
 ("M22", "02", "备选源 ChristmasSkin2024（⚠️prefab 名是感恩节残留）", ("p2lib", "ChristmasSkin2024")),
 # ---- 万圣主题参考（给 M04 门头做主题锚）----
 ("M04", "01", "主题参考：P2 HalloweenSkin2025 万圣主城", ("p2lib", "HalloweenSkin2025")),
]

_cache = {}


def read(p):
    if p not in _cache:
        _cache[p] = io.open(p, encoding="utf-8", errors="replace").read()
    return _cache[p]


def grab_p2lib(name):
    """P2 图库：卡片里图紧邻在款名之前（实测距离约 29 字符）。
    ☠款名在文件头部的目录索引里也会出现一次、那里没有图 —— 所以要遍历所有出现位置，
    取「向前最近一张图距离 < 2000 字符」的那个，不能只用 find() 的第一个。"""
    s = read(P2LIB)
    best = None
    for m0 in re.finditer(re.escape(name), s):
        h = m0.start()
        ms = list(re.finditer(r'src="data:image/(\w+);base64,([^"]+)"', s[:h]))
        if not ms:
            continue
        gap = h - ms[-1].end()
        if gap < 2000 and (best is None or gap < best[0]):
            best = (gap, ms[-1])
    if not best:
        return None
    return base64.b64decode(best[1].group(2))


def grab_html(path, idx):
    """美需 HTML：按内嵌图出现顺序取第 idx 张"""
    s = read(path)
    ms = list(re.finditer(r'src="data:image/(\w+);base64,([^"]+)"', s))
    if idx >= len(ms):
        return None
    return base64.b64decode(ms[idx].group(2))


def thumb(raw, out):
    im = Image.open(io.BytesIO(raw))
    if im.mode in ("RGBA", "LA", "P"):
        bg = Image.new("RGB", im.size, (255, 255, 255))
        im = im.convert("RGBA")
        bg.paste(im, mask=im.split()[-1])
        im = bg
    else:
        im = im.convert("RGB")
    if im.width > W:
        im = im.resize((W, max(1, round(im.height * W / im.width))), Image.LANCZOS)
    im.save(out, "JPEG", quality=Q, optimize=True)
    return os.path.getsize(out)


def safe(t):
    return re.sub(r'[\\/:*?"<>|]', "_", t)[:60]


os.makedirs(POOL, exist_ok=True)
ok = miss = 0
total = 0
for mid, seq, label, src in SPEC:
    kind = src[0]
    try:
        if kind == "p2lib":
            raw = grab_p2lib(src[1])
        elif kind == "html":
            raw = grab_html(src[1], src[2])
        else:
            raw = open(src[1], "rb").read() if os.path.exists(src[1]) else None
    except Exception as e:
        print("ERR  %s %s: %s" % (mid, seq, e))
        raw = None
    if not raw:
        print("MISS %s %s  %s  <- %s" % (mid, seq, label, src[1] if len(src) > 1 else ""))
        miss += 1
        continue
    out = os.path.join(POOL, "%s__%s__%s.jpg" % (mid, seq, safe(label)))
    try:
        sz = thumb(raw, out)
        total += sz
        ok += 1
        print("OK   %s %s  %5.0f KB  %s" % (mid, seq, sz / 1024, label))
    except Exception as e:
        print("ERR  %s %s 缩略失败: %s" % (mid, seq, e))
        miss += 1

print("\n图池: %s" % POOL)
print("成功 %d / 缺失 %d ｜ 合计 %.1f KB（base64 后约 %.1f KB）" % (ok, miss, total / 1024, total * 1.34 / 1024))
