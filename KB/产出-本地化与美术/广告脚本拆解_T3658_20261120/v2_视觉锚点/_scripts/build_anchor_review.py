import base64, io, os
from PIL import Image

BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
OUT_HTML = os.path.join(BASE, "X3上船检疫_视觉锚点评审_v2.html")

CARDS = [
    (
        "01",
        "开场首帧＋女主主定妆（00.0–03.0s）",
        "01_检疫口首帧_女主定妆.png",
        "对齐 T3658 泥甲欧美写实暗黑奇幻 CG × T3712 第一人称检疫口构图。窗外一眼交代末世方舟（暴雨黑海＋半沉钟楼＋左侧暖光酒馆舱门），前景皮手套＋铜托盘银币凭证＋右侧红灯开关，高颜值原创湿发紫斗篷女主。"
    ),
    (
        "02",
        "旧羊皮纸旅人凭证比对帧（03.0–07.0s / 14.5–17.5s）",
        "02_旅人凭证比对帧.png",
        "基于 01 像素级锁场景与女主：双手举起掌心大小横向旧羊皮纸凭证（同脸手绘素描＋ELARA 书法＋暗红海螺火漆印），托盘内仅剩 3 枚银币，细节完全自洽。前段仅做微弱海妖特征伏笔，不混哥布林。"
    ),
    (
        "03",
        "船内走廊回眸 · 海妖变身首帧（19.5s 起）",
        "03_船内回眸_变身首帧.png",
        "对应原片内部监控视角（船舱暖灯暗廊＋CREW ONLY 铆钉木门＋左侧同款酒馆木桶）。此时 100% 保持人类形态、眼神骤冷回眸、右手按门，作为 Seedance 双关键帧变身的首帧。"
    ),
    (
        "04",
        "船内大画幅 · 连续海妖化尾帧（23.5s 止）",
        "04_海妖化_变身尾帧.png",
        "由 03 同机位同背景直出编辑：走廊/门牌/斗篷/人脸轮廓像素级锁定，仅完成海妖化揭示——幽蓝竖瞳冷笑＋耳后至颈侧蓝鳞与细鳃张合＋扶门手生鳞张蹼。保证 Seedance 03→04 变身丝滑不跳帧。"
    ),
    (
        "05",
        "★ 明确失败反转结局 · 双海妖同框（28.0–31.5s）",
        "05_双海妖失败结局帧.png",
        "玩家误判点放行后：右侧开关转绿灯，门外第二人瞬间收泪诡笑露竖瞳/颈鳃/鳞蹼手；同时左侧船舱门阴影里第一只海妖探出半张一模一样的带鳞笑脸！后期顶部叠泥甲同款血红失败标 WRONG CHOICE · SIRENS ABOARD，接 4.5s 片尾。"
    ),
]

def img_data_uri(path):
    im = Image.open(path).convert("RGB")
    im.thumbnail((1080, 1920), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=88, optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"

cards_html = []
for num, title, fn, desc in CARDS:
    p = os.path.join(BASE, fn)
    uri = img_data_uri(p)
    cards_html.append(f"""
    <div class="card">
      <div class="card-head">
        <span class="badge">锚点 {num}</span>
        <h2>{title}</h2>
      </div>
      <div class="img-wrap" onclick="openModal(this)" data-cap="{title}">
        <img src="{uri}" alt="{title}" />
      </div>
      <p class="desc">{desc}</p>
      <div class="fname">{fn}</div>
    </div>
    """)

html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>X3 上船检疫（T3712 换皮 v2.2）｜5 张核心视觉锚点评审</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 24px 28px 60px;
    background: #0d1015; color: #e8e6e3;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Microsoft YaHei", sans-serif;
  }}
  header {{
    max-width: 1760px; margin: 0 auto 20px;
    border-bottom: 1px solid #262c38; padding-bottom: 14px;
  }}
  h1 {{ margin: 0 0 8px; font-size: 22px; color: #f3d285; letter-spacing: 0.5px; }}
  .meta {{ color: #9aa4b5; font-size: 13px; line-height: 1.6; }}
  .meta b {{ color: #e8e6e3; }}
  .grid {{
    max-width: 1760px; margin: 0 auto;
    display: grid; grid-template-columns: repeat(5, 1fr);
    gap: 16px;
  }}
  @media (max-width: 1200px) {{ .grid {{ grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); }} }}
  .card {{
    background: #151a22; border: 1px solid #2a3140; border-radius: 12px;
    padding: 12px; display: flex; flex-direction: column;
  }}
  .card-head {{ display: flex; align-items: center; gap: 6px; margin-bottom: 8px; }}
  .badge {{
    background: #c89b3c; color: #0d1015; font-weight: 700; font-size: 11px;
    padding: 2px 7px; border-radius: 4px; white-space: nowrap;
  }}
  .card h2 {{ margin: 0; font-size: 13.5px; color: #f1efe9; font-weight: 600; }}
  .img-wrap {{
    width: 100%; aspect-ratio: 9 / 16; overflow: hidden; border-radius: 8px;
    border: 1px solid #2e3748; cursor: zoom-in; background: #090b0f;
  }}
  .img-wrap img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .desc {{ font-size: 12.5px; color: #b7c0cf; line-height: 1.5; margin: 10px 0 6px; flex: 1; }}
  .fname {{ font-size: 11px; color: #6c768a; font-family: monospace; word-break: break-all; }}
  .modal {{
    display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.9);
    z-index: 999; align-items: center; justify-content: center; flex-direction: column; padding: 20px;
  }}
  .modal.open {{ display: flex; }}
  .modal img {{ max-height: 90vh; max-width: 92vw; border-radius: 8px; border: 1px solid #555; }}
  .modal-cap {{ margin-top: 10px; color: #f3d285; font-size: 14px; }}
</style>
</head>
<body>
  <header>
    <h1>X3 上船检疫（T3712 换皮 v2.2）｜5 张核心视觉锚点评审</h1>
    <div class="meta">
      <b>规格</b>：9:16 竖屏 · <b>总时长</b>：36.0s（正文 31.5s + 复用 T3658 现成 4.5s TAVERN LEGEND 片尾） · <b>后端</b>：GRFal gpt-image-2.6-flare<br/>
      <b>审片重点</b>：① 原创女主颜值与 X3 泥甲写实暗黑奇幻画风；② 01→02→03→04→05 同脸同斗篷一致性；③ 03→04 变身尺度 &amp; 05 双海妖失败结局冲击力。点击任意图片可放大。
    </div>
  </header>
  <div class="grid">
    {''.join(cards_html)}
  </div>
  <div class="modal" id="modal" onclick="this.classList.remove('open')">
    <img id="modalImg" src="" />
    <div class="modal-cap" id="modalCap"></div>
  </div>
  <script>
    function openModal(el) {{
      document.getElementById('modalImg').src = el.querySelector('img').src;
      document.getElementById('modalCap').textContent = el.getAttribute('data-cap') || '';
      document.getElementById('modal').classList.add('open');
    }}
  </script>
</body>
</html>
"""

with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(html)
print("WROTE:", OUT_HTML, os.path.getsize(OUT_HTML), "bytes")
