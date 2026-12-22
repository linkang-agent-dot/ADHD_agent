# -*- coding: utf-8 -*-
"""P9=B（用户 11-30 定）：圣诞购证专享单开页签 1604（克隆 1602），圣诞专享 4 行从 1602 搬到 1604（行号 1602011~014 → 1604001~004），
Privilege 121（克隆 120，EffectParam 1604，28d）先建好；商店组 163 加页签 1604。册表「证专享页签号」列等 !6427。
用法: python -X utf8 build_xmas_part3_1604.py <WT> [--apply]"""
import sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
WT = Path(sys.argv[1]); APPLY = "--apply" in sys.argv
import importlib.util
spec = importlib.util.spec_from_file_location("p2", Path(__file__).parent / "build_xmas_part2.py")
# 复用 part2 的表类（不执行 part2 主体）
src = (Path(__file__).parent / "build_xmas_part2.py").read_text(encoding="utf-8").split("rep = {}")[0]
sys.argv = [sys.argv[0], str(WT)] + (["--apply"] if APPLY else [])
g = {"__file__": str(Path(__file__).parent / "build_xmas_part2.py")}; exec(src, g); T = g["T"]
rep = {}
t = T("Shop__ShopCfg")
t.clone_after(1602, 1602, {"ID": 1604, "备注": "圣诞收藏册-圣夜鉴赏证权益商店（Privilege 121 解锁；P9=B 用户11-30定，与黑五 1602 分开）"} if "备注" in t.h else {"ID": 1604, 6: "圣诞收藏册-圣夜鉴赏证权益商店（Privilege 121 解锁；P9=B 用户11-30定，与黑五 1602 分开）"})
rep[t.name] = t.write()
t = T("Shop__ShopGroupCfg"); t.set(163, {"Content": "1603|1604|1602"}, expect={"Content": "1603|1602"}); rep[t.name] = t.write()
t = T("Shop__ShopItemCfg")
for k in range(4):
    old, new = 1602011 + k, 1604001 + k
    i = t.find(old); cells = t.raw[i].split("\t")
    assert cells[t.c("ShopType")] == "1602"
    cells[0] = str(new); cells[t.c("ShopType")] = "1604"
    cells[t.c("列1")] = cells[t.c("列1")].replace("鉴赏家5折", "圣夜鉴赏证5折").replace("仅鉴赏家", "仅圣夜鉴赏证")
    t.raw[i] = "\t".join(cells); t.n += 1
rep[t.name] = t.write()
t = T("Privilege__Privilege")
t.clone_after(120, 120, {"ID": 121, "PrivilegeName2": "圣夜鉴赏家专享商店", "EffectParam": 1604, "Duration": "28d"})
rep[t.name] = t.write()
t = T("i18n/Text__Text", hdr=("键值",))
def row(key, srckey, repl):
    cells = next(l for l in t.raw if l.split("\t")[0] == srckey).split("\t")
    cells[0] = key; cells[3:19] = repl; return "\t".join(cells)
SHOP = ["圣夜鉴赏家专享","Holy Night Connoisseur Exclusive","Exclusivo del Conocedor de la Noche Sagrada","Exclusif Connaisseur de la Nuit sacrée","Eksklusif Penilai Malam Suci","Kenner-Exklusiv der Heiligen Nacht","성야 감상가 전용","聖夜鑑賞家專享","Эксклюзив Ценителя Святой ночи","Ексклюзив Поціновувача Святої ночі","聖夜目利き専用","Esclusiva dell'Intenditore della Notte Santa","Ekskluzywne Konesera Świętej Nocy","Exclusivo do Apreciador da Noite Santa","Kutsal Gece Meraklısına Özel","สิทธิพิเศษผู้ชื่นชมราตรีศักดิ์สิทธิ์"]
PRIV = ["圣夜鉴赏家专享商店","Holy Night Connoisseur Exclusive Shop","Tienda Exclusiva del Conocedor de la Noche Sagrada","Boutique Exclusive du Connaisseur de la Nuit sacrée","Toko Eksklusif Penilai Malam Suci","Exklusiver Kennershop der Heiligen Nacht","성야 감상가 전용 상점","聖夜鑑賞家專享商店","Эксклюзивный магазин Ценителя Святой ночи","Ексклюзивна крамниця Поціновувача Святої ночі","聖夜目利き専用ショップ","Negozio esclusivo dell'Intenditore della Notte Santa","Ekskluzywny sklep Konesera Świętej Nocy","Loja Exclusiva do Apreciador da Noite Santa","Kutsal Gece Meraklısına Özel Mağaza","ร้านสิทธิพิเศษผู้ชื่นชมราตรีศักดิ์สิทธิ์"]
for key, sk, v in [("TXT_ShopCfg_ShopName_1604", "TXT_ShopCfg_ShopName_1602", SHOP), ("TXT_Privilege_PrivilegeName2_121", "TXT_Privilege_PrivilegeName2_120", PRIV)]:
    assert len(v) == 16 and not any(l.split("\t")[0] == key for l in t.raw); t.append_end(row(key, sk, v))
rep[t.name] = t.write()
print(rep, "APPLIED" if APPLY else "DRY-RUN")
