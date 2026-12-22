import json, os, copy
B=r"C:\ADHD_agent\KB\产出-本地化与美术\X3\11月至尊层3QTE_20261110\艾琳娜_104703"
base=json.load(open(os.path.join(B,"一条成片","plan_v7d_A硬切.json"),encoding="utf-8"))
L={"en":{"name":"Elena","L1":"...I've been waiting so long for you.","L2":"...Don't go.","R1":"I'm here.","H":["Tap · Take her hand","Swipe down · Slip off her gown","Tap · Hold her","Tap · Kiss her"]},
   "ru":{"name":"Елена","L1":"...Я так долго тебя ждала.","L2":"...Не уходи.","R1":"Я здесь.","H":["Нажми · Возьми её за руку","Проведи вниз · Сними с неё платье","Нажми · Обними её","Нажми · Поцелуй её"]},
   "de":{"name":"Elena","L1":"...Ich habe so lange auf dich gewartet.","L2":"...Geh nicht.","R1":"Ich bin da.","H":["Tippen · Nimm ihre Hand","Nach unten wischen · Streif ihr Kleid ab","Tippen · Umarme sie","Tippen · Küss sie"]},
   "fr":{"name":"Elena","L1":"...Je t'ai attendu si longtemps.","L2":"...Ne pars pas.","R1":"Je suis là.","H":["Toucher · Prends sa main","Glisser vers le bas · Fais glisser sa robe","Toucher · Serre-la dans tes bras","Toucher · Embrasse-la"]}}
gv=os.path.join(B,"声音","台词_豆包克隆","多语言","game_voice")
rp=lambda p: p if os.path.isabs(p) or ":" in p[:3] else os.path.normpath(os.path.join(B,"一条成片",p))
for lang,d in L.items():
    p=copy.deepcopy(base)
    p["_说明多语"]=f"{lang} 审听版：画面/QTE时间/BGM/音效同 plan_v7d_A硬切；人声换 game_voice/{lang}/line_01/02.ogg（at=游戏时间轴 2.3/16.303）；字幕/QTE文案用 Text 表 {lang} 列（QTE 动词前缀仅审片示意）。"
    p["speaker"]=d["name"]
    for k,q in enumerate(p["qte"]): q["text"]=d["H"][k]
    for s in p["subs"]:
        if s.get("player"): s["text"]=d["R1"]
        elif s["t0"]<5: s["text"]=d["L1"]
        else: s["text"]=d["L2"]
    p["voice"]["clips"]=[{"wav":os.path.join(gv,lang,"line_01.ogg"),"at":2.3},{"wav":os.path.join(gv,lang,"line_02.ogg"),"at":16.303}]
    for vp in p["video_parts"]: vp["src"]=rp(vp["src"])
    for key in ("bgm","amb"): p[key]["clip"]=rp(p[key]["clip"])
    for s in p["sfx"]: s["clip"]=rp(s["clip"])
    out=os.path.join(B,"一条成片",f"plan_v7d_A硬切_{lang}.json")
    json.dump(p,open(out,"w",encoding="utf-8"),ensure_ascii=False,indent=1); print(out)
