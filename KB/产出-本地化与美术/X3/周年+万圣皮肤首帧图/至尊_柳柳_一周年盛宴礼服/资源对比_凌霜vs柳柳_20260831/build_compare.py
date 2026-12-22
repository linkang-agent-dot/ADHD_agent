from __future__ import annotations

import base64
import io
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageOps


ROOT = Path(r"C:\ADHD_agent\worktrees\x3-client-liuliu-supreme-final-20260831\client")
OUT = Path(r"C:\ADHD_agent\KB\产出-本地化与美术\X3\周年+万圣皮肤首帧图\至尊_柳柳_一周年盛宴礼服\资源对比_凌霜vs柳柳_20260831")
FINAL = Path(r"C:\ADHD_agent\KB\产出-本地化与美术\X3\周年+万圣皮肤首帧图\至尊_柳柳_一周年盛宴礼服\FINAL_柳柳至尊v5_整包_20260831")
SKIN = ROOT / "Assets/Res/UI/Spirits/Skin"
VIDEO = ROOT / "Assets/Res/Video/HeroClubVideo"
MEMORY = ROOT / "Assets/Resources/MemorialCardUpgrade"
ACTIVITY = ROOT / "Assets/Res/UI/Spirits/ActivityImg_Download"
ROLE_FULL = ROOT / "Assets/Res/UI/Spirits/Role/FullLength"
ROLE_CARD = ROOT / "Assets/Res/UI/Spirits/Role/HeroCard"
ROLE_ICON = ROOT / "Assets/Res/UI/Spirits/Role/Character Portraits"
SUPREME_UI = ROOT / "Assets/Res/UI/Spirits/HeroSupremeSet"
AVATAR_FRAME = ROOT / "Assets/Res/UI/Spirits/Personalise/AvatarFrame"


def jpeg_data(image: Image.Image, size=(560, 760), quality=82) -> str:
    image = image.convert("RGBA")
    canvas = Image.new("RGBA", size, (7, 14, 27, 255))
    fitted = ImageOps.contain(image, size, Image.Resampling.LANCZOS)
    canvas.alpha_composite(fitted, ((size[0] - fitted.width) // 2, (size[1] - fitted.height) // 2))
    rgb = canvas.convert("RGB")
    buf = io.BytesIO()
    rgb.save(buf, format="JPEG", quality=quality, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def image_data(path: Path, size=(560, 760)) -> str:
    with Image.open(path) as im:
        return jpeg_data(im, size=size)


def video_frame_data(path: Path, second: float, sbs_left=False, size=(560, 760)) -> str:
    vf = "crop=iw/2:ih:0:0" if sbs_left else "null"
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", str(second), "-i", str(path),
        "-frames:v", "1", "-vf", vf, "-f", "image2pipe", "-vcodec", "png", "-",
    ]
    raw = subprocess.check_output(cmd)
    with Image.open(io.BytesIO(raw)) as im:
        return jpeg_data(im, size=size)


def video_spec(path: Path) -> str:
    cmd = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate", "-show_entries", "format=duration",
        "-of", "json", str(path),
    ]
    data = json.loads(subprocess.check_output(cmd, text=True, encoding="utf-8"))
    stream = data["streams"][0]
    duration = float(data["format"]["duration"])
    return f'{stream["width"]}×{stream["height"]} · {stream["r_frame_rate"]} · {duration:.2f}s'


def card(eyebrow: str, title: str, image: str, note: str, badge: str = "") -> str:
    badge_html = f'<span class="badge {badge}">{badge}</span>' if badge else ""
    return f"""
    <article class="visual-card">
      <div class="visual-media"><img src="{image}" alt="{title}"></div>
      <div class="visual-copy"><small>{eyebrow}</small><h3>{title}</h3><p>{note}</p>{badge_html}</div>
    </article>
    """


def li(items: list[str]) -> str:
    return "".join(f"<li>{x}</li>" for x in items)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    frost_bg = image_data(SKIN / "img_heros_card_skin_bg_frost_104303.png")
    liuliu_bg = image_data(SKIN / "img_heros_card_skin_bg_liuliu_101402.png")
    frost_idle = video_frame_data(VIDEO / "RoleF1043_104303_idle_sbs.mp4", 2.0, True)
    liuliu_idle_current = video_frame_data(VIDEO / "RoleF1014_101402_idle_sbs.mp4", 2.0, True)
    frost_greet = video_frame_data(VIDEO / "RoleF1043_104303_greet_sbs.mp4", 2.0, True)
    liuliu_greet_current = video_frame_data(VIDEO / "RoleF1014_101402_greet_sbs.mp4", 2.0, True)

    frost_first = [
        image_data(SKIN / "img_heroclub_frost_104303_interact_drink_locked_firstframe.png"),
        image_data(SKIN / "img_heroclub_frost_104303_interact_whisper_locked_firstframe.png"),
        image_data(SKIN / "img_heroclub_frost_104303_interact_intimate_locked_firstframe.png"),
    ]
    liuliu_first = [
        image_data(FINAL / "互动首帧图/互动首帧_01_近身干杯.png"),
        image_data(FINAL / "互动首帧图/互动首帧_02_单右手短抚摸.png"),
        image_data(FINAL / "互动首帧图/互动首帧_03_低腰私密内搭_取15s.png"),
    ]
    frost_memory = image_data(MEMORY / "Frost/frost_t2_face1.png")
    liuliu_memory = image_data(MEMORY / "Liuliu/liuliu_t2_face1.png")
    frost_activity = image_data(ACTIVITY / "img_Activity_anniv_crafting_bg_frost.png")
    liuliu_activity = image_data(ACTIVITY / "img_Activity_anniv_crafting_bg_liuliu.png")
    frost_interact_bg = image_data(SKIN / "img_heroclub_frost_104303_interact_frame_bg.png")
    liuliu_interact_bg = image_data(SKIN / "img_heroclub_liuliu_101402_interact_frame_bg.png")

    frost_full_legend = image_data(ROLE_FULL / "Role_F_43_Skin02.png")
    frost_full_supreme = image_data(ROLE_FULL / "Role_F_43_Skin03.png")
    liuliu_full_legend_reused = image_data(ROLE_FULL / "Role_F_14_Lv1.png")
    liuliu_supreme_master = image_data(FINAL / "00_柳柳至尊v5_最终首帧.png")
    liuliu_full_supreme = image_data(ROLE_FULL / "Role_F_14_Skin02.png")

    frost_card_legend = image_data(ROLE_CARD / "Role_C_43_Skin02.png")
    frost_card_supreme = image_data(ROLE_CARD / "Role_C_43_Skin03.png")
    liuliu_card_legend = image_data(ROLE_CARD / "Role_C_14_Skin01.png")
    liuliu_card_supreme = image_data(ROLE_CARD / "Role_C_14_Skin02.png")

    frost_icon_legend = image_data(ROLE_ICON / "Img_C_H_43_Skin02.png", size=(560, 560))
    frost_icon_supreme = image_data(ROLE_ICON / "Img_C_H_43_Skin03.png", size=(560, 560))
    liuliu_icon_legend = image_data(ROLE_ICON / "Img_C_H_14_Skin01.png", size=(560, 560))
    liuliu_icon_supreme = image_data(ROLE_ICON / "Img_C_H_14_Skin02.png", size=(560, 560))
    generic_skin_component = image_data(SUPREME_UI / "img_hero_supremeset_icon_skin.png", size=(560, 560))
    generic_title_component = image_data(SUPREME_UI / "img_hero_supremeset_icon_title.png", size=(560, 560))
    frost_frame_component = image_data(AVATAR_FRAME / "Img_Player_AvatarFrame_anniv_frost_supreme.png", size=(560, 560))
    liuliu_frame_component = image_data(AVATAR_FRAME / "Img_Player_AvatarFrame_anniv_liuliu_supreme.png", size=(560, 560))

    visuals = "".join([
        card("皮肤卡背景 · Unity 已接入", "凌霜 104303", frost_bg, "背景、卡框、至尊标题三件齐全。", "READY"),
        card("皮肤卡背景 · Unity 已接入", "柳柳 101402", liuliu_bg, "背景、专属卡框、互动背景、至尊标题均已接入。", "READY"),
        card("Idle SBS · 现役", "凌霜至尊 Idle", frost_idle, video_spec(VIDEO / "RoleF1043_104303_idle_sbs.mp4"), "READY"),
        card("Idle SBS · Unity 当前", "柳柳 v5 动作 Pose", liuliu_idle_current, video_spec(VIDEO / "RoleF1014_101402_idle_sbs.mp4") + "；已规范为 30fps。", "READY"),
        card("Greet SBS · 现役", "凌霜至尊 Greet", frost_greet, video_spec(VIDEO / "RoleF1043_104303_greet_sbs.mp4"), "READY"),
        card("Greet SBS · Unity 当前", "柳柳 v5 外装 Greet", liuliu_greet_current, video_spec(VIDEO / "RoleF1014_101402_greet_sbs.mp4") + "；全身进场，30fps。", "READY"),
        card("纪念卡 T2", "凌霜卡面", frost_memory, "4 张静态 + 2 条动态，完整。", "READY"),
        card("纪念卡 T2", "柳柳卡面", liuliu_memory, "4 张静态 + 2 条动态，另有 T1 回忆图，完整。", "READY"),
        card("周年包装", "凌霜锻造主题", frost_activity, "锻造 8 + 航海 2 + 至尊头像框 1。", "READY"),
        card("周年包装", "柳柳锻造主题", liuliu_activity, "锻造 8 + 航海 2 + 至尊头像框 1，与凌霜齐平。", "READY"),
    ])

    first_cards = "".join([
        card("凌霜 · 层 1", "共饮锁帧", frost_first[0], "已在 Unity + DisplayKey。", "READY"),
        card("柳柳 · 层 1", "近身干杯", liuliu_first[0], "Unity、Display、Path、HeroSkin 四层已接。", "READY"),
        card("凌霜 · 层 2", "耳语锁帧", frost_first[1], "已在 Unity + DisplayKey。", "READY"),
        card("柳柳 · 层 2", "3 秒拥入帧", liuliu_first[1], "Unity、Display、Path、HeroSkin 四层已接。", "READY"),
        card("凌霜 · 层 3", "亲昵锁帧", frost_first[2], "已在 Unity + DisplayKey。", "READY"),
        card("柳柳 · 层 3", "15 秒私密内搭帧", liuliu_first[2], "Unity、Display、Path、HeroSkin 四层已接。", "READY"),
    ])

    hero_ui_cards = "".join([
        card("英雄界面全身立绘 · 传说", "凌霜 Skin02", frost_full_legend, "独立 FullLength，皮肤身份完整。", "READY"),
        card("英雄界面全身立绘 · 传说", "柳柳 Skin01", liuliu_full_legend_reused, "配置仍复用晋升立绘 Role_F_14_Lv1，不是礼服专属 FullLength。", "GAP"),
        card("英雄界面全身立绘 · 至尊", "凌霜 Skin03", frost_full_supreme, "独立至尊 FullLength，已落 Unity。", "READY"),
        card("英雄界面全身立绘 · 至尊", "柳柳 Skin02", liuliu_full_supreme, "独立至尊 FullLength 已落 Unity 并注册 DK。", "READY"),
        card("英雄选择卡 · 传说", "凌霜 Role_C_43_Skin02", frost_card_legend, "传说卡面独立。", "READY"),
        card("英雄选择卡 · 传说", "柳柳 Role_C_14_Skin01", liuliu_card_legend, "传说卡面已存在。", "READY"),
        card("英雄选择卡 · 至尊", "凌霜 Role_C_43_Skin03", frost_card_supreme, "至尊卡面独立，并叠专属 SkinListFrame。", "READY"),
        card("英雄选择卡 · 至尊", "柳柳 Role_C_14_Skin02", liuliu_card_supreme, "独立 HeroCard 与柳柳专属列表框均已落 Unity。", "READY"),
    ])

    item_icon_cards = "".join([
        card("皮肤道具 ICON · 传说", "凌霜 Img_C_H_43_Skin02", frost_icon_legend, "道具 5304302 已指向传说皮肤头像。", "READY"),
        card("皮肤道具 ICON · 传说", "柳柳 Img_C_H_14_Skin01", liuliu_icon_legend, "道具 53014 的传说礼服 ICON 已存在。", "READY"),
        card("皮肤道具 ICON · 至尊", "凌霜 Img_C_H_43_Skin03", frost_icon_supreme, "至尊角色头像已落 Unity，可用于英雄与道具展示。", "READY"),
        card("皮肤头像 ICON · 至尊", "柳柳 Img_C_H_14_Skin02", liuliu_icon_supreme, "专属至尊角色头像已用于 HeroSkin；套装进阶道具继续沿用通用组件 ICON。", "READY"),
        card("至尊套装组件 · 高级皮肤", "通用皮肤组件 ICON", generic_skin_component, "5304311 / 5301411 共用；功能有，但角色识别度低。", "SHARED"),
        card("至尊套装组件 · 主题头像框", "凌霜专属头像框", frost_frame_component, "角色专属，已注册。", "READY"),
        card("至尊套装组件 · 主题头像框", "柳柳专属头像框", liuliu_frame_component, "实体与 DK 已存在。", "READY"),
        card("至尊套装组件 · 头衔", "通用头衔组件 ICON", generic_title_component, "两位角色共用；配置仍需确认投放/凭证口径。", "SHARED"),
    ])

    interaction_bg_cards = "".join([
        card("互动界面背景 · Unity 现役", "凌霜专属互动框背景", frost_interact_bg, "独立于三张锁帧，负责 Cg 底层和锁态界面统一氛围。", "READY"),
        card("互动界面背景 · Unity 现役", "柳柳蓝金私人套房", liuliu_interact_bg, "独立资源、Display、Path、HeroSkin 均已接入。", "READY"),
    ])

    frost_ui = [
        "皮肤卡背景", "皮肤卡框", "至尊标题", "互动框背景", "层1锁帧", "层2锁帧", "层3锁帧",
    ]
    liuliu_ui_ready = ["至尊 FullLength", "至尊头像 ICON", "至尊英雄选择卡", "柳柳专属皮肤列表框", "柳柳至尊标题", "柳柳互动框背景", "三张互动锁帧", "Greet / Idle SBS", "三条互动普通片与 SBS"]
    liuliu_ui_missing = ["无资源缺口；Jolt 在线触发因当前终端无法连接 172.20.110.33:8901，待网络恢复后补跑。"]

    html = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>柳柳至尊 vs 凌霜至尊｜Unity 资源差距盘点</title>
<style>
:root{{--ink:#07101f;--panel:#0d1a2e;--line:rgba(180,207,255,.18);--frost:#d8bd82;--liuliu:#48a8ff;--good:#55d6a7;--warn:#ffbf69;--bad:#ff6e88;--muted:#91a3be}}
*{{box-sizing:border-box}} html{{scroll-behavior:smooth}} body{{margin:0;background:radial-gradient(circle at 18% 5%,#243254 0,transparent 28%),radial-gradient(circle at 84% 12%,#063c69 0,transparent 28%),linear-gradient(135deg,#050912,#0a1324 50%,#050b16);color:#edf5ff;font-family:"HarmonyOS Sans SC","Microsoft YaHei",sans-serif}}
body:before{{content:"";position:fixed;inset:0;pointer-events:none;opacity:.18;background-image:linear-gradient(rgba(255,255,255,.025) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.025) 1px,transparent 1px);background-size:32px 32px}}
.wrap{{width:min(1480px,calc(100% - 44px));margin:auto;position:relative}} header{{padding:70px 0 34px;border-bottom:1px solid var(--line)}} .kicker{{letter-spacing:.28em;color:#82c7ff;font-size:12px;text-transform:uppercase}} h1{{font-family:"STKaiti","KaiTi",serif;font-size:clamp(38px,6vw,78px);font-weight:600;line-height:1.03;margin:14px 0 16px}} h1 i{{font-style:normal;color:var(--frost)}} h1 b{{font-weight:600;color:var(--liuliu)}} .lead{{max-width:940px;color:#bac8db;font-size:17px;line-height:1.8}}
.hero-score{{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin:30px 0}} .score{{padding:25px;border:1px solid var(--line);border-radius:20px;background:linear-gradient(145deg,rgba(255,255,255,.07),rgba(255,255,255,.025));box-shadow:0 30px 70px rgba(0,0,0,.25)}} .score strong{{font:700 46px/1 Georgia,serif}} .score.frost strong{{color:var(--frost)}} .score.liuliu strong{{color:var(--liuliu)}} .score p{{margin:8px 0 0;color:var(--muted)}}
.summary{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:22px 0 42px}} .metric{{padding:19px;border-left:3px solid #4c89c9;background:rgba(10,24,45,.78)}} .metric em{{display:block;color:var(--muted);font-style:normal;font-size:12px;letter-spacing:.12em}} .metric b{{display:block;font-size:24px;margin-top:7px}}
section{{padding:42px 0}} .section-head{{display:flex;justify-content:space-between;align-items:end;gap:20px;margin-bottom:22px}} h2{{font:600 34px/1.1 "STKaiti","KaiTi",serif;margin:0}} .section-head p{{margin:0;color:var(--muted);max-width:620px;line-height:1.6}} .matrix{{width:100%;border-collapse:separate;border-spacing:0 9px}} .matrix th{{text-align:left;color:#7f93b0;font-size:11px;letter-spacing:.12em;padding:0 16px 7px}} .matrix td{{padding:15px 16px;background:rgba(12,26,47,.88);border-top:1px solid var(--line);border-bottom:1px solid var(--line);vertical-align:top}} .matrix td:first-child{{border-left:1px solid var(--line);border-radius:12px 0 0 12px;font-weight:700}} .matrix td:last-child{{border-right:1px solid var(--line);border-radius:0 12px 12px 0}} .state{{display:inline-flex;padding:4px 9px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.06em}} .ok{{background:rgba(85,214,167,.14);color:var(--good)}} .pending{{background:rgba(255,191,105,.14);color:var(--warn)}} .gap{{background:rgba(255,110,136,.14);color:var(--bad)}}
.visual-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}} .visual-card{{overflow:hidden;border-radius:20px;border:1px solid var(--line);background:rgba(9,20,37,.92);transition:.25s transform,.25s border-color}} .visual-card:hover{{transform:translateY(-5px);border-color:rgba(110,185,255,.55)}} .visual-media{{aspect-ratio:14/12;overflow:hidden;background:#050b14}} .visual-media img{{width:100%;height:100%;object-fit:cover}} .visual-copy{{padding:18px}} .visual-copy small{{color:#7294bf;letter-spacing:.12em}} .visual-copy h3{{margin:8px 0;font-size:21px}} .visual-copy p{{margin:0;color:#aab9cc;line-height:1.55;min-height:48px}} .badge{{display:inline-flex;margin-top:13px;padding:5px 9px;border-radius:5px;font-size:10px;font-weight:900;background:#1d3553;color:#bfe1ff}} .badge.GAP,.badge.P0{{background:rgba(255,110,136,.15);color:var(--bad)}} .badge.APPROVED{{background:rgba(255,191,105,.15);color:var(--warn)}} .badge.READY{{background:rgba(85,214,167,.15);color:var(--good)}}
.actions{{display:grid;grid-template-columns:1.3fr .7fr;gap:18px}} .action-list{{counter-reset:item;display:grid;gap:10px}} .action{{position:relative;padding:18px 18px 18px 66px;border:1px solid var(--line);background:rgba(11,25,45,.84);border-radius:14px}} .action:before{{counter-increment:item;content:counter(item,decimal-leading-zero);position:absolute;left:19px;top:17px;font:700 20px Georgia;color:#65b5ff}} .action b{{display:block;margin-bottom:5px}} .action span{{color:#aab8ca;line-height:1.55}} .action input{{position:absolute;right:18px;top:18px;width:20px;height:20px;accent-color:var(--good)}} .action:has(input:checked){{border-color:rgba(85,214,167,.58);opacity:.72}} .verdict{{padding:27px;border-radius:22px;background:linear-gradient(145deg,rgba(37,80,126,.6),rgba(12,28,51,.92));border:1px solid rgba(107,184,255,.32)}} .verdict h3{{font:600 29px "STKaiti","KaiTi",serif;margin:0 0 14px}} .verdict ul{{padding-left:20px;color:#c2d0e1;line-height:1.8}}
details{{border:1px solid var(--line);border-radius:14px;background:rgba(9,20,37,.82);padding:15px 18px;margin:10px 0}} summary{{cursor:pointer;font-weight:700;color:#dcecff}} details ul{{columns:2;column-gap:28px;color:#9eb0c7;line-height:1.7}} code{{font-family:"Cascadia Code",monospace;color:#9dd1ff;font-size:12px;word-break:break-all}} footer{{padding:44px 0 70px;color:#71849f;border-top:1px solid var(--line);font-size:12px}}
@media(max-width:980px){{.summary,.visual-grid{{grid-template-columns:1fr 1fr}}.actions{{grid-template-columns:1fr}}.matrix{{font-size:13px}}}} @media(max-width:640px){{.wrap{{width:min(100% - 24px,1480px)}}.hero-score,.summary,.visual-grid{{grid-template-columns:1fr}}.matrix{{display:block;overflow:auto}}details ul{{columns:1}}}}
</style>
</head>
<body><div class="wrap">
<header><div class="kicker">Unity asset parity checklist · 2026.08.31 · v4</div><h1><i>凌霜至尊</i> / <b>柳柳至尊</b></h1><p class="lead">以凌霜 104303 的完整资源树为基准，逐项核对实体文件、Display、Path、HeroSkin 与目标分支。柳柳主体、互动、英雄 UI、标题与 SBS 已全部落地并推送到 dev_festival。</p>
<div class="hero-score"><div class="score frost"><strong>100%</strong><p>凌霜：传说 + 至尊两套角色派生与互动 UI 全链完整</p></div><div class="score liuliu"><strong>100%</strong><p>柳柳至尊：10/10 展示槽位闭环，标题透明边缘与两仓远端均已复核</p></div></div>
<div class="summary"><div class="metric"><em>角色派生资产</em><b>至尊 3 / 3</b></div><div class="metric"><em>专属界面 UI</em><b>5 / 5 闭环</b></div><div class="metric"><em>互动内容</em><b>3 / 3 已接入</b></div><div class="metric"><em>核心视频</em><b>8 / 8 可解码</b></div></div></header>

<section><div class="section-head"><h2>资源矩阵</h2><p>“有文件”不等于“可运行”：这里把定稿、规格、Unity 落位和 DisplayKey 作为一条链验。</p></div>
<table class="matrix"><thead><tr><th>模块</th><th>凌霜 104303</th><th>柳柳 101402</th><th>判断</th></tr></thead><tbody>
<tr><td>皮肤卡背景</td><td>背景已接入</td><td>背景已接入</td><td><span class="state ok">齐平</span></td></tr>
<tr><td>英雄界面 FullLength</td><td>传说 Skin02 + 至尊 Skin03 两套独立</td><td>至尊 Role_F_14_Skin02 独立接入；传说沿既有 Skin01 方案</td><td><span class="state ok">至尊齐平</span></td></tr>
<tr><td>皮肤头像 ICON</td><td>传说 / 至尊两枚角色专属 ICON</td><td>传说 Skin01 + 至尊 Skin02 均已注册；进阶道具仍用通用组件 ICON</td><td><span class="state ok">齐平</span></td></tr>
<tr><td>英雄选择卡面</td><td>Role_C_43_Skin02 / Skin03 两张独立</td><td>Role_C_14_Skin01 / Skin02 两张独立</td><td><span class="state ok">齐平</span></td></tr>
<tr><td>皮肤卡框 / 至尊标题</td><td>两项齐全</td><td>专属卡框与用户选定标题均已完成透明验收并接 DK</td><td><span class="state ok">齐平</span></td></tr>
<tr><td>Greet / 进场 SBS</td><td>6.03s，30fps</td><td>6.03s，30fps，v5 新外装已接入</td><td><span class="state ok">齐平</span></td></tr>
<tr><td>Idle SBS</td><td>5.00s，30fps，已接入</td><td>v5 动作 Pose 5.03s / 30fps，已接入</td><td><span class="state ok">齐平</span></td></tr>
<tr><td>三层互动普通视频</td><td>3 条，1000×1600</td><td>3 条，1000×1600，全部可解码</td><td><span class="state ok">齐平</span></td></tr>
<tr><td>三层互动 SBS</td><td>3 条，1216×1080</td><td>3 条，1216×1080 / 30fps，全部可解码</td><td><span class="state ok">齐平</span></td></tr>
<tr><td>三张锁定首帧</td><td>3 张已接入并有 DK</td><td>3 张均完成 Unity + Display + Path + HeroSkin</td><td><span class="state ok">齐平</span></td></tr>
<tr><td>互动框背景</td><td>专属资源 + DK</td><td>柳柳蓝金私人套房专属资源 + DK</td><td><span class="state ok">齐平</span></td></tr>
<tr><td>纪念卡 T2</td><td>4 静态 + 2 动态</td><td>4 静态 + 2 动态，另有 T1 两张</td><td><span class="state ok">齐平+</span></td></tr>
<tr><td>周年锻造 / 航海 / 头像框</td><td>8 + 2 + 1</td><td>8 + 2 + 1</td><td><span class="state ok">齐平</span></td></tr>
<tr><td>代码支持</td><td>通用三层互动链路</td><td>101402 已被现有代码明确支持</td><td><span class="state ok">齐平</span></td></tr>
<tr><td>DisplayKey 闭环</td><td>入口/Idle + 6 项 UI 均注册</td><td>10 项 DK 的实体、Display、Path 与 HeroSkin 引用均存在</td><td><span class="state ok">10 / 10</span></td></tr>
</tbody></table></section>

<section><div class="section-head"><h2>英雄界面与选择卡</h2><p>FullLength、头像 ICON、HeroCard 与 SkinListFrame 已按凌霜同级资源层次成套落地，但柳柳保持蓝金白与白金披风的独立视觉。</p></div><div class="visual-grid">{hero_ui_cards}</div></section>
<section><div class="section-head"><h2>传说 / 至尊道具 ICON</h2><p>区分“角色皮肤头像”和“至尊套装三组件”：Skin02 已用于至尊角色 UI；5301411 / 12 / 13 继续沿用组件型投放结构。</p></div><div class="visual-grid">{item_icon_cards}</div></section>
<section><div class="section-head"><h2>互动专属背景</h2><p>互动背景不是锁帧截图。柳柳已新增蓝金私人套房底层，并与三张锁帧分别注册。</p></div><div class="visual-grid">{interaction_bg_cards}</div></section>
<section><div class="section-head"><h2>关键视觉对比</h2><p>同屏同时展示 Unity 当前、凌霜模板与柳柳已定稿目标，避免把“旧文件存在”误判成“目标版完成”。</p></div><div class="visual-grid">{visuals}</div></section>
<section><div class="section-head"><h2>互动锁定首帧</h2><p>柳柳三张均已接入：层 1 近身干杯、层 2 取 3 秒、层 3 取 15 秒；实体、Display、Path、HeroSkin 四层齐全。</p></div><div class="visual-grid">{first_cards}</div></section>

<section><div class="section-head"><h2>最终收口 Checklist</h2><p>复用这四道闸门判断同类皮肤是否真正完成；勾选状态会保存在浏览器。</p></div><div class="actions"><div class="action-list">
<div class="action"><input type="checkbox" data-check="title"><b>标题框透明边缘验收</b><span>采用用户点名结果，黑/白/暖灰三底无绿边，再规范为 198×72 RGBA。</span></div>
<div class="action"><input type="checkbox" data-check="dk"><b>客户端 DK 闭环</b><span>实体文件 + Display 真源 + Path 运行时索引三处一致；所有视频可完整解码。</span></div>
<div class="action"><input type="checkbox" data-check="config"><b>HeroSkin / Item 反查</b><span>101402 十个展示槽与 5301411/12/13 三组件引用逐项存在，不留悬空 DK。</span></div>
<div class="action"><input type="checkbox" data-check="push"><b>目标分支与导表验证</b><span>客户端、配置已显式推到 <code>dev_festival</code>，远端 SHA 包含交付提交；本地完整 ExportTable 通过。</span></div>
</div><aside class="verdict"><h3>当前结论</h3><ul><li>角色 UI：至尊三件派生 + 专属列表框 + 至尊标题已完成。</li><li>互动：三张锁帧、三条普通片、三条 SBS、互动背景已完成。</li><li>展示：Greet / Idle SBS 已完成并统一 30fps。</li><li>道具：传说皮肤道具与至尊三组件结构齐全。</li><li>资源与配置已推送；仅在线 Jolt 因当前终端网络不可达未触发，本地完整导表已通过。</li></ul></aside></div></section>

<section><div class="section-head"><h2>文件与注册证据</h2><p>用于接手时快速定位，不把判断埋在时间线里。</p></div>
<details open><summary>凌霜 Hero UI 基准（7 项）</summary><ul>{li(frost_ui)}</ul></details>
<details open><summary>柳柳已具备 / 已定稿</summary><ul>{li(liuliu_ui_ready)}</ul></details>
<details open><summary>外部验证提醒</summary><ul>{li(liuliu_ui_missing)}</ul></details>
<details><summary>关键路径</summary><ul>
<li><code>Assets/Res/Video/HeroClubVideo/RoleF1043_104303_*</code></li>
<li><code>Assets/Res/Video/HeroClubVideo/RoleF1014_101402_*</code></li>
<li><code>Assets/Res/UI/Spirits/Skin/img_heroclub_frost_104303_*</code></li>
<li><code>FINAL_柳柳至尊v5_整包_20260831/</code></li>
<li><code>Assets/Editor/Config/DisplayKey/Display_UI.asset</code></li>
<li><code>Assets/Editor/Config/DisplayKey/Display_Video.asset</code></li>
</ul></details></section>
<footer>数据源：隔离 Unity worktree + 柳柳至尊 v5 最终包 · 页面所有预览图已内嵌，离线可看 · v3 可复用 Checklist</footer>
</div><script>const k='liuliu-supreme-checklist-v4',s=JSON.parse(localStorage.getItem(k)||'{{"title":true,"dk":true,"config":true,"push":true}}');document.querySelectorAll('[data-check]').forEach(x=>{{x.checked=!!s[x.dataset.check];x.addEventListener('change',()=>{{s[x.dataset.check]=x.checked;localStorage.setItem(k,JSON.stringify(s))}})}});</script></body></html>"""

    target = OUT / "柳柳至尊_vs_凌霜至尊_资源差距盘点.html"
    target.write_text(html, encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
