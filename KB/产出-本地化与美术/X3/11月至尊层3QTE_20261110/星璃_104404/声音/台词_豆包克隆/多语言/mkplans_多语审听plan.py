# 星璃 104404 四语审听 plan（照艾琳娜同名脚本）。用法：python mkplans_多语审听plan.py <Text__Text.tsv>
# 画面/QTE/BGM/音效/长吻(A2+压配乐0.3)同 plan_v1.3j_A2_去杂音；人声换 game_voice/{lang}/line_01~03.ogg（at=游戏时间轴）；
# 字幕/玩家回应/QTE 文案取 Text 表 TXT_HeroClubQte_104404_* 的 {lang} 列（QTE 动词前缀仅审片示意）。
import json, os, copy, sys, csv
B = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\11月至尊层3QTE_20261110\星璃_104404"
base = json.load(open(os.path.join(B, "一条成片", "plan_v1.3j_A2_去杂音.json"), encoding="utf-8"))
COL = {"en": "en", "ru": "ru", "de": "de", "fr": "fr"}
NAME = {"en": "Celeste", "ru": "Селеста", "de": "Celeste", "fr": "Celeste"}
VERB = {"en": ["Swipe up", "Hold", "Tap"], "ru": ["Проведи вверх", "Удерживай", "Нажми"],
        "de": ["Nach oben wischen", "Gedrückt halten", "Tippen"], "fr": ["Glisser vers le haut", "Maintenir", "Toucher"]}
rows = {}
with open(sys.argv[1], encoding="utf-8", newline="") as f:
    rd = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
    head = next(rd)
    for r in rd:
        if r and r[0].startswith("TXT_HeroClubQte_104404_"):
            rows[r[0].rsplit("_", 1)[1]] = dict(zip(head[3:], r[3:]))
gv = os.path.join(B, "声音", "台词_豆包克隆", "多语言", "game_voice")
rp = lambda p: p if os.path.isabs(p) or ":" in p[:3] else os.path.normpath(os.path.join(B, "一条成片", p))
AT = [1.48, 8.064, 13.934]
for lang, col in COL.items():
    T = {k: v[col] for k, v in rows.items()}
    p = copy.deepcopy(base)
    p["_说明多语"] = f"{lang} 审听版：同 plan_v1.3j_A2_去杂音，人声换 game_voice/{lang}/line_01~03.ogg；字幕/QTE 文案用 Text 表 {lang} 列。"
    p["speaker"] = NAME[lang]
    for k, q in enumerate(p["qte"]):
        q["text"] = f"{VERB[lang][k]} · {T['H%d' % (k + 1)]}"
    for s in p["subs"]:
        if s.get("player"):
            s["text"] = T["R1"]
        else:
            s["text"] = T["L%d" % (min(range(3), key=lambda i: abs(AT[i] - s["t0"])) + 1)]
    p["voice"]["clips"] = [{"wav": os.path.join(gv, lang, f"line_0{i + 1}.ogg"), "at": AT[i]} for i in range(3)]
    for vp in p["video_parts"]:
        vp["src"] = rp(vp["src"])
    for key in ("bgm", "amb"):
        p[key]["clip"] = rp(p[key]["clip"])
    for s in p["sfx"]:
        s["clip"] = rp(s["clip"])
    out = os.path.join(B, "一条成片", f"plan_v1.3j_A2_{lang}.json")
    json.dump(p, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(out, [s["text"] for s in p["subs"]])
