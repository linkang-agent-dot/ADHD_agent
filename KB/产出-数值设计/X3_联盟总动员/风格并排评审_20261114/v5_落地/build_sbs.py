# -*- coding: utf-8 -*-
"""「定稿 vs Unity」并排图：左 = v4.4/v4.5 定稿效果图，右 = D:\\X3_v5_shots\\<prefab>.png（render_prefabs 产出）。
输出 shots_sbs\\<页>.png + 汇总 HTML 用的列表 sbs_index.json。差异清单人工看图后写进 差异清单.md（只报量到的差异）。
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
MOCK = HERE.parent / "v3_生成"
SHOTS = Path(r"D:\X3_v5_shots")
FONT = r"C:\x3-project\client\Assets\Res\TextMesh Pro\Fonts\AlibabaPuHuiTi-3-55-Regular.ttf"
PAGES = [("主页+底栏", "v3_main_B2.png", "UIActvGuildRegatta"), ("任务", "v4_task.png", "UIActvGuildRegattaBoard"),
         ("排名", "v4_rank.png", "UIActvGuildRegattaRank"), ("奖励", "v4_reward.png", "UIActvGuildRegattaReward"),
         ("船队BP", "v4_fleet.png", "UIActvGuildRegattaFleet"), ("功勋", "v43_merit.png", "UIActvGuildRegattaMerit"),
         ("段位介绍", "v43_league.png", "UIActvGuildRegattaLeague"), ("名次奖励", "v43_rankreward.png", "UIActvGuildRegattaRankReward"),
         ("军衔晋升", "v45_meritup.png", "UIActvGuildRegattaMeritUp"), ("本期功勋", "v45_seasonmerit.png", "UIActvGuildRegattaSeasonMerit")]
RUNTIME = len(sys.argv) > 1 and sys.argv[1] == "runtime"   # 11-17 运行档：右 = Play 实机整屏截图
if RUNTIME:
    SHOTS = Path(r"D:\X3_v5_runtime")
    OVR = {"UIActvGuildRegattaSeasonMerit": "UIActvGuildRegattaSeasonMerit_3rows", "UIActvGuildRegattaBoard": "UIActvGuildRegattaBoard_accepted"}
    PAGES = [(n, m, OVR.get(s, s)) for n, m, s in PAGES]
out = HERE / ("shots_sbs_runtime" if RUNTIME else "shots_sbs"); out.mkdir(exist_ok=True)
idx = []
for name, mock, shot in PAGES:
    sp = SHOTS / (shot + ".png")
    if not sp.exists():
        print("缺截图", shot); continue
    sc = 0.42; w, h = round(1080 * sc), round(1920 * sc); g = 16
    c = Image.new("RGB", (g + 2 * (w + g), h + 70), (28, 30, 34)); d = ImageDraw.Draw(c); f = ImageFont.truetype(FONT, 22)
    for i, (p, cap) in enumerate([(MOCK / mock, "定稿 " + mock), (sp, ("实机 Play " if RUNTIME else "Unity 静态档 ") + shot)]):
        x = g + i * (w + g); c.paste(Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS), (x, 52))
        d.text((x + w // 2, 26), cap, font=f, fill=(255, 214, 120), anchor="mm")
    p = out / f"{name}.png"; c.save(p); idx.append({"page": name, "image": str(p)})
(HERE / ("sbs_index_runtime.json" if RUNTIME else "sbs_index.json")).write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(idx), "pages")
