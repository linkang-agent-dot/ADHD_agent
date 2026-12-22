# -*- coding: utf-8 -*-
import base64, io, os
from PIL import Image
R = os.path.dirname(os.path.abspath(__file__))
def b64(p, w):
    im = Image.open(p).convert("RGB"); im = im.resize((w, round(im.size[1] * w / im.size[0])), Image.LANCZOS)
    bf = io.BytesIO(); im.save(bf, "JPEG", quality=86); return "data:image/jpeg;base64," + base64.b64encode(bf.getvalue()).decode()
P = [
 ("01_主界面待机", "01_主界面待机_1s.png", "1s", [
   "<b>整页照福箱 UIActvCrafting 的结构排</b>，背景用星璃包装（大富翁星璃背景 img_Activity_voyage_blackfriday_bg_celeste）",
   "<b>星璃 SBS</b>（福箱 Role 节点）：celeste_skin04_entrance_sbs（至尊展示 SBS，1216×1080 左彩右透明），人物居中偏右、约 1000 高；图中是第 12 秒落定帧",
   "<b>右侧特性列</b>（福箱 FeatureEntries）：传说 / 至尊切换 → 套装入口（现役 img_hero_supremeset_icon_skin_celeste）→ <b>预览播放</b>（福箱 BtnPlayCG，点开见 08 页）",
   "<b>顶部</b>（福箱 Top）：标题 / 倒计时 / 描述，右上 ! 说明、% 概率（这块是页面自己的，宿主只占 0–110）",
   "<b>左侧</b>：排行榜胶囊露 3 奖励（福箱 World Ranking）；兑换商店 / 收集任务放福箱 Surprise Reward 的位置",
   "<b>抽奖记录</b>（福箱 Middle/Log）→ <b>老虎机</b>（v4 放大到约 1030 宽，y 740–1597，压住英雄下半身）→ <b>累计奖励长条</b>挪到机器下方（y 1597–1721）"]),
 ("02_转动中", "02_转动中_79.8s.png", "79.8s", [
   "与待机同布局；三轴取转动帧，抽奖键 x10；积分横幅压在机器顶"]),
 ("03_结果", "03_结果_39s.png", "39s", [
   "全屏压暗，四件套同一竖轴居中：恭喜彩带 → 说明句（三个相同 橙字）→ 大奖励格 ×1.7 → 公式条 ×1.32",
   "对应 R5 待议「三个相同文字位置飘」：说明句固定在彩带下 30px、整句居中，不随奖励数变化"]),
 ("04_每日任务", "04_每日任务_98s.png", "98s + 101s", [
   "机械框竖向拉长，一屏 6 行（矩阵凭证/机甲核心/通用增强芯片/超载宝箱/成长线宝箱/万能奖牌·传说）",
   "左侧进度轨、两侧齿轮与拉杆、底部骰子保留原位；关闭键右上"]),
 ("05_奖励详情", "05_奖励详情规则_52s.png", "52s + 54s", [
   "蓝色科幻框竖向拉长，一屏 2 个分组 6 行（三个一致图形 4 行 + 两个一致图形 2 行），其余滚动",
   "每行结构不变：三符号 + 箭头 + 结果×N + 概率框"]),
 ("06_兑换商店", "06_兑换商店_43s.png", "43s + 47s", [
   "原就是 3 列，竖屏保留 3 列、一屏 6 行 18 格（两页商品）",
   "标题彩带、铃铛齿轮、左下星、右下齿轮保留；货币 1,200 与关闭在右上"]),
 ("07_排行榜", "07_排行榜_171s.png", "171s", [
   "横版中间大片空白被切掉：名次列紧贴奖励列，整表放大 ×1.15",
   "左侧两个页签（奖杯/礼包）挪到标题下一行横排"]),
 ("08_预览播放", "C:/Users/linkang/Pictures/X3验收/X3-9月周年庆/周年录屏/开箱W1-W2.png", "P2 无此页；左图为参照的 X3 福箱主界面", [
   "点主界面「预览播放」→ 全屏播星璃至尊宣传 CG（celeste_skin04_promo，本身就是 1080×1920，不用裁）",
   "右上关闭；底部 传说 / 至尊 切换播对应皮肤"])]
rows = []
for name, src, t, notes in P:
    rows.append(f"""<section><h2>{name}</h2><div class="pair">
<figure><figcaption>参照（{t}）</figcaption><img src="{b64(os.path.join(R,'源帧',src),900)}"></figure>
<figure class="v"><figcaption>竖版目标 1080×1920</figcaption><img src="{b64(os.path.join(R,'竖版稿',name+'_竖版_v5.png'),540)}"></figure>
</div><ul>{''.join('<li>'+n+'</li>' for n in notes)}</ul></section>""")
html = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>老虎机竖版目标图</title><style>
:root{{--bg:#14161b;--fg:#e8e6e1;--mut:#9a9890;--acc:#f2b632;--card:#1d2027}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",sans-serif}}
main{{max-width:1500px;margin:auto;padding:24px 16px}}h1{{font-size:24px;margin:0 0 6px}}h2{{color:var(--acc);font-size:19px;margin:0 0 10px}}
.lead{{color:var(--mut)}}section{{background:var(--card);border-radius:10px;padding:18px;margin:18px 0}}
.pair{{display:flex;gap:18px;align-items:flex-start;flex-wrap:wrap}}figure{{margin:0;flex:1 1 560px}}figure.v{{flex:0 0 360px}}
figure img{{width:100%;border-radius:6px;display:block}}figcaption{{color:var(--mut);font-size:13px;margin-bottom:4px}}
ul{{margin:12px 0 0;padding-left:20px}}.q{{border-left:4px solid var(--acc)}}table{{border-collapse:collapse}}td,th{{border:1px solid #333;padding:4px 10px}}
</style></head><body><main>
<h1>黑五老虎机 · P2 横版 → X3 竖版布局目标（第 1 步 v5 定稿）</h1>
<p class="lead">老虎机和弹窗元素都是 P2 实录原帧重排；星璃人物是至尊展示 SBS 实帧、背景是星璃大富翁背景；排行胶囊、累计长条、右侧特性列是照福箱 UIActvCrafting 画的布局示意（底板和文字是示意，图标取 P2 原图）；只用来定布局，不是最终美术。灰色块是 X3 宿主（UIActvMainPanel）占用区：顶栏 0–110、底部导航 1725–1920；标题/倒计时这版照福箱放进页面自己的 Top。确认后第 2 步按这些图改 SlotMachineGuiLayout.json 并重跑 Builder，实机录屏和本图并排交付。</p>
<section class="q"><h2>v5：按你的意见改</h2><ol>
<li><b>兑换商店、收集任务两个 HUD 入口去掉</b></li>
<li><b>传说/至尊、套装、预览播放挪到左边</b>：排行榜胶囊下方，套装和预览播放并排，整列在机器上方不压机器</li>
<li><b>右边整列空出来给皮肤预览</b>：星璃 SBS 右移、放大到约 1.2 倍</li>
<li>保留 v4：老虎机约 1030 宽、累计长条在机器下方、进场渐隐复用阶梯礼包 TitleReveal</li>
<li><b>背景</b>：图里还是大富翁星璃背景，实机前另出一版老虎机专用背景</li></ol>
<h2 style="margin-top:14px">已定（11-04）</h2><ol>
<li><b>每日收集任务、兑换商店拆成 2 个独立活动</b>，各自在节日活动组里占页签，不再从老虎机主界面进；04、06 两页就是这两个活动的页面</li>
<li>进场渐隐：首次进入自动播一次（藏 机器 + 抽奖记录 + 累计长条），预览可重播；阶段列表页下掉</li>
<li>背景另出一版老虎机专用，实机时替换</li></ol></section>
{''.join(rows)}
<section><h2>UX 自查（L1_game_ux checklist 重点项）</h2><ul>
<li>✅ 信息层级 ≤3：主界面 = 入口行 / 大奖 / 机器；弹窗 = 标题 / 列表 / 行内元素</li>
<li>✅ 主次分明：抽奖键和三轴是全屏最大元素（R5 时机器只占约 1/3 屏）</li>
<li>✅ 相关内容靠近：进度奖励条贴在机器顶、规则入口贴在三轴下方</li>
<li>⚠️ 空态：本图只有有数据态；兑换未开放、排行无人上榜两种空态 P2 录屏里有（排行榜 169s「暂时没有人上榜」），第 2 步实机时一起验</li>
<li>⚠️ 列表滚动：每日 / 规则 / 商店 / 排行在竖版一屏都显示更多行，剩余内容仍要滚动，第 2 步按 X3 ScrollRect 处理</li></ul></section>
</main></body></html>"""
out = os.path.join(R, "老虎机竖版目标图_v5_待确认_20261104.html")
open(out, "w", encoding="utf-8").write(html); print(out, round(len(html)/1024), "KB")
