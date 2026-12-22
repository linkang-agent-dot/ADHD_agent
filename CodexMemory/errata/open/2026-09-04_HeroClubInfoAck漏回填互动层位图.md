# HeroClubInfoAck漏回填互动层位图

- 日期：2026-09-04
- 现象：服务端已有heroInteractLayerUnlock，英雄皮肤属性框仍显示互动属性未激活
- 根因：客户端HeroClubMeta.OnHeroClubInfoAck只回填heroInteractData等字段，遗漏heroInteractLayerUnlock；只有刚解锁的UpdateDataNtf才会写入本地位图
- 处理：在InfoAck回填heroInteractData后同步清空并复制heroInteractLayerUnlock，重新进入页面即可按服务端状态显示已激活
- 状态：已修正
