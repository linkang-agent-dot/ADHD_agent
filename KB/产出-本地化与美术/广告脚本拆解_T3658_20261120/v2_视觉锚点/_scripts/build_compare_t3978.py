import base64, io, os
from PIL import Image

STUDY = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study"
OUT_A = os.path.join(STUDY, "tavern_A_final")
DESK = r"C:\Users\linkang\Desktop\x3_f40_vs_t3978_compare.html"

pairs = [
    ("镜 01｜开场雨窗拍门", "t3978_0.jpg", "A1_rain_window.png",
     "高度对齐：暴雨拍窗求开门；我方酒馆铅格窗＋暖烛光氛围质感明显高一截。"),
    ("镜 02｜进屋湿透发抖", "t3978_2.jpg", "A2_fireside_drenched.png",
     "差异点：原片偏中景全身坐姿＋仰头打哆嗦（配 ❄️ 气泡）；我方近景颜值更抓眼，但湿冷发抖感略收敛。"),
    ("镜 03｜白毛巾擦湿发", "t3978_3.jpg", "A3_towel_1.png",
     "高度对齐：白亚麻巾擦发＋闭眼舒缓（后期补 💕 气泡＋好感条暴涨）。"),
    ("镜 04｜升温 / 披毛领斗篷", "t3978_5.jpg", "A4_cloak_1.png",
     "X3 原生升级：原片靠看不见的车内暖风，我方换披暗红毛领斗篷＋炉火暖光，视觉变化更强、更贴 X3。"),
    ("镜 05｜选错冰饮嘟嘴", "t3978_7.jpg", "A5_iced_fail_1.png",
     "100% 精准对齐：气鼓鼓嘟嘴反差萌＋结霜冰麦酒杯（后期补原片同款三选一道具图标＋💔 FAILED 丝带徽章）。"),
    ("镜 06｜秒换热饮原谅", "t3978_8.jpg", "A6_mulled_wine_1.png",
     "100% 精准对齐：第一人称递冒热气热红酒杯＋双手捧杯温柔原谅。"),
    ("镜 07｜终局贴耳耳语（已重出对齐！）", "t3978_9.jpg", "A7_ear_whisper_1.png",
     "已 1:1 重出为侧脸凑近酒馆老板耳畔轻语近景，壁炉暖光＋毛领红斗篷＋窗外暴雨质感全面拉满！"),
]

def uri(p):
    im = Image.open(p).convert("RGB")
    im.thumbnail((540, 960), Image.Resampling.LANCZOS)
    b = io.BytesIO()
    im.save(b, format="JPEG", quality=86, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode("ascii")

rows = []
for title, rf, af, note in pairs:
    rp = os.path.join(STUDY, rf)
    ap = os.path.join(OUT_A, af)
    cls = "row warn" if "★" in title else "row"
    rows.append(
        f'<div class="{cls}">'
        f'<div class="hdr"><b>{title}</b><span>{note}</span></div>'
        f'<div class="imgs">'
        f'<div><div class="lbl">原片 T3978（CPI $0.36 / ×4.82）</div><img src="{uri(rp)}"/></div>'
        f'<div><div class="lbl">我方方案 A（F40 × X3 酒馆壁炉）</div><img src="{uri(ap)}"/></div>'
        f'</div></div>'
    )

html = (
    '<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"/>'
    '<title>T3978 原片 vs X3 F40 方案 A 逐镜对比</title>'
    '<style>*{box-sizing:border-box}body{margin:0;padding:20px;background:#0d1015;color:#eee;font-family:"Microsoft YaHei",sans-serif}'
    'h1{margin:0 0 12px;color:#f3d285;font-size:20px}.wrap{max-width:1080px;margin:0 auto;display:flex;flex-direction:column;gap:16px}'
    '.row{background:#151a22;border:1px solid #2a3140;border-radius:12px;padding:12px}'
    '.row.warn{border-color:#e05252;background:#221418}.hdr{display:flex;flex-direction:column;gap:4px;margin-bottom:10px}'
    '.hdr b{color:#f3d285;font-size:15px}.row.warn .hdr b{color:#ff7b7b}.hdr span{color:#bcc6d4;font-size:13px}'
    '.imgs{display:grid;grid-template-columns:1fr 1fr;gap:12px}.lbl{font-size:12px;color:#9aa4b5;margin-bottom:4px}'
    'img{width:100%;aspect-ratio:9/16;object-fit:cover;border-radius:8px;border:1px solid #30394a;display:block}</style></head>'
    f'<body><div class="wrap"><h1>T3978 原片 vs X3 F40 酒馆壁炉方案 A · 7 镜逐帧对照自检</h1>{"".join(rows)}</div></body></html>'
)
with open(DESK, "w", encoding="utf-8") as f:
    f.write(html)
print("WROTE_COMPARE:", DESK, os.path.getsize(DESK))
