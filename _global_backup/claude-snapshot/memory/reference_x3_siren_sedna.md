---
name: reference_x3_siren_sedna
description: "X3 海妖塞德娜(用户常写成\"赛德娜\")=40011005 鲨鱼，资源/配置/皮肤分支速查"
metadata:
  node_type: memory
  type: reference
  originSessionId: 1a1fba9a-2918-484d-ba3e-e68ae05bbab8
  modified: 2026-10-21T06:53:42.767Z
---

- 正式写法是「塞德娜」，用户会打成「赛德娜」，配置里搜「赛」一条都搜不到。英文资源名=Sedna。海妖 ID 40011005，本体皮肤 40020501，模型 DK_Mecha_BlackShark(`Res/Unit/WorldMap/Kraken/BlackShark`，不是 WhaleShark 目录)。
- 2026-10-14 X3NEW-3437 由 gongliang 入库(视频 176 个文件 + DK 重指 + 配置)，10-21 已在 master/qa/df/dev 四条分支上配置一致；master 上相关配置引用的 183 个 DK 全部能找到文件，没有死链。
- 皮肤「塞德娜·浴」40020502(史诗紫，券 54003/54004，模型 BlackShark2) 在 `deliver/sedna-skin-bath-dev-20261021`，MR !4102→dev(10-21 仍 opened)。
- 查法：`git grep 40011005 origin/<分支> -- gdconfig/tsv` + Path_*.asset 解 objPath，再查对应文件在不在 tree 里。同族海妖：提亚马特 40011002 / 海鳐 40011001 / 阿斯忒里亚 40011003 / 斯库拉 40011004。
- 「浴」比原皮缺：皮肤立绘(DK_SirenImg)、全身立绘(DK_FullBody)——客户端 `MechaConst.PickDK` 空值回退本体行，所以显示的是原皮的图，不报错；模型 BlackShark2 只换了材质和两张贴图，网格/动画沿用 BlackShark。初版提交写明名字/描述占位、数值照提亚马特 40020202 待确认。
- 换色做法 + 和提亚马特紫夜迷航的对比 = `KB\产出-本地化与美术\X3\海妖皮肤\塞德娜_浴_换色对比_20261021\_说明.md`（浴=程序 HSV 换色、去红，无专属皮肤特效；紫夜迷航=美术手绘红→紫 + SeaDragon_Skin 特效）。LFS 贴图读法：`git show <分支>:<路径> | git lfs smudge > x.tga`。
