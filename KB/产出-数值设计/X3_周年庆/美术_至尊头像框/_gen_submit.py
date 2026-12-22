# -*- coding: utf-8 -*-
r"""至尊套装「主题头像框」两套 —— 凌霜鎏金纪年 / 柳柳盛宴礼服。

## 为什么要出
`Item 5304312 / 5301412`（至尊套装组件-主题头像框）要按正规头像框配法落地
（type=9 + c7=4 + c8=<AvatarFrameCfg ID>|-1），但**框体本体图不存在**：
仓里只有 `img_hero_supremeset_icon_frame`（套装界面的小图标），
`Img_Player_AvatarFrame_*` 这一族 99 张里没有 frost/liuliu/supreme 任何一张。
硬配会指向不存在的 DK ⇒ 解析成空 ⇒ 沿用上一张贴图（串成别人的框）。

## 规格（量现役 99 张所得）
- **256×256，透明底**
- 结构 = **圆环 + 一侧堆装饰**，正中是圆形镂空（玩家头像从这里露出来）
- 参考件：`Img_Player_AvatarFrame_anniversary`（1周年彩环：奶油环 + 左下蛋糕/礼盒 + 右侧气球 + 一个金"1"）
  `Img_Player_AvatarFrame_05`（金环 + 左下蓝色浪花 + 三颗星）

## ★ 中央必须真镂空
头像框是**叠在玩家头像之上**的一层。中央那块必须 alpha=0，否则会把头像糊住。
`_finalize.py` 会硬校验「中心 40% 直径圆内 alpha 必须全 0」，不达标直接拒。

## 配色：跟各自皮肤走，不用周年通用识别色
这两张是**分皮肤**的至尊专属件（不是跨期共用件），所以：
- 凌霜「鎏金纪年」= 黑曜 + 抛光金 + 少量石榴红（与凌霜头衔框 / 福箱同源）
- 柳柳「盛宴礼服」= 蓝宝石 + 抛光金 + 象牙白玫瑰（与柳柳头衔框同源）
（对比：入口框架那套是挂 ActvGroup 全期共用，才走藏青金通用色。判据 = 这件跟不跟皮肤绑。）
"""
import json
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

GRFAL = r"C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py"
BASE = os.path.dirname(os.path.abspath(__file__))
AF = r"C:\x3-project\client\Assets\Res\UI\Spirits\Personalise\AvatarFrame"
REF = os.path.join(AF, "Img_Player_AvatarFrame_anniversary.png")

COMMON = (
    "Recreate the circular player-avatar frame shown in reference image 1 with the SAME "
    "structure and SAME painterly 3D game-UI style: a decorated RING occupying the picture, "
    "with ornament clustered on one side and along the lower part of the ring, and a large "
    "PERFECTLY CIRCULAR EMPTY HOLE in the exact centre.\n\n"
    "*** THE CENTRE MUST BE COMPLETELY EMPTY *** — this frame is drawn ON TOP of the player's "
    "portrait, so the central circular opening (about 60 percent of the picture width) must be "
    "fully transparent: nothing crosses it, no veil, no glow, no gem, no ribbon passing over it. "
    "Only the ring itself and the ornament OUTSIDE the ring may be drawn.\n\n"
    "Composition: the frame centered on a flat solid pure green #00FF00 background, the ring "
    "nearly filling the square with a small green margin; the central hole is ALSO pure green "
    "#00FF00 so it becomes transparent. Square 1:1 framing. Readable at 256x256 pixels.\n"
    "Reject: no text, no letters, no numbers, no watermark; no birthday cake, no candles, "
    "no balloons; no red-and-white circus stripes; no photorealistic photo; "
    "no flat minimal vector design; no shadow cast onto the green background; "
    "nothing overlapping the central opening."
)

JOBS = {
    "frost": (
        "至尊头像框-凌霜-鎏金纪年",
        "THEME — Gilded Chronicle (Frost), a black-and-gold gala: the ring is deep OBSIDIAN "
        "BLACK enamel with polished antique-gold beading along both its edges and fine gold "
        "filigree engraved into the band. Ornament sits at the LOWER-LEFT and sweeps up the "
        "LEFT side: gilded acanthus scrollwork, a crescent-moon motif, two or three small "
        "deep-garnet-red gems, and a slim black silk ribbon curling outward away from the ring. "
        "A few tiny gold sparkles float outside the ring. Overall: obsidian black + warm gold, "
        "formal and severe."),
    "liuliu": (
        "至尊头像框-柳柳-盛宴礼服",
        "THEME — Feast Gown (Liu Liu), a sapphire-and-gold banquet: the ring is polished warm "
        "GOLD with deep sapphire-blue enamel inlaid along its band. Ornament sits at the "
        "LOWER-LEFT and sweeps up the LEFT side: two or three large fully-open roses, half "
        "creamy ivory-white and half deep sapphire blue, seated in gilded scrolled cradles with "
        "gilded acanthus leaves behind, plus one diamond-cut blue sapphire. A few tiny gold "
        "sparkles float outside the ring. Overall: sapphire blue + warm gold + ivory white, "
        "lush and celebratory."),
}


def main():
    only = set(sys.argv[1:]) or None
    assert os.path.exists(REF), "参考图不存在: " + REF
    tasks = {}
    for name, (cn, theme) in JOBS.items():
        if only and name not in only:
            continue
        prompt = COMMON + "\n\n" + theme
        params = {"prompt": prompt, "model": "gpt", "aspect_ratio": "square"}
        r = subprocess.run([sys.executable, GRFAL, "--tool", "generate_image",
                            "--params", json.dumps(params, ensure_ascii=False),
                            "--file", "image=" + REF, "--submit-only"], capture_output=True)
        out = r.stdout.decode("utf-8", "replace")
        m = re.search(r'"task_id"\s*:\s*"([^"]+)"', out)
        tid = m.group(1) if m else None
        tasks[name] = {"task_id": tid, "cn": cn, "ref": REF, "aspect": "square"}
        print("  %-8s %-26s task_id=%s%s" % (name, cn, tid,
                                             "" if tid else "  <- 失败: " + out[:160]))
    tp = os.path.join(BASE, "_tasks.json")
    merged = json.load(open(tp, encoding="utf-8")) if os.path.exists(tp) else {}
    merged.update(tasks)
    with open(tp, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=1)
    ok = sum(1 for v in tasks.values() if v["task_id"])
    print("\n提交 %d/%d 成功" % (ok, len(tasks)))
    return 0 if ok == len(tasks) else 1


if __name__ == "__main__":
    sys.exit(main())
