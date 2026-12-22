---
name: feedback_ui_text_no_wrap_shrink_only
description: X3 界面多语言超框时，短标签/名称/标题默认「单行只缩字不折行」，别给两行方案
metadata:
  type: feedback
---
多语言文本超框（标题、角标、道具/宝物名这类短词组）时，默认修法 = **单行 + 缩字号**，不要让它折成两行。

**Why:** 2026-09-23 挖孔修超框，我给宝物名/纪念卡角标做了「框内最多两行」方案，用户否决：「因为是一个单词，断句有问题」——词组（俄「Следующий / уровень」、德「Zerrissene / Schatzkarte」）拆两行读着别扭。即使俄语因此缩到 11 号，用户看过数字后仍选单行。

**How to apply:**
- 用 `UIHelper.FitTextSingleLine(txt, max, min)`（client `UIHelper.Text.cs`）+ prefab `m_HorizontalOverflow:1 / m_BestFit:0`；纯 prefab 的 BestFit+Wrap 保证不了单行。
- 动手前先按最长语种算单行字号，能拉宽框就先拉宽；字号会小到难读（<14）时把数字摆给用户选，别自己改成折行。
- 细节与验证法见 `KB\方法论\活动程序开发\X3客户端GUI知识.md`「标题一行+自适应」节。关联 [[project_x3_digkeys_porting]]。
