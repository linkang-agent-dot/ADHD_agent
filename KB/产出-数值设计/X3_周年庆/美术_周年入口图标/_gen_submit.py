# -*- coding: utf-8 -*-
r"""周年庆缺失 UI 图批量出图 —— 入口图标 / HUD / 道具图标 / 背景。

## 起因：不是配错，是**压根没画**
巡检 W1 报的「拼图空白 / 集市图标混用 / 签到七天一个样 / 庆典之约是圣诞场景」，
逐个查下来根因是同一个：**周年 34 个活动里 13 个的入口图标 DK 没有图文件**。
`ToDisplayKeyAssetPath` 解析不到 ⇒ 控件沿用上一次加载的贴图 ⇒ 串成别的活动的画面。
体检用 `KB\方法论\tools\x3_dk_audit.py --grep anniv --only-bad` 一次扫出全量。

## ★ 配色定的是「周年整体识别色」，不是凌霜黑金 —— 这点我一开始搞错了
入口图标是**跨期共用**的（`anniv_voyage_puzzle_icon` 同时挂 101833 凌霜期 和 101834 柳柳期），
所以它**不能**用任何一期的皮肤配色。
横比现役周年件（`anniv_hud_icon` 的藏青"2"徽章 / `anniversary_invitation` 藏青信封 /
`anniv_flashsale_icon` / `anniversary_medal_icon` / `_key_icon` / `_ticket_icon`）得出：
**周年庆的识别色 = 深藏青 navy + 抛光金 + 蓝宝石点缀 + 象牙白**。
（凌霜黑金 / 柳柳蓝晶只用在**分期**的福箱、头衔、岛屿、拼图底图上。）
⇒ 第一版 visit_icon 我按黑金+石榴红出的，方向错，本批**重出**。

## 规格（量现役得出）
| 类 | 尺寸 | 落地目录 |
|---|---|---|
| 入口图标 | 124×136 | `Spirits/ActivityImg` |
| HUD | 124×136 | `Spirits/ActivityImg_Download` |
| 道具图标 | 256×256 | `Spirits/ItemIcons` |
| 大富翁背景 | 540×960 | `Spirits/ActvVoyage` |
| 星光集结背景 | 1080×1920 | `Spirits/ActivityImg_Download` |

## 不在本批的三项
- `anniv_chainpack_icon`：现役 ChainPack 703/705/707 的该列**本来就是空的**（走客户端默认图）。
  我克隆时反而填了个不存在的 DK ⇒ **清空配置**即可，不出图。
- `anniv_visit_bg` / `anniv_visit_pack`：画的是「礼包卖的那套门头装扮」实景，
  而周年礼包 211142 目前卖的还是**马戏同款樱花三件套**（克隆时 Reward 组没换）⇒ 等套装拍板。
"""
import json
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

GRFAL = r"C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py"
BASE = os.path.dirname(os.path.abspath(__file__))
S = r"C:\x3-project\client\Assets\Res\UI\Spirits"


def R(*a):
    return os.path.join(S, *a)


# 周年识别色 —— 所有跨期共用件统一走这套
NAVY = ("deep midnight navy blue and polished warm gold, with sapphire-blue gem accents and "
        "ivory-white highlights; a formal, celebratory gala look")

GREEN = ("Composition: the single object centered on a flat solid pure green #00FF00 background "
         "with clear green margin on all four sides. Style: polished painterly 3D game UI icon, "
         "crisp clean edges, bold readable silhouette at 124x136 pixels - favour a clear "
         "silhouette over fine detail.")

BAN = ("Reject: no text, no letters, no numbers, no watermark; no red-and-white circus stripes, "
       "no circus tent, no bunting, no balloons; no pink cherry blossom; no snow, no ice, "
       "no frost crystals; no neon glow; no photorealistic photo; no flat minimal vector design; "
       "no shadow cast onto the green background.")


def brief(keep, change, compo=GREEN):
    return ("Recreate the game UI icon shown in reference image 1 with the SAME composition, "
            "SAME camera angle, SAME lighting and SAME painterly game-UI style, but restyled "
            "into an ANNIVERSARY GALA theme.\n\nKEEP: " + keep + "\n\nRESTYLE the palette to: "
            + NAVY + ". " + change + "\n\n" + compo + "\n" + BAN)


ICONS = {
    "market_icon": (
        R("ActivityImg", "img_Activity_circus_exchange_icon.png"),
        "the round ornate medallion frame filling the icon, with a small market stall scene set "
        "inside the circular opening, and a small gem centred on the bottom rim of the frame.",
        "The frame becomes gold filigree over deep navy enamel; inside the opening is a small "
        "elegant treasure-market stall with a navy awning, gold trim and a few gold coins, gilded "
        "goblets and sapphire gems on the counter."),

    "voyage_market_icon": (
        R("ActivityImg", "img_Activity_icon_Monopoly_market.png"),
        "the three-quarter view of a small wheeled market cart with a striped awning over it, "
        "goods piled on the counter, and a large spoked wheel visible on the near side.",
        "The awning becomes navy-and-ivory panels with gold scalloped trim; the cart body is dark "
        "polished wood with gold fittings; the wheel is gilded like a ships wheel; the goods on "
        "the counter are gold coins, sapphire gems and a small gilded chest."),

    "voyage_puzzle_icon": (
        R("ActvVoyage", "img_Activity_navigation_icon_2.png"),
        "the overall silhouette proportions and the way one single large object fills the icon "
        "with a thin gold outline around it.",
        "REPLACE the shell with a single large JIGSAW PUZZLE PIECE seen face-on, tilted slightly: "
        "deep navy enamel face with a gold bevelled edge, a small sapphire gem inset in its "
        "centre, and faint gold filigree engraved across the face."),

    "voyage_bp_icon": (
        R("ActvVoyage", "img_Activity_navigation_icon_3.png"),
        "the pointed multi-ray star burst behind, and the round compass-like medallion centred on "
        "top of it.",
        "The star burst becomes polished gold rays over a deep navy under-layer; the central "
        "medallion is a gold-rimmed navy compass rose with a sapphire cabochon at its hub."),

    "star_rally_icon": (
        R("Activity", "icon_actv_star_rally.png"),
        "the single large five-pointed star filling the icon, with the draped theatre curtains "
        "framing it on the left and right.",
        "The star becomes brilliant polished gold with a warm inner glow and a small sapphire at "
        "its heart; the draped curtains become deep midnight navy velvet with gold rope tie-backs "
        "and gold fringe."),

    "gacha_icon": (
        R("ActivityImg", "img_Activity_circus_gacha_icon.png"),
        "the front view of a capsule-toy gumball machine: rounded glass globe on top holding "
        "coloured capsules, a body below with a round dial and a dispensing slot, standing on a "
        "base.",
        "The machine body becomes deep navy lacquer with gold beading, gold dial and gold claw "
        "feet; the glass globe holds ivory-white and gold capsules with a few sapphire-blue ones."),

    "checkin_icon": (
        R("ActivityImg", "img_Activity_circus_checkin_icon.png"),
        "the tilted calendar page filling most of the icon with a large check mark on it, and "
        "small props tucked behind its lower-left and lower-right corners.",
        "The calendar becomes ivory parchment with a gold-embossed border and navy header bar; "
        "the props behind become a small gilded goblet and a navy ribbon with a gold seal.\n\n"
        "*** THE GREEN CHECK MARK IS EXCLUDED FROM THE RESTYLE ***\n"
        "Copy the big check mark from reference image 1 PIXEL FOR PIXEL: same shape, same "
        "position, same size, and above all the SAME BRIGHT GRASS-GREEN COLOUR with its "
        "glossy highlight. Do not recolour it, do not tint it, do not harmonise it with the "
        "new palette. Everything else on the icon changes; the green tick does not. It is the "
        "only saturated green in the picture and it must stay that way - players read that "
        "green tick as the 'already signed in' state, so a navy or gold tick is a bug."),

    "hunt_icon": (
        R("Activity", "img_Activity_icon_81.png"),
        "the small pavilion standing behind with an open treasure chest spilling loot in front "
        "of it.",
        "The pavilion becomes a navy-and-gold canopied gala pavilion with gold poles and a gold "
        "finial; the chest is dark wood with heavy gold banding, spilling gold coins, sapphire "
        "gems and a gilded goblet."),

    "visit_icon": (
        R("ActivityImg", "img_Activity_circus_visit_icon.png"),
        "one closed envelope lying at a slight tilt filling most of the frame, a round wax seal "
        "on the envelope flap, and a decorative botanical spray resting diagonally across its "
        "left side.",
        "The envelope becomes ivory-cream paper with a deep navy inner lining showing at the "
        "flap, an embossed gold filigree border and gold-foil corner ornaments; the wax seal is "
        "deep navy wax stamped with a small gold crown; the botanical spray becomes gilded "
        "laurel leaves with two or three ivory-white blossoms and a navy silk ribbon curling "
        "off it."),

    "voyage_hud_icon": (
        R("ActivityImg_Download", "img_Activity_anniv_hud_icon.png"),
        "the round medallion with the ornate gold laurel-and-filigree surround, the deep navy "
        "enamel centre disc, and the small gem accents on the surround - keep this frame "
        "IDENTICAL.",
        "REPLACE only the emblem on the centre disc: instead of the numeral, put a gold ships "
        "wheel seen face-on with a small sapphire at its hub."),
}

ITEM = {
    "interact_token": (
        R("ItemIcons", "icon_global_anniversary_invitation.png"),
        "the three-quarter view of a single flat object filling the icon with a gold ornamental "
        "border and a round gold emblem in its middle.",
        "REPLACE it with a single round TOKEN / medallion seen face-on, tilted slightly: deep "
        "navy enamel face inside a heavy gold rope-twist rim, a pair of gilded laurel sprigs "
        "meeting at the bottom, and at the centre two small gold hearts overlapping, with one "
        "sapphire cabochon above them. A short navy silk ribbon hangs from the bottom of the rim.",
        "Composition: the single token centered on a flat solid pure green #00FF00 background "
        "with clear green margin on all four sides. Style: polished painterly 3D game item icon, "
        "crisp clean edges, bold readable silhouette at 256x256 pixels."),
}

BGS = {
    "monopoly_bg_pirate": (
        R("ActvVoyage", "img_Activity_voyage_anniversary_bg_samira.png"), "portrait_9_16",
        "Recreate the vertical game activity background shown in reference image 1 with the SAME "
        "layout, SAME depth and SAME painterly style: an open sea-and-sky scene that stays quiet "
        "and uncluttered in the middle band so a game board can sit on top of it.\n\n"
        "RESTYLE the theme to a PIRATE ANNIVERSARY GALA night: a moonlit open sea under a deep "
        "midnight-navy sky with warm gold clouds near the horizon, a tall pirate galleon with "
        "dark sails and gold trim anchored far off to one side, small warm lanterns strung "
        "between distant masts, and gold light glittering on the water. Keep the centre of the "
        "image calm, low contrast and free of large objects.\n"
        "Reject: no text, no letters, no numbers, no watermark; no skull-and-crossbones flag; "
        "no circus stripes; no snow or ice; no neon glow; no people in the foreground; "
        "no large object blocking the centre."),

    "star_rally_bg": (
        R("ActivityImg_Download", "img_Activity_star_rally_bg.png"), "portrait_9_16",
        "Recreate the vertical game activity background shown in reference image 1 with the SAME "
        "layout, SAME depth and SAME painterly style, keeping the same quiet uncluttered middle "
        "band so UI panels can sit on top of it.\n\n"
        "RESTYLE the theme to an ANNIVERSARY GALA: " + NAVY + ". A deep midnight-navy hall "
        "opening onto a starlit sky, gold filigree arches at the top edge, warm gold light "
        "pooling from below, gilded laurel garlands and a scatter of small gold stars and "
        "sapphire sparkles. Keep the centre calm, low contrast and free of large objects.\n"
        "Reject: no text, no letters, no numbers, no watermark; no circus stripes, no bunting, "
        "no balloons; no snow or ice; no neon glow; no people in the foreground; "
        "no large object blocking the centre."),
}


def submit(name, prompt, ref, aspect):
    assert os.path.exists(ref), "参考图不存在: " + ref
    params = {"prompt": prompt, "model": "gpt", "aspect_ratio": aspect}
    r = subprocess.run([sys.executable, GRFAL, "--tool", "generate_image",
                        "--params", json.dumps(params, ensure_ascii=False),
                        "--file", "image=" + ref, "--submit-only"], capture_output=True)
    out = r.stdout.decode("utf-8", "replace")
    m = re.search(r'"task_id"\s*:\s*"([^"]+)"', out)
    tid = m.group(1) if m else None
    print("  %-22s task_id=%s%s" % (name, tid, "" if tid else "  <- 提交失败: " + out[:160]))
    return {"task_id": tid, "ref": ref, "aspect": aspect}


def main():
    only = set(sys.argv[1:]) or None
    tasks = {}
    for n, (ref, keep, change) in ICONS.items():
        if only and n not in only:
            continue
        tasks[n] = submit(n, brief(keep, change), ref, "square")
    for n, (ref, keep, change, compo) in ITEM.items():
        if only and n not in only:
            continue
        tasks[n] = submit(n, brief(keep, change, compo), ref, "square")
    for n, (ref, aspect, prompt) in BGS.items():
        if only and n not in only:
            continue
        tasks[n] = submit(n, prompt, ref, aspect)

    tp = os.path.join(BASE, "_tasks.json")
    merged = json.load(open(tp, encoding="utf-8")) if os.path.exists(tp) else {}
    merged.update(tasks)
    with open(tp, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=1)
    ok = sum(1 for v in tasks.values() if v["task_id"])
    print("\n提交 %d/%d 成功，清单已合并写入 _tasks.json" % (ok, len(tasks)))
    return 0 if ok == len(tasks) else 1


if __name__ == "__main__":
    sys.exit(main())
