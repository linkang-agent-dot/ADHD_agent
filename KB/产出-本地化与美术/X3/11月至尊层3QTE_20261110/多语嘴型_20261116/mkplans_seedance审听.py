# -*- coding: utf-8 -*-
"""Seedance 四语嘴型 → 8 条审听 plan（喂 KB/方法论/tools/x3_onepiece_build.py）。
在各角色已有的多语审听 plan（BGM/环境/音效/QTE 示意同游戏）上换三样：
 画面 = seedance_build.py 出的游戏成片 RoleF..._{lang}.mp4（整条，不再拼段）
 人声 = build/voice/<skin>/<lang>/line_0n.ogg，at = 游戏 json 里该语言 langT.t
 字幕 = worktree Text 表当前 {lang} 列，时间 = langT [t, t+dur]
用法: python mkplans_seedance审听.py  → 写 WD/review/plan_<角色>_<lang>.json，并打印 build 命令
"""
import json, os, io, csv, copy
WD = r"D:\KB_录屏过程稿\产出-本地化与美术\X3\11月至尊层3QTE_20261110\多语嘴型_20261116\seedance"
KB = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\11月至尊层3QTE_20261110"
WT = r"D:\x3wt\xingli-kiss-long-df-20261116"
CH = {
    "星璃": dict(skin="104404", hero="1044", plan=os.path.join(KB, "星璃_104404", "一条成片", "plan_v1.3j_A2_{lang}.json")),
    "艾琳娜": dict(skin="104703", hero="1047", plan=os.path.join(KB, "艾琳娜_104703", "一条成片", "plan_v7d_A硬切_{lang}.json")),
}
rows = {}
with io.open(os.path.join(WT, "gdconfig", "tsv", "i18n", "Text__Text.tsv"), encoding="utf-8", newline="") as f:
    rd = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
    head = next(rd)
    for r in rd:
        if r and r[0].startswith("TXT_HeroClubQte_1044") or r and r[0].startswith("TXT_HeroClubQte_1047"):
            rows[r[0]] = dict(zip(head, r))
os.makedirs(os.path.join(WD, "review"), exist_ok=True)
for name, c in CH.items():
    gj = json.load(io.open(os.path.join(WT, "client", "Assets", "Res", "Audio", "HeroClubQte", c["skin"],
                                        f"RoleF{c['hero']}_{c['skin']}_interact_intimate_qte.json"), encoding="utf-8"))
    for lang in ["en", "ru", "de", "fr"]:
        p = copy.deepcopy(json.load(io.open(c["plan"].format(lang=lang), encoding="utf-8")))
        p["_说明多语"] = f"{lang} Seedance 嘴型审听版（11-16）：画面=游戏成片 _{lang}.mp4，人声=Seedance 自念，时间=json langT。"
        p["video_parts"] = [{"src": os.path.join(WD, "build", "video", f"RoleF{c['hero']}_{c['skin']}_interact_intimate_qte_{lang}.mp4"), "ss": 0, "to": None}]
        clips, subs = [], [s for s in p["subs"] if s.get("player")]
        for i, ln in enumerate(gj["lines"]):
            lt = next(x for x in ln["langT"] if x["lang"] == lang)
            clips.append({"wav": os.path.join(WD, "build", "voice", c["skin"], lang, f"line_{i + 1:02d}.ogg"), "at": lt["t"]})
            subs.append({"t0": lt["t"], "t1": round(lt["t"] + lt["dur"], 3), "text": rows[ln["text"]][lang]})
        p["voice"]["clips"] = clips
        p["subs"] = sorted(subs, key=lambda s: s["t0"])
        out = os.path.join(WD, "review", f"plan_{name}_{lang}.json")
        json.dump(p, io.open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(out, [(s["t0"], s["text"]) for s in p["subs"]])
