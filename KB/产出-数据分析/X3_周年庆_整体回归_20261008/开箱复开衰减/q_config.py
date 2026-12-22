r"""开箱复开衰减 · ①历届开箱大奖配置（只读）。真源 = git -C C:\x3-project show <ref>:gdconfig/tsv/<表>.tsv。→ config_prizes.json
链：ActvCrafting(大奖池 RewardGroup / 阶段奖 OtherRewardGroup / SupremeSkinID) → ActvCraftingReward(池内物品) → ActvOnline.RankID → RankRewardSlotCfg → Reward → Item → HeroSkin(品质 CollectTxt)。"""
import subprocess, csv, io, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
REF = "origin/master"
def tsv(t, ref=REF):
    s = subprocess.run(["git", "-C", r"C:\x3-project", "show", f"{ref}:gdconfig/tsv/{t}.tsv"], capture_output=True).stdout.decode("utf-8")
    rows = list(csv.reader(io.StringIO(s), delimiter="\t")); hi = [i for i, r in enumerate(rows[:10]) if r and r[0] == "ID"][0]
    return rows[hi], rows[hi + 1:]
_, craft = tsv("ActvCrafting__ActvCrafting"); _, cr = tsv("ActvCrafting__ActvCraftingReward"); _, oth = tsv("ActvCrafting__ActvCraftingOtherReward")
ah, ao = tsv("ActvOnline__ActvOnline"); _, slot = tsv("Rank__RankRewardSlotCfg"); _, rw = tsv("Reward__Reward"); _, it = tsv("Item__Item")
sh, sk = tsv("Hero__HeroSkin"); _, hero = tsv("Hero__Hero")
item = {r[0]: r for r in it}; skin = {r[0]: dict(zip(sh, r)) for r in sk}; heroname = {r[0]: r[2] if len(r) > 2 else "" for r in hero}
def item_skin(iid):
    r = item.get(iid)
    if not r or r[4] != "21": return None
    sid = r[8].split("|")[0]; s = skin.get(sid, {})
    return dict(item=iid, item_name=r[1], skin_id=sid, skin_name=s.get("Name"), hero_id=s.get("Group"), quality=s.get("CollectTxt"), tag=s.get(sh[1]), desc=r[3])
def reward_items(g): return [r[3] for r in rw if len(r) > 4 and r[1] == g]
out = {}
for c in craft:
    if c[0] not in ("1514", "1515", "1516", "1517", "1518", "1519"): continue
    a = next((r for r in ao if len(r) > 20 and r[4] == c[0] and r[5] == "15"), None)
    rank = a[20] if a else ""
    pool = [dict(item=r[2], name=r[3], weight=r[6], tier=r[9] if len(r) > 9 else "") for r in cr if r[1] == c[4]]
    pool_skins = [item_skin(p["item"]) for p in pool if item_skin(p["item"])]
    stage = [(r[3], r[2]) for r in oth if r[1] == c[5]]
    stage_skins = [dict(need=n, **item_skin(i)) for n, g in stage for i in reward_items(g) if item_skin(i)]
    rank_skins = []
    for s in slot:
        if s[1] == rank:
            for i in reward_items(s[4]):
                k = item_skin(i)
                if k: rank_skins.append(dict(slot=f"{s[2]}-{s[3]}", **k))
    sup = skin.get(c[13]) if len(c) > 13 and c[13] else None
    out[c[10] or c[0]] = dict(crafting=c[0], ao=a[0] if a else None, actv_name=a[2] if a else None, desc=a[3] if a else None, rank=rank,
        pool_grand=pool_skins, stage_grand=stage_skins, rank_grand=rank_skins,
        supreme=dict(skin_id=c[13], name=sup.get("Name"), quality=sup.get("CollectTxt"), advance_from=sup.get("AdvanceFromSkinID"), cost=sup.get("AdvanceCost")) if sup else None)
# 万圣（未进 master）：阿迪娜两档在福箱分支；夜玫瑰 104202/104203 任何远端分支都没配，只能引设计文档
hb = "origin/feature/halloween-luckybox-adina-20260924"
h2, sk2 = tsv("Hero__HeroSkin", hb)
out["万圣(未上线)"] = dict(branch=hb, skins=[{k: dict(zip(h2, r)).get(k) for k in ("ID", "Name", "Group", "CollectTxt", "AdvanceFromSkinID", "AdvanceCost")} for r in sk2 if r[0] in ("102203", "102204", "104202", "104203")],
    note="夜玫瑰 104202/104203 在 origin 全部分支均未配置（10-08 查）；主题取自 KB 设计文档：传说=橙金万圣舞会礼服，至尊=吸血鬼")
json.dump(out, open(os.path.join(HERE, "config_prizes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in out.items(): print(k, json.dumps(v, ensure_ascii=False)[:600])
