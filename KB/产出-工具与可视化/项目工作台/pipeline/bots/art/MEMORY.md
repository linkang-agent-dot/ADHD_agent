# 美术 bot · 记忆

只记会改变下次做法的事实，一条一行，带日期、案子编号、是哪种任务时学到的。这个 bot 接的所有任务共用这一份，复盘 bot 也会往这里写。
2026-12-21 C045 页签图标 页签这类小槽位的图标要紧裁、按自身比例交（同栏 pack_*.png 惯例，代码用 Contain）；补透明边凑槽位比例会被 art_spec_check 判 1。竖长的衣橱放进 72px 页签看不清里面的东西，换装页签用衣架礼服更好认
2026-12-21 C045 出图 media-worker 交 pending_poll 后由主 agent 接手：check-task 拿 url → remove_background 直接传 url；注意 open(q,'wb').write(urlopen(..)) 下载失败会留下 0 字节文件，重跑前要删掉
2026-12-22 C061 活动HUD图标 art_spec_check 对透明件按「主体 bbox」判比例（124x136 要 0.912±2%），verify_transparency 又要外圈 5%（6px）≥80% 透明：主体先裁到 0.912，再缩进 112×123 居中，两个检查都能过。GPT 出 1:1 的图主体常偏宽，提示词里直接写「silhouette taller than wide, width about 88% of height」；圆环构图只留上下两个准星刻度
2026-12-22 C061 出图 绿幕 + remove_background 后边缘有大量绿溢色（每张约 1 万像素），主体本身不含绿色时做 G→max(R,B) 去溢色再缩图；原 Boss 图里的红绿围巾要在提示词里改成红白，否则会被绿幕吃掉
