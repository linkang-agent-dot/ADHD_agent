# -*- coding: utf-8 -*-
"""万圣两款至尊皮 · 落库资源清单 HTML（按「皮肤ID × HeroSkin 字段」组织，自包含单文件，图 base64 内嵌）。
与 make_halloween_art_overview.py 的区别：那份按美术件看，这份按落库看——每件图对应哪个皮肤 ID、哪个字段、落库改名成什么。
用法: python make_halloween_skin_import_sheet.py   （美术件或编号改了就重跑）"""
import os, io, re, base64, html, subprocess, tempfile
from PIL import Image

R = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\万圣至尊首帧候选_20260909"
OUT = os.path.join(R, "_万圣两款至尊皮_落库资源清单.html")
F = os.path.join(R, "_FINAL_可落库")
J = os.path.join
E = html.escape


def _enc(im, maxside):
    im = im.convert("RGBA")
    im = Image.alpha_composite(Image.new("RGBA", im.size, (36, 36, 44, 255)), im).convert("RGB")
    w, h = im.size
    s = min(maxside / max(w, h), 1.0)
    im = im.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=82, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def img(path, maxside=460):
    if not os.path.exists(path):
        return None, None
    im = Image.open(path)
    return _enc(im, maxside), "%d×%d" % im.size


def video_poster(path, maxside=460):
    if not os.path.exists(path):
        return None, None
    tmp = os.path.join(tempfile.gettempdir(), "_hw_poster.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "3", "-i", path, "-frames:v", "1", tmp], check=False)
    if not os.path.exists(tmp):
        return None, None
    im = Image.open(tmp)
    size = "%d×%d · mp4" % im.size
    d = _enc(im, maxside)
    os.remove(tmp)
    return d, size


def embed_video(path, height=720, crf=30):
    """转一份预览版（h264/无音轨/faststart）后 base64 内嵌；原片不动。返回 (data_uri, 原片规格)。"""
    if not os.path.exists(path):
        return None, None
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                           capture_output=True, text=True).stdout.split()
    w, h = probe[0].split(",")[:2]
    size = "%s×%s · %.0fs" % (w, h, float(probe[-1]))
    tmp = os.path.join(tempfile.gettempdir(), "_hw_prev.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-an", "-vf", "scale=-2:%d" % height,
                    "-c:v", "libx264", "-crf", str(crf), "-preset", "slow", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", tmp], check=True)
    d = "data:video/mp4;base64," + base64.b64encode(open(tmp, "rb").read()).decode()
    os.remove(tmp)
    return d, size


def vcard(path, label, target="", note="", status="ok", land=None):
    # Chrome 对 <video src="data:..."> 支持差（不能按范围读，循环/拖动会卡死）⇒ base64 放 data-b64，
    # 页面里滚到可视区时由 JS 转成 Blob URL 再播；海报帧先显示，避免空黑框。
    d, size = embed_video(path)
    if d is None:
        return gap(label, target, "文件不存在")
    poster, _ = video_poster(path)
    b64 = d.split(",", 1)[1]
    badge = '<i class="bd vid">视频</i>' + ('<i class="bd warn">待定</i>' if status == "warn" else "") + stbadge(land)
    return ('<div class="card %s"><div class="im vd"><video data-b64="%s" poster="%s" controls loop muted playsinline preload="none"></video>%s</div>'
            '<div class="cap"><b>%s</b><span class="sz">原片 %s</span><span class="tg">%s</span><span class="nt">%s</span></div></div>') % (
        status, b64, poster, badge, E(label), size, E(target), E(note))


def card(path, label, target="", note="", status="ok", video=False, land=None):
    if video:
        return vcard(path, label, target, note, status, land)
    d, size = img(path)
    if d is None:
        return ('<div class="card miss"><div class="ph">缺</div><div class="cap"><b>%s</b>'
                '<span class="tg">%s</span><span class="nt">%s</span></div></div>') % (E(label), E(target), E(note or "文件不存在"))
    badge = {"ok": "", "warn": '<i class="bd warn">待定</i>', "vid": '<i class="bd vid">视频</i>'}.get(status, "")
    badge += stbadge(land)
    return ('<div class="card %s"><div class="im"><img src="%s" loading="lazy">%s</div><div class="cap"><b>%s</b>'
            '<span class="sz">%s</span><span class="tg">%s</span><span class="nt">%s</span></div></div>') % (
        status, d, badge, E(label), size, E(target), E(note))


def gap(label, target, note, land=None):
    return ('<div class="card miss"><div class="ph">✗</div><div class="cap"><b>%s</b>'
            '<span class="tg">%s</span><span class="nt">%s</span></div></div>') % (E(label), E(target), E(note))



# ---------------- 落库状态：实时读 x3-project origin/<REF>（2026-10-09 加） ----------------
REPO = r"C:\x3-project"
REF = os.environ.get("HW_REF", "origin/dev_festival")
subprocess.run(["git", "-C", REPO, "fetch", "-q", "origin", REF.split("/", 1)[1]], check=False)
_TIP = subprocess.run(["git", "-C", REPO, "rev-parse", "--short=11", REF], capture_output=True, text=True).stdout.strip()


def _ls(path):
    out = subprocess.run(["git", "-C", REPO, "ls-tree", "-r", "--name-only", REF, path], capture_output=True, text=True, encoding="utf-8").stdout
    return set(out.split())


_DK = set()
for _p in _ls("client/Assets/Res/Config/DisplayKey/"):
    if _p.endswith(".asset") and "/Path_" in _p:
        _t = subprocess.run(["git", "-C", REPO, "show", "%s:%s" % (REF, _p)], capture_output=True).stdout.decode("utf-8", "replace")
        _DK |= set(re.findall(r"key: (DK_\w+)", _t))
_FILES = _ls("client/Assets/Res/Video/")


def landed(keys):
    """keys: 'DK_xxx' 或 'file:<client 相对路径>'，可传列表；全部在远端 = True。"""
    if not keys:
        return None
    ks = keys if isinstance(keys, (list, tuple)) else [keys]
    return all((k[5:] in _FILES) if k.startswith("file:") else (k in _DK) for k in ks)


def stbadge(keys, extra=""):
    ok = landed(keys)
    if ok is None:
        return ""
    return ('<i class="bd ok">✅ 已入库</i>' if ok else '<i class="bd no">❌ 未落库</i>') + extra

SECS = []


def sec(anchor, title, meta_rows, cards):
    meta = "".join('<tr><th>%s</th><td>%s</td></tr>' % (k, v) for k, v in meta_rows)
    SECS.append('<section id="%s"><h2>%s</h2><table class="meta">%s</table><div class="grid">%s</div></section>'
                % (anchor, title, meta, "".join(cards)))


# ---------------- 阿迪娜 1022 · 至尊 ----------------
A = J(F, "阿迪娜_至尊")
sec("a-sup", "① 阿迪娜 1022 · 至尊（猎魔人）", [
    ("建议皮肤 ID", "<b>102204</b>（资源后缀 <code>_22_Skin04</code>）"),
    ("美术现用名", "<code>_1022_Skin03</code> —— <span class='red'>落库要改名</span>：短号用 22 不用 1022；Skin03 让给传奇（见顶部编号说明）"),
    ("进阶前置", "传奇 102203（对应柳柳 101402 模板的「基础皮」字段）"),
], [
    card(J(A, "01_阿迪娜至尊_首帧_侧后回眸提灯.png"), "首帧·美术主稿", "展示视频首帧 / 派生源"),
    card(J(A, "02_阿迪娜至尊_尾帧_正面落定.png"), "尾帧·正面落定", "展示视频尾帧"),
    card(J(A, "09_阿迪娜至尊_镰刀秀_中段关键帧.png"), "镰刀秀·中段关键帧", "展示视频第三关键帧"),
    card(J(A, "03_阿迪娜至尊_透明主稿.png"), "透明主稿", "派生源（不进包）"),
    card(J(A, "04_阿迪娜至尊_立绘_Role_F_1022_Skin03.png"), "立绘", "→ Role_F_22_Skin04 · DK_皮肤立绘", land="DK_Role_F_22_Skin04"),
    card(J(A, "05_阿迪娜至尊_英雄卡_Role_C_1022_Skin03.png"), "英雄卡", "→ Role_C_22_Skin04 · DK_皮肤英雄卡", land="DK_Role_C_22_Skin04"),
    card(J(A, "06_阿迪娜至尊_头像_Img_C_H_1022_Skin03.png"), "头像", "→ Img_C_H_22_Skin04 · DK_皮肤头像", "", land="DK_Img_C_H_22_Skin04"),
    card(J(A, "10_阿迪娜至尊_典藏图标_198x72.png"), "典藏图标", "→ 典藏标签 DK", "中间留空给「至尊」二字", land="DK_img_heros_card_skin_title_supreme_adina"),
    card(J(A, "11_阿迪娜至尊_皮肤卡片边框_271x340.png"), "皮肤卡片边框", "→ 卡片边框 DK", land="DK_img_heros_card_skin_frame_adina_102204"),
    card(J(A, "12_阿迪娜至尊_英雄界面背景_1152x2048.png"), "英雄界面背景", "→ 背景 DK", "原图 1152×2048 直接落库（现役背景同规格）", land="DK_img_heros_card_skin_bg_adina_102204"),
    card(J(A, "07_阿迪娜至尊_专属头像框.png"), "专属头像框", "→ 头像框 10096", "落库为 256 缩图（见⑦）", land="DK_Img_Player_AvatarFrame_hw_adina_supreme"),
    card(J(A, "08_阿迪娜至尊_专属头衔框_752x192.png"), "专属头衔框（璀璨档原图）", "→ PlayerTitle 114", land="DK_img_Activity_hw_title_adina_radiant"),
])

# ---------------- 阿迪娜 1022 · 传奇 ----------------
A2 = J(F, "阿迪娜_传奇")
sec("a-leg", "② 阿迪娜 1022 · 传奇", [
    ("建议皮肤 ID", "<b>102203</b>（<code>_22_Skin03</code>）"),
    ("⚠️ 编号冲突", "<span class='red'>美术用的 Skin02 已被现役 102202「巨斧狂战士·阿迪娜」占用</span>，仓里已有 Img_C_H_22_Skin02 / Role_F_22_Skin02 / Role_C_22_Skin02，照原名进包会<b>覆盖在售皮肤的图</b>"),
    ("通用件", "传说档用通用 title2 / bg2，不需要专属典藏图标和边框"),
], [
    card(J(A2, "01_阿迪娜传奇_首帧_侧后回眸持弩.png"), "首帧·美术主稿", "派生源"),
    card(J(A2, "02_阿迪娜传奇_透明主稿.png"), "透明主稿", "派生源（不进包）"),
    card(J(A2, "03_阿迪娜传奇_立绘_Role_F_1022_Skin02.png"), "立绘", "→ Role_F_22_Skin03", land="DK_Role_F_22_Skin03"),
    card(J(A2, "04_阿迪娜传奇_英雄卡_Role_C_1022_Skin02.png"), "英雄卡", "→ Role_C_22_Skin03", land="DK_Role_C_22_Skin03"),
    card(J(A2, "05_阿迪娜传奇_头像_Img_C_H_1022_Skin02.png"), "头像", "→ Img_C_H_22_Skin03", land="DK_Img_C_H_22_Skin03"),
])

# ---------------- 夜玫瑰 1042 · 至尊 ----------------
N = J(F, "夜玫瑰_至尊")
sec("n-sup", "③ 夜玫瑰 1042 · 至尊（吸血鬼真身）", [
    ("建议皮肤 ID", "<b>104203</b>（<code>_42_Skin03</code>）—— 编号不冲突，但文件名短号仍要从 1042 改成 42"),
    ("进阶前置", "传说 104202"),
], [
    card(J(N, "01_夜玫瑰至尊_首帧_正面大展翼.png"), "首帧·美术主稿", "派生源 / 展示视频尾帧"),
    card(J(N, "09_夜玫瑰至尊_背面_转身中段.png"), "背面·转身中段", "展示视频中段"),
    card(J(N, "02_夜玫瑰至尊_透明主稿.png"), "透明主稿", "派生源（不进包）"),
    card(J(N, "03_夜玫瑰至尊_立绘_Role_F_1042_Skin03.png"), "立绘", "→ Role_F_42_Skin03", land="DK_Role_F_42_Skin03"),
    card(J(N, "04_夜玫瑰至尊_英雄卡_Role_C_1042_Skin03.png"), "英雄卡", "→ Role_C_42_Skin03", land="DK_Role_C_42_Skin03"),
    card(J(N, "05_夜玫瑰至尊_头像_Img_C_H_1042_Skin03.png"), "头像", "→ Img_C_H_42_Skin03", land="DK_Img_C_H_42_Skin03"),
    card(J(N, "10_夜玫瑰至尊_典藏图标_198x72.png"), "典藏图标", "→ 典藏标签 DK", land="DK_img_heros_card_skin_title_supreme_nightrose"),
    card(J(N, "11_夜玫瑰至尊_皮肤卡片边框_271x340.png"), "皮肤卡片边框", "→ 卡片边框 DK", land="DK_img_heros_card_skin_frame_nightrose_104203"),
    card(J(N, "12_夜玫瑰至尊_英雄界面背景_1152x2048.png"), "英雄界面背景", "→ 背景 DK", "原图 1152×2048 直接落库", land="DK_img_heros_card_skin_bg_nightrose_104203"),
    card(J(N, "06_夜玫瑰至尊_CG定格帧.png"), "CG 定格帧", "宣传图 / 不直接进 HeroSkin"),
    card(J(N, "07_夜玫瑰至尊_专属头像框.png"), "专属头像框", "→ 头像框 10097", "⚠️ 方形，现役头像框是圆形，待美术确认", "warn", land="DK_Img_Player_AvatarFrame_hw_nightrose_supreme"),
    card(J(N, "08_夜玫瑰至尊_专属头衔框_752x192.png"), "专属头衔框（璀璨档原图）", "→ PlayerTitle 117", "⚠️ 中心透明，文字可读性待确认", "warn", land="DK_img_Activity_hw_title_nightrose_radiant"),
])

# ---------------- 夜玫瑰 1042 · 传说 ----------------
N2 = J(F, "夜玫瑰_传说")
sec("n-leg", "④ 夜玫瑰 1042 · 传说（伪装贵族）", [
    ("建议皮肤 ID", "<b>104202</b>（<code>_42_Skin02</code>）—— 现役只占到 Skin01（104201 聚光灯），不冲突"),
    ("通用件", "传说档用通用 title2 / bg2"),
], [
    card(J(N2, "01_夜玫瑰传说_首帧_伪装贵族内收姿势.png"), "首帧·美术主稿", "派生源"),
    card(J(N2, "02_夜玫瑰传说_透明主稿.png"), "透明主稿", "派生源（不进包）"),
    card(J(N2, "03_夜玫瑰传说_立绘_Role_F_1042_Skin02.png"), "立绘", "→ Role_F_42_Skin02", land="DK_Role_F_42_Skin02"),
    card(J(N2, "04_夜玫瑰传说_英雄卡_Role_C_1042_Skin02.png"), "英雄卡", "→ Role_C_42_Skin02", land="DK_Role_C_42_Skin02"),
    card(J(N2, "05_夜玫瑰传说_头像_Img_C_H_1042_Skin02.png"), "头像", "→ Img_C_H_42_Skin02", land="DK_Img_C_H_42_Skin02"),
])

# ---------------- 互动视频 + 未解锁首帧（至尊） ----------------
IV = J(R, "互动视频_FINAL")
IVS = [
    ("夜玫瑰至尊_互动1_拦路递花_10s", "夜玫瑰 互动1·拦路递花", "nightrose", "104203", "1042", "drink", "已转俱乐部格式 1216×1080 白 alpha", "ok"),
    ("夜玫瑰至尊_互动2_侵略性的吻_10s", "夜玫瑰 互动2·侵略性的吻", "nightrose", "104203", "1042", "whisper", "已转俱乐部格式 1216×1080 白 alpha", "ok"),
    ("夜玫瑰至尊_互动3_蕾丝私密_轻咬唇_16s", "夜玫瑰 互动3·蕾丝私密", "nightrose", "104203", "1042", "intimate", "已转俱乐部格式 1216×1080 白 alpha", "ok"),
    ("阿迪娜至尊_互动1_沙发邀约_10s", "阿迪娜 互动1·沙发邀约", "adina", "102204", "1022", "drink", "已转俱乐部格式 1216×1080 白 alpha", "ok"),
    ("阿迪娜至尊_互动2_壁炉赠送_10s", "阿迪娜 互动2·壁炉赠送", "adina", "102204", "1022", "whisper", "已转俱乐部格式 1216×1080 白 alpha", "ok"),
    ("阿迪娜至尊_互动3_床沿卸甲之吻_15s", "阿迪娜 互动3·床沿卸甲之吻", "adina", "102204", "1022", "intimate", "已转俱乐部格式 1216×1080 白 alpha", "ok"),
]
cards = []
for stem, label, hero, sid, hid, layer, nt, st in IVS:
    vf = "file:client/Assets/Res/Video/HeroClubVideo/RoleF%s_%s_interact_%s_sbs.mp4" % (hid, sid, layer)
    cards.append(vcard(J(IV, stem + ".mp4"), label, "→ RoleF%s_%s_interact_%s_sbs.mp4" % (hid, sid, layer), nt, st, land=vf))
    dk = "DK_img_heroclub_%s_%s_interact_%s_locked_firstframe" % (hero, sid, layer)
    lock = J(IV, stem + "_未解锁首帧.png")
    if os.path.exists(lock):
        cards.append(card(lock, label + " · 未解锁首帧", "→ " + dk[3:], "1000×1600", land=dk))
    else:
        cards.append(card(J(IV, stem + "_首帧.png"), label + " · 首帧", "→ " + dk[3:], "视频首帧居中裁 1000×1600", land=dk))
cards.append(gap("互动界面背景 ×2", "interact_frame_bg", "两款都没出图（每款至尊皮都是按主题专画的装饰框）→ 需美需"))
sec("interact", "⑤ 至尊互动 · 视频 ×6 ＋ 未解锁首帧", [
    ("归档目录", "<code>互动视频_FINAL\\</code>"), ("俱乐部视频约定", "不走配置表，按文件名 <code>Video/HeroClubVideo/RoleF{英雄}_{皮肤}_interact_{drink|whisper|intimate}_sbs.mp4</code>（1216×1080，左画面右白 alpha）"),
    ("对应字段", "模板柳柳 101402 的 interact_drink / whisper / intimate_locked_firstframe 三列 ＋ interact_frame_bg 一列 ＋ 互动视频"),
    ("⚠️ 旧首帧作废", "阿迪娜旧互动首帧（09-17 套 / 09-20 室内套）都已不对应现在的视频；09-23 起三幕＝沙发邀约 → 壁炉赠送 → 床沿卸甲之吻⇒ 未解锁首帧用下面各视频的第 0 帧"),
], cards)

# ---------------- 视频 ----------------
sec("video", "⑥ 视频（获取 / 宣传 CG 已入库；展示视频未做）", [
    ("展示视频字段", "DK_皮肤视频（模板 DK_video_liuliu_skin02_idle）"),
], [
    card(J(R, "皮肤变身CG_阿迪娜", "04_阿迪娜_传奇到至尊_变身CG_v2_正确口径_720x1280.mp4"), "阿迪娜 变身 CG v2", "→ HeroSkinCG/adina_skin04_obtain.mp4（获取 CG）", video=True, land="file:client/Assets/Res/Video/DownloadVideo/HeroSkinCG/adina_skin04_obtain.mp4"),
    card(J(R, "皮肤变身CG_阿迪娜", "02_阿迪娜变身_SBS透明_1440x1280.mp4"), "阿迪娜 变身 SBS 透明版", "SBS 版", video=True),
    card(J(R, "皮肤变身CG_夜玫瑰", "03_推荐_夜玫瑰_变身CG_v3_气场版_15s_720x1280.mp4"), "夜玫瑰 变身 CG v3（已定版）", "→ HeroSkinCG/nightrose_skin03_obtain.mp4（获取 CG）", "已超分压到 1080×1920", video=True, land="file:client/Assets/Res/Video/DownloadVideo/HeroSkinCG/nightrose_skin03_obtain.mp4"),
    card(J(R, "转身展示视频_夜玫瑰", "01_夜玫瑰至尊_转身展示视频_v1_白底_720x1280.mp4"), "夜玫瑰 转身展示视频 v1", "→ HeroSkin 第 20 列 DK_Video", "白底版，未做 SBS；4 款展示视频都还空着", "warn", video=True),
    card(J(R, "CG双人对峙", "_成片_主题A_v9v10_回归元素参考", "01_v10_正脸结尾_15s_720x1280.mp4"), "双人对峙宣传 CG v10（采用）", "→ adina_skin04_promo / nightrose_skin03_promo（福箱页宣传按钮 BtnPlayCG）", video=True, land=["file:client/Assets/Res/Video/DownloadVideo/HeroSkinCG/adina_skin04_promo.mp4", "file:client/Assets/Res/Video/DownloadVideo/HeroSkinCG/nightrose_skin03_promo.mp4"]),
    gap("阿迪娜 转身展示视频", "→ HeroSkin 第 20 列 DK_Video", "三关键帧齐了，视频没出"),
    gap("俱乐部 greet / idle ×8", "RoleF{英雄}_{皮肤}_{greet|idle}_sbs.mp4", "4 款各 2 支都没出（凌霜每档都有）→ 需美需"),
])

# ---------------- ⑦ 程序派生件（头衔三档 / 道具图标 / 256 头像框） ----------------
DV = J(F, "_头衔三档_头像框_程序派生_20261009")
dcards = []
for h, nm in (("adina", "阿迪娜"), ("nightrose", "夜玫瑰")):
    for k, kn in (("radiant", "璀璨"), ("gold", "黄金"), ("silver", "白银")):
        dcards.append(card(J(DV, "img_Activity_hw_title_%s_%s.png" % (h, k)), "%s 头衔条·%s" % (nm, kn), "752×192",
                           "原图" if k == "radiant" else "程序派生（亮度→%s）" % kn, "ok" if k == "radiant" else "warn",
                           land="DK_img_Activity_hw_title_%s_%s" % (h, k)))
    for k, kn in (("radiant", "璀璨"), ("gold", "黄金"), ("silver", "白银")):
        dcards.append(card(J(DV, "icon_global_halloweentitle_%s_%s.png" % (h, k)), "%s 头衔道具图标·%s" % (nm, kn), "256（已登记图集 AtlasItmeIcons）",
                           "程序派生占位", "warn", land="DK_icon_global_halloweentitle_%s_%s" % (h, k)))
    dcards.append(card(J(DV, "Img_Player_AvatarFrame_hw_%s_supreme.png" % h), "%s 专属头像框 256" % nm, "由 2048 原图缩放", "", "ok",
                       land="DK_Img_Player_AvatarFrame_hw_%s_supreme" % h))
sec("derived", "⑦ 头衔三档 · 道具图标 · 头像框（已入库；金/银档与图标是程序派生占位）", [
    ("派生脚本", "<code>KB\\产出-数值设计\\X3_万圣福箱_阿迪娜池\\脚本\\derive_title_tiers.py</code>"),
    ("建议", "美术精修黄金/白银档和 6 个图标；凌霜那套是三张分别出图（只换皇冠），图标是另画的"),
], dcards)


TOP = """
<div class="box">
<h3>当前状态（实时读 x3-project <code>%s</code> @ <code>%s</code>）</h3>
<table class="sum">
<tr><th></th><th>头像/立绘/英雄卡</th><th>典藏标签/边框/背景</th><th>头像框 · 头衔三档 · 图标</th><th>俱乐部互动视频×3 + 首帧</th><th>俱乐部背景框</th><th>俱乐部 greet/idle</th><th>获取 / 宣传 CG</th><th>展示视频</th></tr>
<tr><td>阿迪娜 至尊 102204</td><td>✅</td><td>✅</td><td>✅（金银+图标为占位）</td><td>✅</td><td>❌ 无美术</td><td>❌</td><td>✅ / ✅</td><td>❌</td></tr>
<tr><td>阿迪娜 传奇 102203</td><td>✅</td><td>—（通用）</td><td>—</td><td>—</td><td>—</td><td>❌</td><td>—</td><td>❌</td></tr>
<tr><td>夜玫瑰 至尊 104203</td><td>✅</td><td>✅</td><td>✅（头像框方形待确认）</td><td>✅</td><td>❌ 无美术</td><td>❌</td><td>✅ / ✅</td><td>🟡 白底 v1</td></tr>
<tr><td>夜玫瑰 传说 104202</td><td>✅</td><td>—（通用）</td><td>—</td><td>—</td><td>—</td><td>❌</td><td>—</td><td>❌</td></tr>
</table>
<p class="sub">每张卡片右下角的 ✅/❌ 是实时查远端 DK 注册表（Path_*.asset）和视频目录得出的。编号：阿迪娜 传奇 102203/Skin03、至尊 102204/Skin04（Skin02 被现役 102202 占）；夜玫瑰 传说 104202/Skin02、至尊 104203/Skin03。缺口与待办明细 = 万圣福箱案 <code>_换皮清单.md</code> §八。</p>
</div>
""" % (REF, _TIP)

CSS = """
:root{--bg:#15151b;--pn:#1f1f28;--bd:#33333f;--tx:#e7e7ee;--mu:#9a9aab;--ac:#e0a341;--red:#ff6b6b;--ok:#5fc48a}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font:14px/1.6 "Microsoft YaHei",system-ui,sans-serif}
header{padding:22px 24px 8px}h1{margin:0;font-size:22px}header p{margin:4px 0 0;color:var(--mu)}
nav{position:sticky;top:0;z-index:5;background:#15151bee;border-bottom:1px solid var(--bd);padding:8px 24px;display:flex;gap:14px;flex-wrap:wrap}
nav a{color:var(--ac);text-decoration:none;font-size:13px}
main{padding:0 24px 40px;max-width:1500px}
.box{background:var(--pn);border:1px solid var(--bd);border-radius:10px;padding:14px 18px;margin:16px 0}
.box.red{border-color:#7a3434;background:#2a1c1f}.box h3{margin:0 0 8px;font-size:16px}.box ol{margin:0;padding-left:20px}.box li{margin:6px 0}
code{background:#2c2c38;padding:1px 5px;border-radius:4px;font-size:12.5px}.red{color:var(--red)}
table.sum{border-collapse:collapse;width:100%;font-size:13px}table.sum th,table.sum td{border:1px solid var(--bd);padding:6px 8px;text-align:center}
table.sum td:first-child{text-align:left;white-space:nowrap}.sub{color:var(--mu);font-size:13px;margin:10px 0 0}
section{margin-top:28px}h2{font-size:18px;margin:0 0 8px;border-left:4px solid var(--ac);padding-left:10px}
table.meta{border-collapse:collapse;margin:0 0 12px;font-size:13px}table.meta th{color:var(--mu);font-weight:normal;text-align:left;padding:3px 14px 3px 0;white-space:nowrap;vertical-align:top}table.meta td{padding:3px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px}
.card{background:var(--pn);border:1px solid var(--bd);border-radius:8px;overflow:hidden;display:flex;flex-direction:column}
.card.warn{border-color:#8a6a2c}.card.miss{border-style:dashed;border-color:#7a3434}
.im{position:relative;background:#24242c;display:flex;align-items:center;justify-content:center;height:260px;cursor:zoom-in}
.im img{max-width:100%;max-height:100%;object-fit:contain}
.im.vd{height:440px;cursor:default;background:#000}.im.vd video{max-width:100%;max-height:100%}
.bd{position:absolute;top:6px;left:6px;font-style:normal;font-size:11px;padding:1px 6px;border-radius:4px;margin-right:4px}
.bd.warn{background:#8a6a2c;color:#fff;left:auto;right:6px}.bd.ok{background:#2f7d4f;color:#fff;top:auto;bottom:6px;left:auto;right:6px}.bd.no{background:#8a3434;color:#fff;top:auto;bottom:6px;left:auto;right:6px}.bd.vid{background:#3b5ba8;color:#fff}
.ph{height:120px;display:flex;align-items:center;justify-content:center;font-size:34px;color:var(--red)}
.cap{padding:8px 10px;display:flex;flex-direction:column;gap:2px}.cap b{font-size:13.5px}
.sz{color:var(--mu);font-size:12px}.tg{color:var(--ac);font-size:12px;word-break:break-all}.nt{color:var(--mu);font-size:12px}
#lb{display:none;position:fixed;inset:0;background:#000d;z-index:9;align-items:center;justify-content:center;cursor:zoom-out}#lb img{max-width:94vw;max-height:94vh}
@media(max-width:600px){header,main,nav{padding-left:16px;padding-right:16px}.grid{grid-template-columns:repeat(2,1fr)}.im{height:200px}.im.vd{height:320px}table.sum{font-size:11px}}
"""

JS = """<div id="lb" onclick="this.style.display='none'"><img></div><script>
document.querySelectorAll('.im img').forEach(function(i){i.parentNode.onclick=function(){var l=document.getElementById('lb');l.querySelector('img').src=i.src;l.style.display='flex';};});
function vload(v){if(v.src||!v.dataset.b64)return;var b=atob(v.dataset.b64),a=new Uint8Array(b.length);for(var i=0;i<b.length;i++)a[i]=b.charCodeAt(i);v.src=URL.createObjectURL(new Blob([a],{type:'video/mp4'}));delete v.dataset.b64;}
var vs=document.querySelectorAll('video[data-b64]');
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){vload(e.target);io.unobserve(e.target);}});},{rootMargin:'300px'});vs.forEach(function(v){io.observe(v);});}else{vs.forEach(vload);}
document.querySelectorAll('video').forEach(function(v){v.addEventListener('play',function(){vload(v);document.querySelectorAll('video').forEach(function(o){if(o!==v)o.pause();});});});
</script>"""

page = """<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>万圣至尊皮落库资源</title><style>%s</style></head><body>
<header><h1>万圣两款至尊皮 · 落库资源清单</h1><p>阿迪娜 1022（猎魔人）× 夜玫瑰 1042（吸血鬼）· 按「皮肤 ID × HeroSkin 字段」排 · 模板行 = 柳柳至尊 101402 · 落库状态实时读 x3-project 远端</p></header>
<nav><a href="#a-sup">阿迪娜至尊</a><a href="#a-leg">阿迪娜传奇</a><a href="#n-sup">夜玫瑰至尊</a><a href="#n-leg">夜玫瑰传说</a><a href="#interact">互动视频</a><a href="#video">视频</a><a href="#derived">头衔/图标/头像框</a></nav>
<main>%s%s</main>%s</body></html>""" % (CSS, TOP, "".join(SECS), JS)

with open(OUT + ".tmp", "w", encoding="utf-8") as f:
    f.write(page)
os.replace(OUT + ".tmp", OUT)
print(OUT, "%.1f MB" % (os.path.getsize(OUT) / 1e6))
