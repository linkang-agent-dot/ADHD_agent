# -*- coding: utf-8 -*-
"""11-17 leader 验收拍板 B/E 的 prefab 部分（代码部分在 .cs）。
B 船队等级条：功勋币 → 原生「!」规则钮 img_Activity_yjrq_rule（公會集結令 btn_Score 同款），节点改名 Btn_Rule 开点击；
  新增 Txt_Lv「N级」（克隆 Txt_MyMerit）；填充起点让到等级字后（x=140），宽度由代码按进度算。
E 1~3 名缎带：现役 img_cm_rankbg_icon_1st/2ed/3th + img_cm_rank_icon_*（UIActvGuildList / DonorList 的 Ranks/RankN 同构：
  带 pivot(0,.5) 贴行左、高≈行高 0.92、奖章在带 x≈0.41 处）。本期功勋 Row1~3 直接挂；名次奖励行模板挂 Rank1~3（默认关，代码按名次开）。"""
import json, re
import native_lib
from native_lib import Ed, LOG, G
G.update({"rule": "9cd0c2d4014cc844ab64f67ff69bfde2",
          "band1": "ed156588487ee8142b763ac58168242f", "band2": "d050d3cda2f484f44b379e431cd9938d", "band3": "f922c67ed8cc2b6469a2f086febbdb20"})

# ---- B 船队 ----
e = Ed("UIActvGuildRegattaFleet"); P = e.P
coin = e.rt("Root/Img_MeritBg/Img_MeritCoin")
e.sprite("Root/Img_MeritBg/Img_MeritCoin", "rule", sliced=False)
P.setf(e.img("Root/Img_MeritBg/Img_MeritCoin"), "m_RaycastTarget", "1")
e.rect("Root/Img_MeritBg/Img_MeritCoin", size=(72, 72), pos=(-262, 0))
go = P.go_of(coin); P.setf(go, "m_Name", "Btn_Rule"); P._index(); LOG.append(("Fleet", "Img_MeritCoin", "rename", "Btn_Rule + raycast on"))
bg = e.rt("Root/Img_MeritBg")
src = e.rt("Root/Img_MeritBg/Txt_MyMerit")
lv_go, lv_rt = P.clone_node(src, "Txt_Lv", bg, index=2); P._index()
P.setf(lv_rt, "m_AnchoredPosition", P.V(-180, 0)); P.setf(lv_rt, "m_SizeDelta", P.V(90, 46))
lt = P.comp_by_guid(lv_go, native_lib.GUIDS["TFWText"])[0]
P.setf(lt, "m_Alignment", "4"); P.setf(lt, "m_Text", "2级")
LOG.append(("Fleet", "Root/Img_MeritBg/Txt_Lv", "new", "clone Txt_MyMerit, (-180,0) 90x46 居中"))
mt = e.text("Root/Img_MeritBg/Txt_MyMerit"); P.setf(mt, "m_Alignment", "4"); P.setf(mt, "m_Text", "3,280 / 5,000")
e.rect("Root/Img_MeritBg/Txt_MyMerit", size=(370, 46), pos=(61, 0))
e.rect("Root/Img_MeritBg/Img_LvFill", size=(0, -12), pos=(140, 0))
e.save()

# ---- E 本期功勋 Row1~3 ----
e = Ed("UIActvGuildRegattaSeasonMerit"); P = e.P
for i in (1, 2, 3):
    row = e.rt(f"Row{i}")
    P.new_image_node("Img_RankBand", row, G[f"band{i}"], anchor=(0, 0.5), pivot=(0, 0.5), pos=(4, 0), size=(182, 122), index=0)
    P._index()
    e.rect(f"Row{i}/Img_Medal", pos=(-343, 0))
    LOG.append(("SeasonMerit", f"Row{i}/Img_RankBand", "new", f"rankbg_icon_{i} 182x122 贴行左"))
e.save()

# ---- E 名次奖励行模板 ----
e = Ed("UIActvGuildRegattaRankReward"); P = e.P
row = e.rt("Root/Row")
for i in (1, 2, 3):
    bgo, brt = P.new_image_node(f"Rank{i}", row, G[f"band{i}"], anchor=(0, 0.5), pivot=(0, 0.5), pos=(6, 0), size=(231, 155), index=i - 1, active=0)
    P._index()
    P.new_image_node("Icon", brt, G[f"rank{i}"], anchor=(0, 0.5), pivot=(0.5, 0.5), pos=(95, 0), size=(120, 135))
    P._index()
    LOG.append(("RankReward", f"Root/Row/Rank{i}", "new", f"rankbg_icon_{i} 231x155 + Icon rank_icon_{i} 120x135，默认关"))
e.save()
open("log_round2.json", "w", encoding="utf-8").write(json.dumps(LOG, ensure_ascii=False, indent=1))
for l in LOG: print(l)
