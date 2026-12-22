# -*- coding: utf-8 -*-
"""Generate standalone interactive HTML planning deck for X3 Christmas Dress-up & Chroma Skins."""
import base64
import io
import os
import json
from PIL import Image

OUT_DIR = r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_圣诞皮肤规划_20261125"
OUT_HTML = os.path.join(OUT_DIR, "圣诞换装与染色皮肤规划_20261125.html")

RES_ROLE = r"C:\x3-project\client\Assets\Res\UI\Spirits\Role"
PORTRAIT_DIR = os.path.join(RES_ROLE, "Character Portraits")
FULL_DIR = os.path.join(RES_ROLE, "FullLength")
CONCEPT_DIR = r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\圣诞英雄皮肤效果图_20261120"
UI_FRAMES_DIR = r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_配色UI优化_20261125\frames"
KNIGHT_V2_DIR = os.path.join(OUT_DIR, "圣夜骑士重设_20261125")
CHROMA_V1_DIR = os.path.join(OUT_DIR, "普通染色效果稿_20261126")


def find_file(candidates):
    for p in candidates:
        if p and os.path.exists(p):
            return p
    return None


def img_to_b64(path, max_w=720, max_h=1080, fmt="WEBP", quality=84):
    if not path or not os.path.exists(path):
        print(f"[WARN] missing image: {path}")
        return ""
    with Image.open(path) as im:
        im.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        if fmt == "WEBP":
            im.save(buf, format="WEBP", quality=quality, method=4)
            mime = "image/webp"
        elif fmt == "JPEG":
            if im.mode in ("RGBA", "LA", "P"):
                bg = Image.new("RGB", im.size, (18, 22, 34))
                rgba = im.convert("RGBA")
                bg.paste(rgba, mask=rgba.split()[-1])
                im = bg
            else:
                im = im.convert("RGB")
            im.save(buf, format="JPEG", quality=quality, optimize=True)
            mime = "image/jpeg"
        else:
            im.save(buf, format="PNG", optimize=True)
            mime = "image/png"
        return f"data:{mime};base64,{base64.b64encode(buf.getvalue()).decode('ascii')}"


def get_portrait(num_str):
    # num_str e.g. '17', '40', '9' or '09'
    n_int = str(int(num_str))
    cands = [
        os.path.join(PORTRAIT_DIR, f"Img_C_H_{num_str}.png"),
        os.path.join(PORTRAIT_DIR, f"Img_C_H_{n_int}.png"),
        os.path.join(PORTRAIT_DIR, f"Img_C_H_{num_str}_Lv1.png"),
        os.path.join(PORTRAIT_DIR, f"Img_C_H_{n_int}_Lv1.png"),
        os.path.join(PORTRAIT_DIR, f"Img_C_H_{num_str}_Skin01.png"),
        os.path.join(PORTRAIT_DIR, f"Img_C_H_{n_int}_Skin01.png"),
    ]
    return img_to_b64(find_file(cands), max_w=160, max_h=160, fmt="WEBP", quality=85)


# Collect all images
IMGS = {
    # Supreme concept art (11-20)
    "kv_duo": img_to_b64(os.path.join(CONCEPT_DIR, "冰雪女王与圣夜骑士_套装KV.jpg"), 1280, 720, "JPEG", 86),
    "queen_before": img_to_b64(os.path.join(CONCEPT_DIR, "冰雪女王_至尊_换装前.png"), 640, 880, "WEBP", 85),
    "queen_after": img_to_b64(os.path.join(CONCEPT_DIR, "冰雪女王_至尊_换装后.png"), 640, 880, "WEBP", 85),
    "knight_leg_frost": img_to_b64(os.path.join(KNIGHT_V2_DIR, "圣夜骑士_GPT传奇版_霜银_v1.png"), 680, 920, "WEBP", 88),
    "knight_leg_crimson": img_to_b64(os.path.join(KNIGHT_V2_DIR, "圣夜骑士_GPT传奇版_绯金_v1.png"), 680, 920, "WEBP", 88),
    "knight_before": img_to_b64(os.path.join(KNIGHT_V2_DIR, "圣夜骑士_GPT重设_霜银巡夜_v3.png"), 680, 920, "WEBP", 88),
    "knight_before_alt": img_to_b64(os.path.join(KNIGHT_V2_DIR, "圣夜骑士_GPT重设_霜银巡夜_v3_B.png"), 680, 920, "WEBP", 88),
    "knight_after": img_to_b64(os.path.join(KNIGHT_V2_DIR, "圣夜骑士_GPT重设_圣夜绯骑_v3.png"), 680, 920, "WEBP", 88),
    "knight_after_alt": img_to_b64(os.path.join(KNIGHT_V2_DIR, "圣夜骑士_GPT重设_圣夜绯骑_v3_B.png"), 680, 920, "WEBP", 88),
    "knight_old": img_to_b64(os.path.join(CONCEPT_DIR, "圣夜骑士_至尊_换装后_人物.png"), 520, 720, "WEBP", 84),
    "knight_horse": img_to_b64(os.path.join(CONCEPT_DIR, "圣夜骑士_换装后_华丽坐骑_冰霜战马.png"), 640, 880, "WEBP", 85),
    # Benchmark Honey BlackGold
    "honey_orig": img_to_b64(os.path.join(FULL_DIR, "Role_F_36_Skin02.png"), 540, 800, "WEBP", 85),
    "honey_bg": img_to_b64(os.path.join(FULL_DIR, "Role_F_36_Skin03.png"), 540, 800, "WEBP", 85),
    # Normal Chroma Candidate Base Skins + GPT Christmas Chromas
    "frost_qipao": img_to_b64(os.path.join(FULL_DIR, "Role_F_43_Skin01.png"), 600, 860, "WEBP", 86),
    "frost_xmas": img_to_b64(os.path.join(CHROMA_V1_DIR, "凌霜_104301_圣诞染色_圣夜松翠.png"), 640, 880, "WEBP", 88),
    "frost_tiger": img_to_b64(os.path.join(FULL_DIR, "Role_F_43_Skin04.png"), 560, 820, "WEBP", 85),
    "luna_oiran": img_to_b64(os.path.join(FULL_DIR, "Role_F_45_Skin02.png"), 600, 860, "WEBP", 86),
    "luna_xmas": img_to_b64(os.path.join(CHROMA_V1_DIR, "露娜_104502_圣诞染色_霜夜星穹.png"), 640, 880, "WEBP", 88),
    "luna_witch": img_to_b64(os.path.join(FULL_DIR, "Role_F_45_Skin01.png"), 560, 820, "WEBP", 85),
    "nr_duchess": img_to_b64(os.path.join(FULL_DIR, "Role_F_42_Skin05.png"), 600, 860, "WEBP", 86),
    "nr_xmas": img_to_b64(os.path.join(CHROMA_V1_DIR, "夜玫瑰_104205_圣诞染色_圣夜绯绒.png"), 640, 880, "WEBP", 88),
    "athena_silver": img_to_b64(os.path.join(FULL_DIR, "Role_F_18_Skin01.png"), 560, 820, "WEBP", 85),
    # Locked UI frames (11-25)
    "ui_01a": img_to_b64(os.path.join(UI_FRAMES_DIR, "01a_皮肤切配色_原色穿戴中.png"), 420, 750, "WEBP", 84),
    "ui_01d": img_to_b64(os.path.join(UI_FRAMES_DIR, "01d_皮肤切配色_黑金穿戴中.png"), 420, 750, "WEBP", 84),
    "ui_02": img_to_b64(os.path.join(UI_FRAMES_DIR, "02_黑金换装礼包弹窗.png"), 420, 750, "WEBP", 84),
}

# Portraits for Hero Pool table
HERO_POOL = [
    {"id": "1017", "num": "17", "name": "赛米拉", "arm": "射手", "own": 8985, "pay": 3171, "tc": "无门槛（七留保送）", "tc_ok": True,
     "tier": "locked", "tier_lbl": "圣诞已定 · 至尊B", "sup": "无", "clash": "仅周年/猜酒杯史诗，零冲突",
     "verdict": "✅ 锁定圣诞至尊 B「圣夜骑士」（阶段3打飞艇，与换装同包）"},
    {"id": "1040", "num": "40", "name": "爱莉希雅", "arm": "斗士", "own": 3182, "pay": 1996, "tc": "D29 (TC2014)", "tc_ok": True,
     "tier": "locked", "tier_lbl": "圣诞已定 · 至尊A", "sup": "无", "clash": "黑五仅出过 $49.99 史诗 104004",
     "verdict": "✅ 锁定圣诞至尊 A「冰雪女王」（阶段1福箱；12-23/24 解锁换装）"},
    {"id": "1045", "num": "45", "name": "露娜", "arm": "猎人", "own": 2993, "pay": 1864, "tc": "D35 (TC2005)", "tc_ok": True,
     "tier": "pool", "tier_lbl": "替补 / 1月首选", "sup": "无", "clash": "圣诞零占用（万圣仅 $49.99 史诗）",
     "verdict": "⭐ 最干净待用至尊池（极夜星神/霜月祭司）；圣诞也极适合出普通染色"},
    {"id": "1009", "num": "09", "name": "琥珀", "arm": "猎人", "own": 3299, "pay": 2114, "tc": "D33 (TC2007)", "tc_ok": True,
     "tier": "pool", "tier_lbl": "1月次选", "sup": "无", "clash": "11-20 暂定作圣诞新阶梯皮",
     "verdict": "距马戏节已隔 4 月；若占圣诞阶梯皮则留 1 月/春节做至尊"},
    {"id": "1036", "num": "36", "name": "哈妮", "arm": "猎人", "own": 3914, "pay": 2347, "tc": "无门槛", "tc_ok": True,
     "tier": "pool", "tier_lbl": "延后避撞", "sup": "无", "clash": "黑五刚卖完黑金染色 103603",
     "verdict": "基本盘极强但黑五刚透支买家，圣诞不做至尊（仅做 103603 存量归位），留 1~2 月"},
    {"id": "1030", "num": "30", "name": "弗莱彻", "arm": "射手", "own": 3898, "pay": 2340, "tc": "无门槛", "tc_ok": True,
     "tier": "pool", "tier_lbl": "延后避撞", "sup": "无", "clash": "阶段2 返场老圣诞 103001 红帽",
     "verdict": "严禁与老圣诞返场撞人撞题材，留 1~2 月做至尊"},
    {"id": "1018", "num": "18", "name": "雅典娜", "arm": "斗士", "own": 3201, "pay": 2054, "tc": "第8周周一 (≈D50+)", "tc_ok": False,
     "tier": "pool", "tier_lbl": "踩门槛边线", "sup": "无", "clash": "从未出过节日皮",
     "verdict": "⚠️ 女神/圣盾天然至尊级，但踩 D50 显示线，需先核圣诞最年轻服天数"},
    {"id": "1043", "num": "43", "name": "凌霜", "arm": "斗士", "own": 3956, "pay": 2350, "tc": "D1 (TC2004)", "tc_ok": True,
     "tier": "done", "tier_lbl": "已有至尊 · 9月周年", "sup": "104303", "clash": "圣诞零占用（已隔3个月）",
     "verdict": "不重做至尊；🔥 圣诞「普通染色皮肤」头号底皮人选 + 后续老至尊补配色首选"},
    {"id": "1014", "num": "14", "name": "柳柳", "arm": "猎人", "own": 3448, "pay": 2163, "tc": "无门槛", "tc_ok": True,
     "tier": "done", "tier_lbl": "已有至尊 · 9月周年", "sup": "101402", "clash": "圣诞零占用（已隔3个月）",
     "verdict": "不重做至尊；适合后续「老至尊补染色回流」"},
    {"id": "1022", "num": "22", "name": "阿迪娜", "arm": "斗士", "own": 3966, "pay": 2351, "tc": "无门槛", "tc_ok": True,
     "tier": "done", "tier_lbl": "已有至尊 · 10月万圣", "sup": "102204", "clash": "万圣刚出至尊+私密",
     "verdict": "已毕业，暂不重复"},
    {"id": "1042", "num": "42", "name": "夜玫瑰", "arm": "射手", "own": 3592, "pay": 2177, "tc": "D1 (TC2012)", "tc_ok": True,
     "tier": "done", "tier_lbl": "已有至尊 · 10月万圣", "sup": "104203", "clash": "万圣刚出至尊+私密",
     "verdict": "不重做至尊；104205 蓝宝石女公爵可作普通染色 T2 备选"},
    {"id": "1047", "num": "47", "name": "艾琳娜", "arm": "猎人", "own": 3456, "pay": 2105, "tc": "D22 (TC2013)", "tc_ok": True,
     "tier": "done", "tier_lbl": "已有至尊 · 11月黑五", "sup": "104703", "clash": "黑五刚结束（隔2天）",
     "verdict": "刚出黑五至尊+私密，圣诞严禁重复"},
    {"id": "1044", "num": "44", "name": "星璃", "arm": "射手", "own": 3105, "pay": 1916, "tc": "D35 (TC2005)", "tc_ok": True,
     "tier": "done", "tier_lbl": "已有至尊 · 11月黑五", "sup": "104404", "clash": "黑五刚结束（隔2天）",
     "verdict": "刚出黑五至尊+私密，圣诞严禁重复"},
]

for h in HERO_POOL:
    h["avatar"] = get_portrait(h["num"])

# Verify image embedding counts
missing = [k for k, v in IMGS.items() if not v]
missing_av = [h["name"] for h in HERO_POOL if not h["avatar"]]
print("Embedded main imgs:", len(IMGS) - len(missing), "/", len(IMGS), "missing:", missing)
print("Embedded avatars:", len(HERO_POOL) - len(missing_av), "/", len(HERO_POOL), "missing:", missing_av)


def build_hero_rows():
    rows = []
    for h in HERO_POOL:
        pct = min(100, round(h["own"] / 8985 * 100, 1))
        badge_cls = {
            "locked": "badge-gold",
            "pool": "badge-ice",
            "done": "badge-muted",
        }[h["tier"]]
        tc_cls = "tc-ok" if h["tc_ok"] else "tc-warn"
        av_html = f'<img src="{h["avatar"]}" alt="{h["name"]}" class="hero-av">' if h["avatar"] else '<div class="hero-av hero-av-ph"></div>'
        rows.append(f'''
        <tr class="pool-row" data-tier="{h["tier"]}">
          <td>
            <div class="hero-cell">
              {av_html}
              <div>
                <div class="hero-name">{h["name"]} <span class="hero-id">{h["id"]}</span></div>
                <div class="hero-sub">{h["arm"]} · 金色 Q4</div>
              </div>
            </div>
          </td>
          <td><span class="badge {badge_cls}">{h["tier_lbl"]}</span></td>
          <td>
            <div class="own-num"><b>{h["own"]:,}</b> <span class="muted">/ 付费 {h["pay"]:,}</span></div>
            <div class="bar-track"><div class="bar-fill bar-{h["tier"]}" style="width:{pct}%"></div></div>
          </td>
          <td><span class="tc-pill {tc_cls}">{h["tc"]}</span></td>
          <td class="cell-sm">{h["clash"]}</td>
          <td class="cell-verdict">{h["verdict"]}</td>
        </tr>''')
    return "\n".join(rows)


HTML = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>X3 圣诞「换装 & 染色皮肤」规划方案 · 2026-11-25</title>
<style>
:root {{
  --bg: #0b0e17;
  --bg2: #121726;
  --card: #161d2f;
  --card-hi: #1c253d;
  --line: rgba(230, 190, 106, 0.16);
  --line-soft: rgba(255,255,255,0.08);
  --fg: #eef2fa;
  --muted: #96a2bd;
  --gold: #ecc065;
  --gold-dim: rgba(236, 192, 101, 0.14);
  --crimson: #d93644;
  --crimson-dim: rgba(217, 54, 68, 0.16);
  --ice: #74c4f7;
  --ice-dim: rgba(116, 196, 247, 0.14);
  --ok: #3cd089;
  --ok-dim: rgba(60, 208, 137, 0.14);
  --warn: #f4a93b;
  --warn-dim: rgba(244, 169, 59, 0.14);
  --radius: 16px;
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{
  margin: 0;
  background: radial-gradient(1200px 600px at 15% -10%, rgba(168,24,34,0.18), transparent 60%),
              radial-gradient(1000px 520px at 88% 0%, rgba(92,168,235,0.16), transparent 55%),
              var(--bg);
  color: var(--fg);
  font: 14px/1.6 -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
}}
a {{ color: var(--ice); text-decoration: none; }}
.container {{ max-width: 1280px; margin: 0 auto; padding: 0 24px 80px; }}

/* Sticky Nav */
.topnav {{
  position: sticky; top: 0; z-index: 50;
  background: rgba(11, 14, 23, 0.88);
  backdrop-filter: blur(14px);
  border-bottom: 1px solid var(--line-soft);
}}
.topnav-inner {{
  max-width: 1280px; margin: 0 auto; padding: 12px 24px;
  display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap;
}}
.brand {{ display: flex; align-items: center; gap: 10px; font-weight: 700; font-size: 15px; letter-spacing: .3px; }}
.brand-dot {{
  width: 12px; height: 12px; border-radius: 50%;
  background: linear-gradient(135deg, var(--crimson) 50%, var(--gold) 50%);
  box-shadow: 0 0 12px rgba(236,192,101,.6);
}}
.nav-links {{ display: flex; gap: 8px; flex-wrap: wrap; }}
.nav-links a {{
  color: var(--muted); font-size: 13px; padding: 6px 12px; border-radius: 99px;
  border: 1px solid transparent; transition: .18s;
}}
.nav-links a:hover {{ color: var(--fg); background: rgba(255,255,255,0.06); border-color: var(--line-soft); }}

/* Hero Banner */
.hero {{
  position: relative; overflow: hidden; margin-top: 24px;
  border-radius: 22px; border: 1px solid var(--line);
  background: linear-gradient(135deg, rgba(22,29,47,0.95), rgba(14,18,30,0.96));
  display: grid; grid-template-columns: 1.25fr 1fr; gap: 24px; align-items: center;
  padding: 28px 32px;
  box-shadow: 0 24px 60px rgba(0,0,0,0.45);
}}
.hero-tag {{
  display: inline-flex; align-items: center; gap: 8px;
  padding: 5px 12px; border-radius: 99px; font-size: 12px; font-weight: 600;
  background: var(--gold-dim); color: var(--gold); border: 1px solid rgba(236,192,101,.3);
}}
.hero h1 {{ margin: 14px 0 10px; font-size: 30px; line-height: 1.25; letter-spacing: -.3px; }}
.hero h1 span {{
  background: linear-gradient(90deg, #fff, var(--gold));
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}}
.hero-desc {{ color: var(--muted); font-size: 14.5px; margin: 0 0 18px; max-width: 620px; }}
.hero-pills {{ display: flex; gap: 10px; flex-wrap: wrap; }}
.pill {{
  background: rgba(255,255,255,0.04); border: 1px solid var(--line-soft);
  border-radius: 10px; padding: 8px 12px; font-size: 12.5px;
}}
.pill b {{ color: var(--gold); }}
.hero-kv {{
  border-radius: 14px; overflow: hidden; border: 1px solid rgba(236,192,101,.28);
  position: relative; box-shadow: 0 16px 40px rgba(0,0,0,0.5);
}}
.hero-kv img {{ width: 100%; display: block; aspect-ratio: 16/9; object-fit: cover; }}
.hero-kv-cap {{
  position: absolute; bottom: 0; left: 0; right: 0;
  padding: 10px 14px; font-size: 12px; color: #f6e7c6;
  background: linear-gradient(transparent, rgba(8,10,18,0.88));
}}

/* Section Headings */
section {{ margin-top: 44px; scroll-margin-top: 72px; }}
.sec-head {{
  display: flex; align-items: flex-end; justify-content: space-between; gap: 16px;
  margin-bottom: 18px; border-bottom: 1px solid var(--line-soft); padding-bottom: 12px; flex-wrap: wrap;
}}
.sec-num {{ color: var(--gold); font-size: 12px; font-weight: 700; letter-spacing: 1.2px; text-transform: uppercase; }}
.sec-head h2 {{ margin: 2px 0 0; font-size: 22px; }}
.sec-sub {{ color: var(--muted); font-size: 13px; max-width: 560px; }}

/* Dual Tier Strategy Grid */
.dual-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }}
.tier-card {{
  background: var(--card); border: 1px solid var(--line-soft); border-radius: var(--radius);
  padding: 22px 24px; position: relative; overflow: hidden;
}}
.tier-card.top-tier {{ border-color: rgba(236,192,101,0.34); background: linear-gradient(160deg, rgba(236,192,101,0.08), var(--card) 55%); }}
.tier-card.mid-tier {{ border-color: rgba(217,54,68,0.38); background: linear-gradient(160deg, rgba(217,54,68,0.10), var(--card) 55%); }}
.tier-eyebrow {{ font-size: 12px; font-weight: 700; letter-spacing: .6px; display: inline-flex; align-items: center; gap: 6px; padding: 3px 10px; border-radius: 99px; }}
.top-tier .tier-eyebrow {{ background: var(--gold-dim); color: var(--gold); }}
.mid-tier .tier-eyebrow {{ background: var(--crimson-dim); color: #ff7a86; }}
.tier-card h3 {{ margin: 10px 0 8px; font-size: 19px; }}
.kpi-row {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 14px 0; }}
.kpi {{
  background: rgba(8,11,19,0.55); border: 1px solid var(--line-soft);
  border-radius: 12px; padding: 10px 12px;
}}
.kpi .v {{ font-size: 20px; font-weight: 800; line-height: 1.2; }}
.kpi .k {{ font-size: 11.5px; color: var(--muted); margin-top: 3px; }}
.tier-list {{ margin: 0; padding-left: 18px; color: #cfd8ea; font-size: 13.5px; }}
.tier-list li {{ margin: 5px 0; }}

/* Filter bar & Hero Pool Table */
.filter-bar {{ display: flex; gap: 8px; flex-wrap: wrap; }}
.fbtn {{
  background: var(--card); color: var(--muted); border: 1px solid var(--line-soft);
  padding: 6px 14px; border-radius: 99px; cursor: pointer; font-size: 12.5px; font-weight: 600; transition: .15s;
}}
.fbtn:hover {{ color: var(--fg); border-color: rgba(255,255,255,0.22); }}
.fbtn.active {{ background: var(--gold-dim); color: var(--gold); border-color: rgba(236,192,101,0.45); }}
.table-wrap {{
  background: var(--card); border: 1px solid var(--line-soft); border-radius: var(--radius);
  overflow-x: auto;
}}
table {{ width: 100%; border-collapse: collapse; min-width: 920px; }}
th {{
  text-align: left; font-size: 12px; color: var(--muted); font-weight: 600;
  padding: 12px 14px; background: rgba(8,11,19,0.65); border-bottom: 1px solid var(--line-soft);
}}
td {{ padding: 11px 14px; border-bottom: 1px solid rgba(255,255,255,0.05); vertical-align: middle; }}
tr:last-child td {{ border-bottom: none; }}
tr:hover td {{ background: rgba(255,255,255,0.025); }}
.hero-cell {{ display: flex; align-items: center; gap: 11px; }}
.hero-av {{ width: 44px; height: 44px; border-radius: 10px; object-fit: cover; border: 1px solid rgba(236,192,101,.32); background: #0e1320; }}
.hero-name {{ font-weight: 700; font-size: 14px; }}
.hero-id {{ font-weight: 500; font-size: 11.5px; color: var(--muted); margin-left: 4px; }}
.hero-sub {{ font-size: 11.5px; color: var(--muted); }}
.badge {{ display: inline-block; padding: 3px 9px; border-radius: 99px; font-size: 11.5px; font-weight: 700; white-space: nowrap; }}
.badge-gold {{ background: var(--gold-dim); color: var(--gold); border: 1px solid rgba(236,192,101,.35); }}
.badge-ice {{ background: var(--ice-dim); color: var(--ice); border: 1px solid rgba(116,196,247,.32); }}
.badge-muted {{ background: rgba(255,255,255,0.06); color: var(--muted); }}
.badge-red {{ background: var(--crimson-dim); color: #ff8590; border: 1px solid rgba(217,54,68,.38); }}
.badge-ok {{ background: var(--ok-dim); color: var(--ok); }}
.own-num {{ font-size: 13px; margin-bottom: 5px; }}
.bar-track {{ width: 150px; height: 6px; border-radius: 99px; background: rgba(255,255,255,0.08); overflow: hidden; }}
.bar-fill {{ height: 100%; border-radius: 99px; }}
.bar-locked {{ background: linear-gradient(90deg, #d89b32, #f5d887); }}
.bar-pool {{ background: linear-gradient(90deg, #3c9be0, #8fd6ff); }}
.bar-done {{ background: #5a6680; }}
.tc-pill {{ font-size: 12px; padding: 3px 8px; border-radius: 6px; white-space: nowrap; }}
.tc-ok {{ background: var(--ok-dim); color: var(--ok); }}
.tc-warn {{ background: var(--warn-dim); color: var(--warn); }}
.cell-sm {{ font-size: 12.5px; color: #c0cadf; max-width: 210px; }}
.cell-verdict {{ font-size: 12.8px; color: #e8eefb; max-width: 280px; }}
.excl-note {{
  margin-top: 12px; padding: 12px 16px; border-radius: 12px;
  background: rgba(255,255,255,0.03); border: 1px dashed var(--line-soft);
  font-size: 12.5px; color: var(--muted);
}}

/* Interactive Supreme Wardrobe Cards */
.supreme-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
.sup-card {{
  background: var(--card); border: 1px solid var(--line); border-radius: 18px;
  overflow: hidden; display: grid; grid-template-columns: 270px 1fr;
}}
.sup-stage {{
  position: relative; background: radial-gradient(circle at 50% 40%, #242f4d, #0d1220);
  min-height: 390px; display: flex; align-items: center; justify-content: center; overflow: hidden;
}}
.sup-stage img {{
  width: 100%; height: 100%; object-fit: cover; object-position: top center;
  transition: opacity .22s ease;
}}
.stage-tag {{
  position: absolute; top: 12px; left: 12px; padding: 4px 10px; border-radius: 99px;
  font-size: 11.5px; font-weight: 700; background: rgba(10,14,24,0.82);
  border: 1px solid rgba(236,192,101,0.45); color: var(--gold);
  backdrop-filter: blur(8px);
}}
.orb-dock {{
  position: absolute; right: 12px; top: 50%; transform: translateY(-50%);
  display: flex; flex-direction: column; gap: 10px; padding: 10px 8px;
  border-radius: 99px; background: rgba(9,12,22,0.78);
  border: 1px solid rgba(255,255,255,0.14); backdrop-filter: blur(10px);
}}
.orb-btn {{
  width: 34px; height: 34px; border-radius: 50%; border: 2px solid rgba(255,255,255,0.28);
  cursor: pointer; position: relative; transition: .18s; padding: 0;
  box-shadow: 0 4px 12px rgba(0,0,0,0.45);
}}
.orb-btn:hover {{ transform: scale(1.1); }}
.orb-btn.active {{ border-color: var(--gold); transform: scale(1.14); box-shadow: 0 0 0 3px rgba(236,192,101,0.28); }}
.orb-btn::after {{
  content: attr(data-tip); position: absolute; right: 44px; top: 50%; transform: translateY(-50%);
  white-space: nowrap; font-size: 11.5px; font-weight: 600; color: #fff;
  background: rgba(11,15,26,0.92); padding: 4px 9px; border-radius: 6px;
  border: 1px solid rgba(236,192,101,.35); opacity: 0; pointer-events: none; transition: .15s;
}}
.orb-btn:hover::after, .orb-btn.active::after {{ opacity: 1; }}
.sup-body {{ padding: 20px 22px; display: flex; flex-direction: column; justify-content: space-between; }}
.sup-body h3 {{ margin: 6px 0 4px; font-size: 20px; }}
.sup-meta {{ font-size: 12.5px; color: var(--muted); margin-bottom: 12px; }}
.chroma-state-box {{
  background: rgba(8,11,19,0.58); border: 1px solid var(--line-soft);
  border-radius: 12px; padding: 12px 14px; margin: 10px 0 12px;
}}
.swatch-row {{ display: flex; align-items: center; gap: 10px; margin-bottom: 6px; }}
.orb-mini {{
  width: 22px; height: 22px; border-radius: 50%; flex-shrink: 0;
  border: 1.5px solid rgba(255,255,255,0.4);
}}
.state-name {{ font-weight: 700; font-size: 14px; color: var(--gold); }}
.state-desc {{ font-size: 12.8px; color: #cfd8ea; margin: 0; }}
.sup-foot {{
  border-top: 1px solid var(--line-soft); padding-top: 12px;
  font-size: 12.5px; color: var(--muted);
}}
.sup-foot b {{ color: var(--fg); }}

/* Redesign Showcase Grid */
.redesign-box {{
  margin-top: 22px; background: linear-gradient(145deg, rgba(168,24,34,0.12), rgba(22,29,47,0.96) 45%);
  border: 1px solid rgba(236,192,101,0.42); border-radius: 18px; padding: 22px 24px;
}}
.redesign-grid {{
  display: grid; grid-template-columns: 0.78fr 1fr 1fr 1fr 1fr; gap: 12px; margin-top: 14px;
}}
.rd-card {{
  background: #0e1320; border: 1px solid var(--line-soft); border-radius: 14px; overflow: hidden;
  display: flex; flex-direction: column;
}}
.rd-card.pick {{ border-color: var(--gold); box-shadow: 0 0 0 1px rgba(236,192,101,0.3); }}
.rd-card.old {{ opacity: 0.76; border-style: dashed; }}
.rd-card img {{ width: 100%; aspect-ratio: 3/4; object-fit: cover; object-position: top center; display: block; cursor: zoom-in; }}
.rd-cap {{ padding: 9px 10px; font-size: 12px; }}
.rd-cap b {{ display: block; color: var(--fg); margin-bottom: 2px; }}
.rd-cap span {{ color: var(--muted); font-size: 11.2px; }}
.notes-6 {{
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 16px;
}}
.note-item {{
  background: rgba(8,11,19,0.58); border: 1px solid var(--line-soft); border-radius: 11px;
  padding: 10px 12px; font-size: 12.4px; color: #d6dff0;
}}
.note-item b {{ color: var(--gold); display: block; margin-bottom: 3px; font-size: 12.8px; }}
/* Lightbox */
.lightbox {{
  position: fixed; inset: 0; z-index: 999; background: rgba(6,8,15,0.92);
  display: none; align-items: center; justify-content: center; padding: 24px; cursor: zoom-out;
}}
.lightbox.open {{ display: flex; }}
.lightbox img {{ max-height: 92vh; max-width: 92vw; border-radius: 12px; box-shadow: 0 24px 80px rgba(0,0,0,0.7); }}
@media (max-width: 1040px) {{
  .redesign-grid {{ grid-template-columns: 1fr 1fr; }}
  .notes-6 {{ grid-template-columns: 1fr; }}
}}
/* Benchmark Honey Card */
.bench-box {{
  background: linear-gradient(135deg, rgba(236,192,101,0.09), rgba(22,29,47,0.95) 55%);
  border: 1px solid rgba(236,192,101,0.34); border-radius: 18px;
  padding: 20px 24px; margin-bottom: 22px;
  display: grid; grid-template-columns: 310px 1fr; gap: 24px; align-items: center;
}}
.bench-pair {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
.bench-img {{
  background: radial-gradient(circle at 50% 45%, #282c3f, #101420);
  border-radius: 12px; overflow: hidden; border: 1px solid var(--line-soft); position: relative;
}}
.bench-img img {{ width: 100%; height: 215px; object-fit: contain; display: block; padding-top: 6px; }}
.bench-img span {{
  position: absolute; bottom: 6px; left: 50%; transform: translateX(-50%); white-space: nowrap;
  font-size: 11px; padding: 2px 8px; border-radius: 99px; background: rgba(10,13,22,0.86); color: #eef2fa;
  border: 1px solid var(--line-soft);
}}

/* Normal Chroma Candidate Cards */
.chroma-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; }}
.ch-card {{
  background: var(--card); border: 1px solid var(--line-soft); border-radius: 18px;
  overflow: hidden; display: flex; flex-direction: column;
}}
.ch-card.t1 {{ border-color: rgba(236,192,101,0.32); }}
.ch-visual {{
  position: relative; height: 320px;
  background: radial-gradient(circle at 50% 45%, #232d47, #0e1320);
  display: flex; align-items: center; justify-content: center; overflow: hidden;
}}
.ch-visual img {{ max-height: 100%; max-width: 100%; object-fit: contain; }}
.ch-top-badges {{
  position: absolute; top: 10px; left: 10px; right: 10px;
  display: flex; justify-content: space-between; align-items: center; gap: 6px;
}}
.alt-tabs {{
  position: absolute; bottom: 10px; left: 10px; display: flex; gap: 6px;
}}
.alt-btn {{
  background: rgba(11,14,23,0.82); color: var(--muted); border: 1px solid rgba(255,255,255,0.16);
  border-radius: 99px; padding: 4px 10px; font-size: 11.5px; cursor: pointer; font-weight: 600;
}}
.alt-btn.active {{ background: var(--gold); color: #1a1306; border-color: var(--gold); }}
.target-orb-badge {{
  position: absolute; bottom: 10px; right: 10px;
  display: flex; align-items: center; gap: 8px; padding: 6px 10px; border-radius: 99px;
  background: rgba(10,14,24,0.88); border: 1px solid rgba(236,192,101,0.45);
}}
.ch-body {{ padding: 18px; flex: 1; display: flex; flex-direction: column; gap: 10px; }}
.ch-title {{ display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }}
.ch-title h3 {{ margin: 0; font-size: 18px; }}
.ch-own {{ font-size: 12px; color: var(--muted); }}
.asset-checks {{ display: flex; gap: 6px; flex-wrap: wrap; }}
.chk {{ font-size: 11.5px; padding: 2px 8px; border-radius: 6px; background: var(--ok-dim); color: var(--ok); font-weight: 600; }}
.ch-spec {{
  background: rgba(8,11,19,0.52); border: 1px solid var(--line-soft);
  border-radius: 12px; padding: 11px 13px; font-size: 12.6px; color: #d4ddf0;
}}
.ch-spec ul {{ margin: 6px 0 0; padding-left: 16px; }}
.ch-spec li {{ margin: 4px 0; }}

/* Rules & UI Reference Strip */
.ui-strip {{
  margin-top: 22px; background: var(--card); border: 1px solid var(--line-soft);
  border-radius: var(--radius); padding: 18px 20px;
  display: grid; grid-template-columns: 1.15fr 1fr; gap: 22px; align-items: center;
}}
.ui-thumbs {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }}
.ui-thumbs figure {{ margin: 0; text-align: center; }}
.ui-thumbs img {{ width: 100%; border-radius: 10px; border: 1px solid var(--line-soft); display: block; }}
.ui-thumbs figcaption {{ font-size: 11.5px; color: var(--muted); margin-top: 5px; }}

/* Engineering Warning Box */
.alert-box {{
  background: linear-gradient(135deg, rgba(244,169,59,0.12), rgba(22,29,47,0.96) 65%);
  border: 1px solid rgba(244,169,59,0.45); border-left: 5px solid var(--warn);
  border-radius: var(--radius); padding: 18px 22px; margin: 20px 0;
}}
.alert-box h3 {{ margin: 0 0 8px; color: var(--warn); font-size: 16.5px; }}
.alert-box ol {{ margin: 8px 0 0; padding-left: 20px; font-size: 13.5px; color: #e9eef9; }}
.alert-box li {{ margin: 5px 0; }}

/* Spec 2-col */
.spec-grid {{ display: grid; grid-template-columns: 1.25fr 1fr; gap: 18px; }}
.panel {{
  background: var(--card); border: 1px solid var(--line-soft);
  border-radius: var(--radius); padding: 18px 20px;
}}
.panel h3 {{ margin: 0 0 12px; font-size: 16px; }}
.mini-tbl {{ width: 100%; border-collapse: collapse; min-width: 0; }}
.mini-tbl th, .mini-tbl td {{ padding: 8px 10px; font-size: 12.8px; border-bottom: 1px solid rgba(255,255,255,0.06); }}
.mini-tbl th {{ background: rgba(8,11,19,0.5); }}

/* Interactive Decision Checklist */
.dec-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
.dec-card {{
  background: var(--card); border: 1px solid var(--line-soft); border-radius: 14px; padding: 16px 18px;
}}
.dec-q {{ font-weight: 700; font-size: 14.5px; margin-bottom: 10px; display: flex; gap: 8px; align-items: center; }}
.dec-q span {{
  width: 22px; height: 22px; border-radius: 50%; background: var(--gold-dim); color: var(--gold);
  display: inline-flex; align-items: center; justify-content: center; font-size: 12px; flex-shrink: 0;
}}
.opt-list {{ display: flex; flex-direction: column; gap: 8px; }}
.opt-item {{
  display: flex; align-items: flex-start; gap: 9px; padding: 9px 11px; border-radius: 10px;
  border: 1px solid var(--line-soft); background: rgba(8,11,19,0.45); cursor: pointer;
  font-size: 13px; transition: .15s;
}}
.opt-item:hover {{ border-color: rgba(236,192,101,0.35); }}
.opt-item.selected {{ border-color: var(--gold); background: rgba(236,192,101,0.11); }}
.opt-item input {{ margin-top: 3px; accent-color: var(--gold); }}
.copy-bar {{
  margin-top: 16px; display: flex; align-items: center; justify-content: space-between; gap: 14px;
  background: var(--card-hi); border: 1px solid var(--line); border-radius: 14px; padding: 14px 18px; flex-wrap: wrap;
}}
.copy-preview {{ font-size: 12.5px; color: #dbe5f8; flex: 1; min-width: 260px; }}
.btn-copy {{
  background: linear-gradient(135deg, #e5b755, #c88e2b); color: #191204;
  border: none; border-radius: 10px; padding: 10px 18px; font-weight: 800; font-size: 13.5px;
  cursor: pointer; transition: .15s; white-space: nowrap;
}}
.btn-copy:hover {{ filter: brightness(1.08); transform: translateY(-1px); }}

@media (max-width: 1040px) {{
  .hero, .dual-grid, .supreme-grid, .bench-box, .ui-strip, .spec-grid, .dec-grid {{ grid-template-columns: 1fr; }}
  .chroma-grid {{ grid-template-columns: 1fr; }}
  .sup-card {{ grid-template-columns: 1fr; }}
  .sup-stage {{ min-height: 360px; }}
}}
</style>
</head>
<body>

<nav class="topnav">
  <div class="topnav-inner">
    <div class="brand"><span class="brand-dot"></span>X3 圣诞「换装 &amp; 染色皮肤」规划方案</div>
    <div class="nav-links">
      <a href="#s0">0. 双层账本</a>
      <a href="#s1">1. 至尊选角池</a>
      <a href="#s2">2. 圣诞双至尊换装</a>
      <a href="#s3">3. 普通染色设计</a>
      <a href="#s4">4. 规格 · 补丁 · 拍板</a>
    </div>
  </div>
</nav>

<div class="container">

  <!-- HERO -->
  <header class="hero">
    <div>
      <span class="hero-tag">2026-11-25 规划方案 · 衔接 HeroSkinChroma 配色系统</span>
      <h1>圣诞换装皮肤双轨规划：<br><span>至尊选角 + 普通染色设计</span></h1>
      <p class="hero-desc">
        在今日拍板「皮肤内切配色（整套双拼色珠、纯外观不加属性、服务端零改动）」底座之上，完成全游金色英雄至尊池盘点与圣诞普通染色皮肤选款设计，用最低美术与研发成本吃满第 3 包（12-23）平安夜~跨年消费潮。
      </p>
      <div class="hero-pills">
        <div class="pill">圣诞至尊：<b>爱莉希雅 + 赛米拉</b>（含传奇→至尊完整 GPT 稿）</div>
        <div class="pill">普通染色三绝色：<b>凌霜「圣夜松翠」· 露娜「霜夜星穹」· 夜玫瑰「圣夜绯绒」</b></div>
        <div class="pill">存量示范：<b>哈妮黑金 103603 零成本归位</b></div>
      </div>
    </div>
    <div class="hero-kv">
      <img src="{IMGS['kv_duo']}" alt="冰雪女王与圣夜骑士 套装KV">
      <div class="hero-kv-cap">已定圣诞双至尊概念 KV：冰雪女王·爱莉希雅 × 圣夜骑士·赛米拉</div>
    </div>
  </header>

  <!-- SECTION 0 -->
  <section id="s0">
    <div class="sec-head">
      <div>
        <div class="sec-num">SECTION 00 · STRATEGY &amp; DATA</div>
        <h2>核心判断：为什么必须「至尊换装 + 普通染色」双层并行？</h2>
      </div>
      <div class="sec-sub">数据来源：黑五日报 D12（11-25 19:00）、黑五福箱/万圣榜单结算、HeroSkin 全表实核</div>
    </div>

    <div class="dual-grid">
      <div class="tier-card top-tier">
        <span class="tier-eyebrow">👑 顶层 · 至尊皮肤换装（冲榜权益）</span>
        <h3>打超R 榜单内卷，不承担独立直购走量</h3>
        <div class="kpi-row">
          <div class="kpi"><div class="v" style="color:var(--gold)">19~20人</div><div class="k">单期获至尊实测人数</div></div>
          <div class="kpi"><div class="v">$500~1.5k</div><div class="k">仅卖持有者直购上限</div></div>
          <div class="kpi"><div class="v" style="color:var(--ok)">方向 ④</div><div class="k">深度皮肤新权益抓手</div></div>
        </div>
        <ul class="tier-list">
          <li><b>核心任务</b>：为阶段 1 福箱（爱莉希雅）和阶段 3 打飞艇（赛米拉）跨服榜前 20 增加独享换装排面，拉动榜内竞争深度。</li>
          <li><b>风险提示</b>：全服仅 ~20~40 人持有至尊，如果 `HeroSkinChroma` 系统只服务至尊，99% 玩家根本用不到。</li>
        </ul>
      </div>

      <div class="tier-card mid-tier">
        <span class="tier-eyebrow">💎 中坚层 · 普通染色皮肤（宽口径直购）</span>
        <h3>复刻并放大黑五哈妮黑金 $4,500 独立现金流</h3>
        <div class="kpi-row">
          <div class="kpi"><div class="v" style="color:#ff8590">$4,500</div><div class="k">哈妮黑金 D12 累计流水</div></div>
          <div class="kpi"><div class="v" style="color:var(--ok)">3.3%</div><div class="k">付费率（&gt;克里斯塔尔2.2%）</div></div>
          <div class="kpi"><div class="v">90 人</div><div class="k">$49.99 单包买家（ARPPU $50）</div></div>
        </div>
        <ul class="tier-list">
          <li><b>核心任务</b>：挑高覆盖英雄的现役史诗皮（自带 SBS + 俱乐部 9 支），做强反差圣诞染色直购，复用现役 `UIBlackGoldSkinPack` 换装视频壳。</li>
          <li><b>效率优势</b>：俱乐部直接走三级回退播原皮 9 支（首期 0 补片），服务端 0 改动，美术仅需换色母版 + 7.7s SBS + 换装视频。</li>
        </ul>
      </div>
    </div>
  </section>

  <!-- SECTION 1 -->
  <section id="s1">
    <div class="sec-head">
      <div>
        <div class="sec-num">SECTION 01 · SUPREME HERO ROSTER</div>
        <h2>哪些英雄做至尊皮肤？（全游金色英雄池审计）</h2>
      </div>
      <div class="filter-bar">
        <button class="fbtn active" data-filter="all">全部主力 (13)</button>
        <button class="fbtn" data-filter="locked">圣诞已定 (2)</button>
        <button class="fbtn" data-filter="pool">待用 / 1月池 (5)</button>
        <button class="fbtn" data-filter="done">已有至尊 (6)</button>
      </div>
    </div>

    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>英雄（Q4 金色）</th>
            <th>规划梯队</th>
            <th>历史拥有 / 付费人数</th>
            <th>显示门槛 (ShowTC)</th>
            <th>近期 / 圣诞占用</th>
            <th>选角结论与排期建议</th>
          </tr>
        </thead>
        <tbody>
          {build_hero_rows()}
        </tbody>
      </table>
    </div>
    <div class="excl-note">
      <b>明确排除名单</b>：① <b>霍普金斯 1034</b>（拥有 2,450，已有 7 款皮肤且为历史零持有重灾区，货架过挤）；② <b>维奥莱特 1028</b>（拥有 1,732 偏低，可作普通染色备选）；③ <b>佐伊 1051 (D60) 及尼西斯/雷娜/拉维耶/猫女/诺娃/海瑞克斯等赛季英雄</b>（显示门槛 D69~D335，全踩 D50 红线）；④ <b>VIP/活动专属极低拥有英雄</b>（克利欧佩特拉 46 / 克里斯塔尔 31 / 阿什顿 24 / 玛琳娜 14 / 海瑟 65 / 斯隆 33，卖皮易引发无英雄客诉）及 0 拥有未投放英雄（金明珠/莎拉/塞拉菲娜）。
    </div>
  </section>

  <!-- SECTION 2 -->
  <section id="s2">
    <div class="sec-head">
      <div>
        <div class="sec-num">SECTION 02 · CHRISTMAS SUPREME WARDROBE</div>
        <h2>圣诞双至尊换装配置（点击右侧双拼色珠实时预览）</h2>
      </div>
      <div class="sec-sub">沿用 11-20 已确认「骑士 &amp; 女王」概念图，演示接入 HeroSkinChroma 后的双珠切换效果</div>
    </div>

    <div class="supreme-grid">
      <!-- Queen Elysia -->
      <div class="sup-card" id="card-queen">
        <div class="sup-stage">
          <img id="img-queen" src="{IMGS['queen_before']}" alt="冰雪女王 爱莉希雅">
          <span class="stage-tag" id="tag-queen">霜雪王庭 · 原装</span>
          <div class="orb-dock">
            <button class="orb-btn active" data-card="queen" data-mode="before" data-tip="霜雪王庭（原装）"
              style="background:linear-gradient(135deg,#8CC8F0 50%,#F5E6C4 50%)"></button>
            <button class="orb-btn" data-card="queen" data-mode="after" data-tip="圣夜绯冕（圣诞换装）"
              style="background:linear-gradient(135deg,#9E1B24 50%,#E6B84C 50%)"></button>
          </div>
        </div>
        <div class="sup-body">
          <div>
            <span class="badge badge-gold">至尊 A · 阶段 1 福箱</span>
            <h3>爱莉希雅 · 冰雪女王 <span class="hero-id">1040</span></h3>
            <div class="sup-meta">挂位：阶段 1 福箱榜（12-08~15）先发原至尊 · 私密 #1 挂全程累充</div>
            <div class="chroma-state-box">
              <div class="swatch-row">
                <span class="orb-mini" id="swatch-queen" style="background:linear-gradient(135deg,#8CC8F0 50%,#F5E6C4 50%)"></span>
                <span class="state-name" id="name-queen">默认珠：霜雪王庭（#8CC8F0 / #F5E6C4）</span>
              </div>
              <p class="state-desc" id="desc-queen">白金冰晶长裙、极地王冠与雪杖，主打冷艳圣夜女皇气场，先在 12-08 福箱阶段 1 兑现原至尊排面。</p>
            </div>
          </div>
          <div class="sup-foot">
            <b>换装上线节奏</b>：12-23 第 3 包换装系统上线后，<b>12-24 平安夜推送解锁「圣夜绯冕」</b>，对已持至尊的超R 做二次激活。
          </div>
        </div>
      </div>

      <!-- Knight Samira -->
      <div class="sup-card" id="card-knight">
        <div class="sup-stage">
          <img id="img-knight" src="{IMGS['knight_before']}" alt="圣夜骑士 赛米拉 v2">
          <span class="stage-tag" id="tag-knight">霜银巡夜 v2 · 原装重设</span>
          <div class="orb-dock">
            <button class="orb-btn" data-card="knight" data-mode="leg_frost" data-tip="传奇版 · 霜银（前置）"
              style="background:linear-gradient(135deg,#253c63 50%,#94b8de 50%)"></button>
            <button class="orb-btn" data-card="knight" data-mode="leg_crimson" data-tip="传奇版 · 绯金（前置）"
              style="background:linear-gradient(135deg,#991c28 50%,#e8c882 50%)"></button>
            <button class="orb-btn active" data-card="knight" data-mode="before" data-tip="至尊 · 霜银巡夜（默认）"
              style="background:linear-gradient(135deg,#1F3659 50%,#D6E6F5 50%)"></button>
            <button class="orb-btn" data-card="knight" data-mode="after" data-tip="至尊 · 圣夜绯骑（换装）"
              style="background:linear-gradient(135deg,#8F1620 50%,#E5B94E 50%)"></button>
          </div>
        </div>
        <div class="sup-body">
          <div>
            <span class="badge badge-gold">至尊 B · 阶段 3 打飞艇 · 🆕 v2重设</span>
            <h3>赛米拉 · 圣夜骑士 <span class="hero-id">1017</span></h3>
            <div class="sup-meta">挂位：阶段 3 打飞艇榜（12-23~31）· 与换装系统同包上线</div>
            <div class="chroma-state-box">
              <div class="swatch-row">
                <span class="orb-mini" id="swatch-knight" style="background:linear-gradient(135deg,#1F3659 50%,#D6E6F5 50%)"></span>
                <span class="state-name" id="name-knight">默认珠：霜银巡夜 v2（#1F3659 / #D6E6F5）</span>
              </div>
              <p class="state-desc" id="desc-knight">露肩深 V 蓝银束腰铠甲 + 超高开衩露腿 + 过膝冰银高跟战靴 + 寒冰星环与冰晶骑枪，全面还原赛米拉性感女神气场。</p>
            </div>
          </div>
          <div class="sup-foot">
            <b>商业化建议</b>：至尊换装建议<b>绑定原至尊持有门槛</b>（$19.99~$29.99 权益包或随至尊高阶直出），严禁绕过榜单直售伤超R 心。
          </div>
        </div>
      </div>
    </div>

    <!-- NEW v3 GPT Redesign Showcase for Saint Night Knight (Legendary -> Supreme Ladder) -->
    <div class="redesign-box">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap">
        <div>
          <span class="badge badge-red">🆕 2026-11-26 GRFal GPT 完整阶梯：传奇(传说) → 至尊原装 → 至尊换装（点击放大）</span>
          <h3 style="margin:8px 0 4px;font-size:19px">圣夜骑士·赛米拉：传奇版（对标艾琳娜传说）→ 至尊版 完整进阶对照</h3>
        </div>
        <div style="font-size:12.5px;color:var(--muted)">原生 1536×2048 · 全部 GRFal GPT 正统 X3 厚涂画风 · 零描边零水印</div>
      </div>

      <div class="redesign-grid" style="grid-template-columns: repeat(6, 1fr);">
        <div class="rd-card pick">
          <img src="{IMGS['knight_leg_frost']}" alt="传奇版 霜银" class="zoomable">
          <div class="rd-cap"><b>🔷 传奇版 · 霜银</b><span>去星环/鹿角冠/大长摆，高开衩短裙+单手冰晶细剑</span></div>
        </div>
        <div class="rd-card pick">
          <img src="{IMGS['knight_leg_crimson']}" alt="传奇版 绯金" class="zoomable">
          <div class="rd-cap"><b>🔶 传奇版 · 绯金</b><span>红金短款骑士装+窄白毛边+冬青发夹+单手细剑</span></div>
        </div>
        <div class="rd-card pick">
          <img src="{IMGS['knight_before']}" alt="霜银巡夜 GPT-A" class="zoomable">
          <div class="rd-cap"><b>⭐ 至尊 · 霜银A</b><span>进阶大鹿角冠+寒冰新月环+拖地长摆+冰晶骑枪</span></div>
        </div>
        <div class="rd-card pick">
          <img src="{IMGS['knight_after']}" alt="圣夜绯骑 GPT-A" class="zoomable">
          <div class="rd-cap"><b>⭐ 至尊 · 绯骑A</b><span>与霜银A同姿同持枪！单肩雪白毛披+炽金圣环</span></div>
        </div>
        <div class="rd-card">
          <img src="{IMGS['knight_before_alt']}" alt="霜银巡夜 GPT-B" class="zoomable">
          <div class="rd-cap"><b>至尊 · 霜银B</b><span>交叉长腿+镂空金属高跟+完整星环（配对绯骑B）</span></div>
        </div>
        <div class="rd-card">
          <img src="{IMGS['knight_after_alt']}" alt="圣夜绯骑 GPT-B" class="zoomable">
          <div class="rd-cap"><b>至尊 · 绯骑B</b><span>与霜银B同姿！雪白毛披+圣诞树烛光殿堂</span></div>
        </div>
      </div>

      <div class="notes-6">
        <div class="note-item"><b>① 头饰 · 冰晶/鎏金鹿角女武神冠</b>双分支鹿角与王庭额冕一体成型，负形通透不压脸；寓意圣诞雪原驯鹿领航与女武神加冕。</div>
        <div class="note-item"><b>② 主体剪裁 · 露肩深 V 束腰铠甲</b>砍掉旧版高领长袖，还原赛米拉标志性的裸肩锁骨与丰满束腰曲线，单侧不对称肩甲/白绒毛披拉开力量与性感反差。</div>
        <div class="note-item"><b>③ 下装破局 · 超高开衩露腿 + 星链</b>彻底拿掉保守紧身裤，改用高腰分片王庭长摆（红金刺绣/白绒滚边）配大腿星芒腿环与过膝雕花高跟战靴，长腿视觉拉满。</div>
        <div class="note-item"><b>④ 至尊大标志物 · 圣夜星环光晕</b>对标艾琳娜新月光环，背后悬浮冰晶/炽金伯利恒星环，一秒与传说档拉开至尊级神格排场（传说档去掉光环与大长摆即可降维）。</div>
        <div class="note-item"><b>⑤ 专武 · 伯利恒星芒冰晶骑枪</b>实心清晰轮廓的冰晶/圣金礼仪长枪，八芒圣诞星护手居中发亮，斜握破开静态站姿的呆板感。</div>
        <div class="note-item"><b>⑥ 换装反差 · 冷霜巡夜 ↔ 暖绯圣宴</b>默认「霜银巡夜（蓝银寒冰）」对位「圣夜绯骑（红金丝绒 + 雪白毛披 + 冬青红果胸针）」，配色珠一键切换视觉反差拉爆。</div>
      </div>
    </div>
  </section>

  <!-- SECTION 3 -->
  <section id="s3">
    <div class="sec-head">
      <div>
        <div class="sec-num">SECTION 03 · NORMAL CHROMA SKIN DESIGN</div>
        <h2>普通染色皮肤设计（实核底皮立绘 + 配色方案）</h2>
      </div>
      <div class="sec-sub">所有候选底皮均已实核：自带 7.7s SBS 视频 + 俱乐部 9 支视频 + 圣诞零撞人</div>
    </div>

    <!-- Benchmark: Honey BlackGold -->
    <div class="bench-box">
      <div class="bench-pair">
        <div class="bench-img">
          <img src="{IMGS['honey_orig']}" alt="哈妮 原皮 103602">
          <span>原皮 103602 · 粉白</span>
        </div>
        <div class="bench-img">
          <img src="{IMGS['honey_bg']}" alt="哈妮 黑金 103603">
          <span style="color:var(--gold);border-color:rgba(236,192,101,.5)">黑金 103603 · 实卖 $4,500</span>
        </div>
      </div>
      <div>
        <span class="badge badge-gold">成功标杆 &amp; 存量零成本归位</span>
        <h3 style="margin:8px 0 6px;font-size:19px">哈妮「拉拉队长」黑金染色：已验证的 4 条赚钱规律</h3>
        <ul class="tier-list">
          <li><b>高覆盖底盘</b>：哈妮拥有 3,914 人（无显示门槛），且<b>不设原皮持有门槛</b>（若卡原皮拥有，买家池立刻缩水 90%）。</li>
          <li><b>0.5 秒色相反转</b>：粉白 → 曜石黑 + 香槟金，剪裁/花球/站姿完全不变，缩略图一眼辨识。</li>
          <li><b>换装视频驱动转化</b>：28s 真人手办换装视频 + `UIBlackGoldSkinPack` 壳，$49.99 跑出 <b>3.3% 付费率 / 90 买家</b>。</li>
          <li><b>圣诞顺手归位</b>：直接将 <code>103603</code> 配进 <code>HeroSkinChroma</code> 挂在 <code>103602</code> 下，零美术让 90 名老买家体验配色珠，同时自动修复黑金进俱乐部退回 <code>_0_</code> 的历史缺陷。</li>
        </ul>
      </div>
    </div>

    <!-- 3 Candidate Chroma Cards (Interactive Original <-> GPT Christmas Chroma) -->
    <div class="chroma-grid">

      <!-- Card 1: Frost -->
      <div class="ch-card t1">
        <div class="ch-visual" style="height:400px">
          <img id="img-frost" src="{IMGS['frost_xmas']}" alt="凌霜 104301 圣诞染色 圣夜松翠" class="zoomable" style="width:100%;height:100%;object-fit:cover;object-position:top center;">
          <div class="ch-top-badges">
            <span class="badge badge-gold">🥇 首选 T1 · 最稳基本盘</span>
            <span class="badge badge-ok">GRFal GPT 实图</span>
          </div>
          <div class="alt-tabs">
            <button class="alt-btn active" data-hero="frost" data-img="xmas">🎄 圣诞染色 · 圣夜松翠</button>
            <button class="alt-btn" data-hero="frost" data-img="qipao">原皮 104301（酒红）</button>
          </div>
          <div class="target-orb-badge">
            <span class="orb-mini" style="background:linear-gradient(135deg,#0D4A35 50%,#F2CE72 50%)"></span>
            <span style="font-size:12px;font-weight:700;color:var(--gold)">圣夜松翠</span>
          </div>
        </div>
        <div class="ch-body">
          <div class="ch-title">
            <h3>凌霜 · 圣夜松翠 <span class="hero-id">1043</span></h3>
            <span class="ch-own">拥有 <b>3,956</b>（超哈妮）</span>
          </div>
          <div class="asset-checks">
            <span class="chk">✓ D1 开服无门槛</span>
            <span class="chk">✓ 原皮 SBS 齐</span>
            <span class="chk">✓ 俱乐部 9 支齐</span>
          </div>
          <div class="ch-spec">
            <b>染色设计（原酒红旗袍 → 圣夜松翠 `#0D4A35 / #F2CE72`）</b>
            <ul>
              <li><b>强色相反转</b>：原皮已是酒红 → 彻底反相为<b>皇家圣诞松绿丝绒</b>，0.5 秒一眼辨识</li>
              <li><b>雪花冬青绣</b>：原金花改为<b>鎏金雪花 + 冬青叶刺绣</b>，领口/开衩加窄雪白毛边</li>
              <li><b>小件点睛</b>：正红宝石盘扣 + 红金冬青发簪 + 亮面红金高跟鞋，严格锁死原皮剪裁</li>
            </ul>
          </div>
        </div>
      </div>

      <!-- Card 2: Luna -->
      <div class="ch-card t1">
        <div class="ch-visual" style="height:400px">
          <img id="img-luna" src="{IMGS['luna_xmas']}" alt="露娜 104502 圣诞染色 霜夜星穹" class="zoomable" style="width:100%;height:100%;object-fit:cover;object-position:top center;">
          <div class="ch-top-badges">
            <span class="badge badge-ice">🥈 首选 T1 · 极强视觉反差</span>
            <span class="badge badge-ok">GRFal GPT 实图</span>
          </div>
          <div class="alt-tabs">
            <button class="alt-btn active" data-hero="luna" data-img="xmas">❄️ 圣诞染色 · 霜夜星穹</button>
            <button class="alt-btn" data-hero="luna" data-img="oiran">原皮 104502（白红）</button>
          </div>
          <div class="target-orb-badge">
            <span class="orb-mini" style="background:linear-gradient(135deg,#122A54 50%,#E6F0FF 50%)"></span>
            <span style="font-size:12px;font-weight:700;color:#fff">霜夜星穹</span>
          </div>
        </div>
        <div class="ch-body">
          <div class="ch-title">
            <h3>露娜 · 霜夜星穹 <span class="hero-id">1045</span></h3>
            <span class="ch-own">拥有 <b>2,993</b>（D35）</span>
          </div>
          <div class="asset-checks">
            <span class="chk">✓ D35 压线达标</span>
            <span class="chk">✓ 原皮 SBS 齐</span>
            <span class="chk">✓ 俱乐部 9 支齐</span>
          </div>
          <div class="ch-spec">
            <b>染色设计（原白红花魁 → 霜夜星穹 `#122A54 / #E6F0FF`）</b>
            <ul>
              <li><b>冷暖大反转</b>：原皮已是白底红花 → 反相为<b>午夜极光冰蓝丝绒和服</b>，衬黑皮白发绝美</li>
              <li><b>银金雪花绣</b>：樱花纹升级为<b>冰银+香槟金雪花冬青刺绣</b>，领缘加窄雪白毛边</li>
              <li><b>腰封与细节</b>：红腰封转<b>冰银鎏金大腰封 + 圣诞金铃流苏</b> + 蓝金雪花木屐</li>
            </ul>
          </div>
        </div>
      </div>

      <!-- Card 3: NightRose -->
      <div class="ch-card t1">
        <div class="ch-visual" style="height:400px">
          <img id="img-nr" src="{IMGS['nr_xmas']}" alt="夜玫瑰 104205 圣诞染色 圣夜绯绒" class="zoomable" style="width:100%;height:100%;object-fit:cover;object-position:top center;">
          <div class="ch-top-badges">
            <span class="badge badge-red">🥉 高定正红 · 晚宴大礼服</span>
            <span class="badge badge-ok">GRFal GPT 实图</span>
          </div>
          <div class="alt-tabs">
            <button class="alt-btn active" data-hero="nr" data-img="xmas">🎅 圣诞染色 · 圣夜绯绒</button>
            <button class="alt-btn" data-hero="nr" data-img="duchess">原皮 104205（宝蓝）</button>
          </div>
          <div class="target-orb-badge">
            <span class="orb-mini" style="background:linear-gradient(135deg,#8E1420 50%,#E8C068 50%)"></span>
            <span style="font-size:12px;font-weight:700;color:var(--gold)">圣夜绯绒</span>
          </div>
        </div>
        <div class="ch-body">
          <div class="ch-title">
            <h3>夜玫瑰 · 圣夜绯绒 <span class="hero-id">1042</span></h3>
            <span class="ch-own">拥有 <b>3,592</b>（D1）</span>
          </div>
          <div class="asset-checks">
            <span class="chk">✓ D1 无门槛</span>
            <span class="chk">✓ 原皮 SBS 齐</span>
            <span class="chk">✓ 俱乐部 9 支齐</span>
          </div>
          <div class="ch-spec">
            <b>染色设计（原冷宝蓝女公爵 → 圣夜绯绒 `#8E1420 / #E8C068`）</b>
            <ul>
              <li><b>蓝红极反差</b>：冷宝蓝礼服 → <b>圣诞深红丝绒 + 香槟金披风里衬 + 雪白绒毛边</b></li>
              <li><b>鎏金玫瑰边</b>：原银饰全升级为<b>古金玫瑰冬青镶边</b>，锁死黑纱眼罩与恶魔角</li>
              <li><b>靴枪联动</b>：蓝漆皮靴转<b>酒红漆皮金扣长靴</b>，肩扛步枪换红木鎏金雕花</li>
            </ul>
          </div>
        </div>
      </div>
    </div>

    <!-- Locked UI preview strip -->
    <div class="ui-strip">
      <div>
        <span class="badge badge-ice">客户端交互承接 · 已拍板 UI v2</span>
        <h3 style="margin:8px 0 8px;font-size:18px">普通染色进游戏怎么长？100% 复用今日拍板 UI</h3>
        <ul class="tier-list">
          <li><b>皮肤页</b>：染色皮肤 <code>IsHide=1</code> 折叠在原皮卡下（卡左上角亮迷你色点），右侧悬浮 45° 双拼色珠一键切换、隐藏属性栏。</li>
          <li><b>切色演出</b>：点色珠秒切试看；点「使用」播 3~4s 换装过场（从 28s 换装视频高潮段裁切），播完接 7.7s SBS 循环。</li>
          <li><b>礼包壳</b>：100% 沿用黑五验证的 <code>UIBlackGoldSkinPack</code>（<code>Pack.UIType=8</code> + <code>ActvType=87</code>），换皮只改配置与素材。</li>
        </ul>
      </div>
      <div class="ui-thumbs">
        <figure><img src="{IMGS['ui_01a']}" alt="原色穿戴中"><figcaption>原色穿戴 · 右侧色珠</figcaption></figure>
        <figure><img src="{IMGS['ui_01d']}" alt="染色穿戴中"><figcaption>切换染色 · 隐藏属性</figcaption></figure>
        <figure><img src="{IMGS['ui_02']}" alt="换装礼包弹窗"><figcaption>现役换装视频礼包壳</figcaption></figure>
      </div>
    </div>
  </section>

  <!-- SECTION 4 -->
  <section id="s4">
    <div class="sec-head">
      <div>
        <div class="sec-num">SECTION 04 · SPECS, PATCH &amp; SIGN-OFF</div>
        <h2>轻量化规格 · 工程必补红线 · 4 项拍板清单</h2>
      </div>
      <div class="sec-sub">拍完即可出首帧脚本、开 AI 产片并同步补丁给 Codex</div>
    </div>

    <div class="spec-grid">
      <div class="panel">
        <h3>📦 单款普通染色皮 · 轻量化美术与配置账本</h3>
        <table class="mini-tbl">
          <thead><tr><th>模块</th><th>规格与红线</th><th>成本节省</th></tr></thead>
          <tbody>
            <tr><td><b>换色主稿 + 派生</b></td><td>1152×2048 喂原皮锁脸/画风 → 立绘/英雄卡(下巴157)/头像</td><td>免概念设计与姿势试错</td></tr>
            <tr><td><b>展示 SBS</b></td><td>1216×1080 30fps 7.7s 左彩右 alpha ≤6Mbps</td><td>动作沿用原皮；排行卡参数照抄</td></tr>
            <tr><td><b>礼包换装视频</b></td><td>9:16 20~28s（真人手换衣 + 角色收势），主体在上 2/3</td><td>复用黑金分镜与礼包壳</td></tr>
            <tr><td><b>切色过场</b></td><td>3~4s 短片（配 <code>TransitionVideoDK</code>），可跳过</td><td>直接从 28s 视频高潮段裁切</td></tr>
            <tr><td><b>俱乐部 9 支</b></td><td><b>圣诞首期不出</b>，靠三级回退播原皮 9 支</td><td>省 9 支视频，卖爆再线性补</td></tr>
            <tr><td><b>配置 &amp; 属性</b></td><td><code>HeroSkin</code>(IsHide=1, 属性0) + <code>HeroSkinChroma</code></td><td>服务端 0 改动</td></tr>
          </tbody>
        </table>
      </div>

      <div class="panel">
        <h3>💰 商业化排期与定价建议（12-23 第 3 包上线）</h3>
        <ul class="tier-list" style="margin-top:8px">
          <li><b>上线节点</b>：随第 3 包（12-16 封包 / 12-23 上线）与配色珠系统同步推出，吃满 <b>12-24 平安夜 ~ 12-31 跨年</b>消费窗。</li>
          <li><b>方案 A（照黑金稳印钞）</b>：单款 <b>$49.99 限购 1</b>（染色皮 + 圣诞鉴藏宝箱/橙箱 + 钻/VIP），对标哈妮黑金 3.3% / $4,500 模型。</li>
          <li><b>方案 B（2 款 AB 分档测转化，推荐）</b>：
            <br/>• <b>凌霜·圣夜绯金</b> 走 <b>$49.99 重加赠</b>（保高 ARPPU 基本盘）；
            <br/>• <b>露娜·雪夜霜绯</b> 走 <b>$19.99~$29.99 轻加赠</b>（专打中大R $100 以下转化，验证付费率能否从 3.3% 拉升至 6%+）。</li>
          <li><b>严守染色边界</b>：绝不新增王冠/大武器/大披风/坐骑，避免侵蚀传说与至尊档位价值。</li>
        </ul>
      </div>
    </div>

    <div class="alert-box">
      <h3>⚠️ 提前拦住 1 个线上 P0 隐患：必须补进《皮肤内切配色开发交接单》</h3>
      <div style="font-size:13.2px;color:#f7e4bc">
        普通染色皮照黑金允许<b>「未拥有原皮直接购买」</b>，玩家会出现「没有 <code>BaseSkinID</code>（如 104301）但拥有染色（如 104305）」状态。需在 <code>UIHeroInfo.Skin.cs</code> 补 3 条逻辑（增量 &lt;15 行代码）：
      </div>
      <ol>
        <li><b>原皮卡解锁态</b>：改为判定 <code>HasSkin(BaseSkinID) || HasAnyChroma(BaseSkinID)</code>，不再只判原皮，防止无原皮买家买了穿不上；</li>
        <li><b>默认选中珠</b>：未拥有原色但已拥有染色时，点开卡片自动默认高亮已拥有的染色珠（原色珠挂锁 <code>🔒</code>）；</li>
        <li><b>俱乐部回退校验</b>：三级回退按 <code>BaseSkinID</code> 查本地视频存在性（<code>ResourceMgr.Exists</code>），不校验玩家是否拥有原皮，保证进俱乐部正常播原皮 9 支。</li>
      </ol>
    </div>

    <!-- Interactive Sign-off Checklist -->
    <div class="dec-grid" id="dec-grid">
      <div class="dec-card" data-q="1" data-title="圣诞至尊2人">
        <div class="dec-q"><span>1</span>圣诞至尊 2 人确认</div>
        <div class="opt-list">
          <label class="opt-item selected"><input type="radio" name="q1" value="维持爱莉希雅(冰雪女王)+赛米拉(圣夜骑士)，露娜/琥珀留1月" checked><span><b>推荐</b>：维持 11-20 已定「爱莉希雅 + 赛米拉」，露娜/琥珀留 1 月池</span></label>
          <label class="opt-item"><input type="radio" name="q1" value="启用露娜(1045)替补其中一位圣诞至尊"><span>备选：启用 <b>露娜 (1045)</b> 替补其中一位</span></label>
        </div>
      </div>

      <div class="dec-card" data-q="2" data-title="至尊换装获取">
        <div class="dec-q"><span>2</span>至尊换装的获取门槛</div>
        <div class="opt-list">
          <label class="opt-item selected"><input type="radio" name="q2" value="限原至尊持有者解锁($19.99~$29.99权益包或随至尊附赠)，主打冲榜" checked><span><b>推荐</b>：限原至尊持有者解锁（低价权益包或附赠），保护前 20 排面</span></label>
          <label class="opt-item"><input type="radio" name="q2" value="不设原至尊门槛，$49.99独立直售"><span>备选：不设门槛 $49.99 直售（注意：易伤冲榜超R）</span></label>
        </div>
      </div>

      <div class="dec-card" data-q="3" data-title="普通染色选款">
        <div class="dec-q"><span>3</span>普通染色选款与数量（均含哈妮黑金归位）</div>
        <div class="opt-list">
          <label class="opt-item selected"><input type="radio" name="q3" value="全上3款圣诞高定色：凌霜(圣夜松翠)+露娜(霜夜星穹)+夜玫瑰(圣夜绯绒)+哈妮黑金归位" checked><span><b>推荐全上 3 款</b>：松绿(凌霜) + 冰蓝(露娜) + 绯红(夜玫瑰) + 哈妮归位</span></label>
          <label class="opt-item"><input type="radio" name="q3" value="先上2款：凌霜(圣夜松翠)+露娜(霜夜星穹)+哈妮黑金归位"><span>保守 2 款：凌霜「圣夜松翠」+ 露娜「霜夜星穹」+ 哈妮黑金归位</span></label>
          <label class="opt-item"><input type="radio" name="q3" value="先上2款：凌霜(圣夜松翠)+夜玫瑰(圣夜绯绒)+哈妮黑金归位"><span>红绿双爆 2 款：凌霜「圣夜松翠」+ 夜玫瑰「圣夜绯绒」+ 哈妮归位</span></label>
        </div>
      </div>

      <div class="dec-card" data-q="4" data-title="普通染色定价">
        <div class="dec-q"><span>4</span>普通染色定价与原皮门槛</div>
        <div class="opt-list">
          <label class="opt-item selected"><input type="radio" name="q4" value="无原皮门槛；双档AB测：凌霜$49.99重加赠 + 露娜$19.99~$29.99轻包" checked><span><b>推荐</b>：无原皮门槛；2 款跑双档（$49.99 重加赠 + $19.99~$29.99 轻包）</span></label>
          <label class="opt-item"><input type="radio" name="q4" value="无原皮门槛；统一$49.99照搬黑金重加赠"><span>稳妥：无原皮门槛；统一 $49.99 照搬哈妮黑金</span></label>
        </div>
      </div>
    </div>

    <div class="copy-bar">
      <div class="copy-preview" id="copy-preview"></div>
      <button class="btn-copy" id="btn-copy">一键复制拍板结论</button>
    </div>
  </section>
</div>

<div class="lightbox" id="lightbox"><img id="lb-img" src="" alt="放大预览"></div>

<script>
const SUPREME_DATA = {{
  queen: {{
    before: {{
      img: "{IMGS['queen_before']}",
      tag: "霜雪王庭 · 原装",
      swatch: "linear-gradient(135deg,#8CC8F0 50%,#F5E6C4 50%)",
      name: "默认珠：霜雪王庭（#8CC8F0 / #F5E6C4）",
      desc: "白金冰晶长裙、极地王冠与雪杖，主打冷艳圣夜女皇气场，先在 12-08 福箱阶段 1 兑现原至尊排面。"
    }},
    after: {{
      img: "{IMGS['queen_after']}",
      tag: "圣夜绯冕 · 平安夜换装",
      swatch: "linear-gradient(135deg,#9E1B24 50%,#E6B84C 50%)",
      name: "换装珠：圣夜绯冕（#9E1B24 / #E6B84C）",
      desc: "升级立领王袍、深红织锦 V 甲、冰棱袖口与晶格雪杖，12-23/24 平安夜解锁，给福箱至尊持有者二次惊喜。"
    }}
  }},
  knight: {{
    leg_frost: {{
      img: "{IMGS['knight_leg_frost']}",
      tag: "传奇版 · 霜银（前置）",
      swatch: "linear-gradient(135deg,#253c63 50%,#94b8de 50%)",
      name: "传奇前置：霜银骑士（无星环 / 无鹿角大冠）",
      desc: "对标艾琳娜传说 104702：露肩短款蓝银束腰 + 高开衩不对称短裙 + 及膝绑带战靴 + 单手冰晶细剑，性感利落且给至尊留足质变空间。"
    }},
    leg_crimson: {{
      img: "{IMGS['knight_leg_crimson']}",
      tag: "传奇版 · 绯金（前置）",
      swatch: "linear-gradient(135deg,#991c28 50%,#e8c882 50%)",
      name: "传奇前置：绯金骑士（圣诞味更浓）",
      desc: "红金丝绒短款束腰 + 窄雪白毛边 + 冬青发夹 + 单手星晶细剑，去掉星环与大长摆，与圣夜绯骑至尊形成阶梯跃升。"
    }},
    before: {{
      img: "{IMGS['knight_before']}",
      tag: "至尊 · 霜银巡夜（默认）",
      swatch: "linear-gradient(135deg,#1F3659 50%,#D6E6F5 50%)",
      name: "默认珠：霜银巡夜（#1F3659 / #D6E6F5）",
      desc: "进阶升级：大鹿角女武神冠 + 背后寒冰新月星环 + 拖地王庭高开衩长摆 + 过膝雕花高跟战靴 + 冰晶大骑枪。"
    }},
    after: {{
      img: "{IMGS['knight_after']}",
      tag: "至尊 · 圣夜绯骑（圣诞换装）",
      swatch: "linear-gradient(135deg,#8F1620 50%,#E5B94E 50%)",
      name: "换装珠：圣夜绯骑（#8F1620 / #E5B94E）",
      desc: "与霜银 A 完全同姿势同持枪！升级皇家深红丝绒 + 单肩雪白毛披（冬青红果星徽）+ 白绒大长摆 + 炽金圣环。"
    }}
  }}
}};

const ALT_IMGS = {{
  frost: {{ xmas: "{IMGS['frost_xmas']}", qipao: "{IMGS['frost_qipao']}" }},
  luna: {{ xmas: "{IMGS['luna_xmas']}", oiran: "{IMGS['luna_oiran']}" }},
  nr: {{ xmas: "{IMGS['nr_xmas']}", duchess: "{IMGS['nr_duchess']}" }}
}};

// 1. Hero pool filter
document.querySelectorAll('.fbtn').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('.fbtn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const f = btn.dataset.filter;
    document.querySelectorAll('.pool-row').forEach(tr => {{
      tr.style.display = (f === 'all' || tr.dataset.tier === f) ? '' : 'none';
    }});
  }});
}});

// 2. Supreme orb switcher
document.querySelectorAll('.orb-btn').forEach(btn => {{
  btn.addEventListener('click', () => {{
    const card = btn.dataset.card;
    const mode = btn.dataset.mode;
    const d = SUPREME_DATA[card][mode];
    btn.parentElement.querySelectorAll('.orb-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const imgEl = document.getElementById('img-' + card);
    imgEl.style.opacity = '0.25';
    setTimeout(() => {{
      imgEl.src = d.img;
      imgEl.style.opacity = '1';
    }}, 110);
    document.getElementById('tag-' + card).textContent = d.tag;
    document.getElementById('swatch-' + card).style.background = d.swatch;
    document.getElementById('name-' + card).textContent = d.name;
    document.getElementById('desc-' + card).textContent = d.desc;
  }});
}});

// 3. Normal chroma alt base skin toggle
document.querySelectorAll('.alt-btn').forEach(btn => {{
  btn.addEventListener('click', () => {{
    const hero = btn.dataset.hero;
    const key = btn.dataset.img;
    btn.parentElement.querySelectorAll('.alt-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('img-' + hero).src = ALT_IMGS[hero][key];
  }});
}});

// 4. Decision checklist & copy
function buildDecisionText() {{
  const parts = [];
  document.querySelectorAll('.dec-card').forEach(card => {{
    const q = card.dataset.q;
    const title = card.dataset.title;
    const checked = card.querySelector('input:checked');
    if (checked) parts.push(`${{q}})${{title}}：${{checked.value}}`);
  }});
  return '【圣诞换装&染色拍板】' + parts.join('；');
}}
function refreshDecisionUI() {{
  document.querySelectorAll('.opt-item').forEach(el => {{
    el.classList.toggle('selected', el.querySelector('input').checked);
  }});
  document.getElementById('copy-preview').textContent = buildDecisionText();
}}
document.querySelectorAll('.dec-card input').forEach(inp => inp.addEventListener('change', refreshDecisionUI));
refreshDecisionUI();

document.getElementById('btn-copy').addEventListener('click', () => {{
  const txt = buildDecisionText();
  navigator.clipboard.writeText(txt).then(() => {{
    const b = document.getElementById('btn-copy');
    b.textContent = '✓ 已复制，直接粘贴回对话';
    setTimeout(() => b.textContent = '一键复制拍板结论', 2200);
  }});
}});

// 5. Lightbox zoom
const lb = document.getElementById('lightbox');
const lbImg = document.getElementById('lb-img');
document.querySelectorAll('.zoomable').forEach(img => {{
  img.addEventListener('click', () => {{ lbImg.src = img.src; lb.classList.add('open'); }});
}});
lb.addEventListener('click', () => lb.classList.remove('open'));
</script>
</body>
</html>
'''

os.makedirs(OUT_DIR, exist_ok=True)
with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(HTML)

size_mb = os.path.getsize(OUT_HTML) / (1024 * 1024)
print(f"[OK] Wrote {OUT_HTML} ({size_mb:.2f} MB)")
