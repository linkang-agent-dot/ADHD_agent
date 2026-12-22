# -*- coding: utf-8 -*-
"""猜酒杯动效录屏（FINAL）：左 = 30fps 原速实录，右 = 标注面板（x3_review_rec 同款，范式 = 万圣全活动录屏_20261013）。

原始实录（无字幕）在 D:\\KB_录屏过程稿\\产出-交互原型\\X3_猜酒杯动效方案_20261016\\实机\\raw_clean_*.mp4，
录法见 KB\\方法论\\活动程序开发\\X3客户端GUI知识.md「录屏」条（unity_focus + GameView 最大化 + ffmpeg gdigrab 30fps）。
改步骤时间点 / 文案后重跑即可。
"""
import json
import os
import pathlib
import sys

sys.path.insert(0, r"C:\ADHD_agent\KB\方法论\tools")
import x3_review_rec as rr  # noqa: E402

RAW = pathlib.Path(r"D:/KB_录屏过程稿/产出-交互原型/X3_猜酒杯动效方案_20261016/实机")
OUT = pathlib.Path(__file__).resolve().parent.parent / "猜酒杯动效录屏_20261019"
OUT.mkdir(exist_ok=True)

RULES = [
    "本地服 3080 · Unity Play 原速实录 30fps · 2026-10-19",
    "真实流程倒酒 / 提交 / 通关；客户端改动未提交",
    "倒酒开头轻微卡顿 = 测试脚本远程发指令，手点没有",
]


def s(t, state, note="", verdict="ok", issue=""):
    return {"t": t, "state": state, "note": note, "verdict": verdict, "issue": issue}


# 两段合成一条（用户 10-19「窖藏页可以放一起」）：开奖段 31.3s 之后接窖藏蜕变页
R2 = 31.3
R3 = 31.3 + 16.4  # 第三段：满段点人物领皮肤（10-19 用户：帘子掀开后人物动作要变、点中间直接获得皮肤）
CLIPS = [
    ("猜酒杯动效_开奖_通关_窖藏蜕变_领皮肤", "猜酒杯动效 · 开奖 / 通关 / 窖藏蜕变 / 领皮肤", "raw_clean_all.mp4", [
        s(0.0, "倒酒 · 酒液上涨", "倒完后杯中酒液自下而上涨满，到顶轻晃"),
        s(8.5, "逐杯开奖", "金色火漆勾、灰色火漆叉每隔 0.18s 依次砸下；猜对的杯子弹一下"),
        s(10.0, "猜错 · 酒滴落进错误区", "错杯排空，一滴同色酒从杯口跃出落进下方错误区，落点闪星光、新标记弹出"),
        s(15.0, "再倒两杯（这次都对）", "第 10 关剩下两杯"),
        s(22.0, "猜对 · 标记飞回杯里", "错误区里这杯的旧标记放大飞回杯里、闪一下消失"),
        s(23.0, "通关横幅 + 红酒飞溅", "木桶盖横幅落下停 0.8s，盖板上程序叠「第 10 关 / 已通关」；红酒在横幅后溅开"),
        s(24.5, "切关 · 旧杯下沉 · 关卡号上滚", "横幅收起，旧杯从左到右下沉淡出，顶部关卡号上滚到第 11 关，新杯入场"),
        s(R2 + 0.0, "窖藏蜕变页 · 20/50", "上次看到第 1 段：进度条涨到 20 关，帘子从第 1 段掀到第 3 段"),
        s(R2 + 2.5, "半透明帘子", "帘子透明度 0.94：没揭开的部分隐约看到人影；人站在地毯上"),
        s(R2 + 7.05, "打满 50 关 · 帘子全部掀起", "人物全身完整显示，脚落在地毯中央"),
        s(R2 + 9.6, "满段火漆印", "A1 火漆印从大到小砸在进度条终点（第 50 关）上",
          "warn", "火漆印会盖住「第 50 关」几个字，待确认"),
        s(R3 + 0.0, "满段后进入蜕变页 · 邀请动作", "帘子掀完后侍酒师换成「举杯递向玩家、点头示意」的循环动作"),
        s(R3 + 3.0, "点击领取提示", "人物脚下亮「点击领取皮肤」金牌，呼吸放大 + 星光闪烁；人物本身可点"),
        s(R3 + 9.8, "点人物 → 获得皮肤", "走背包同款「使用道具」协议，皮肤解锁后弹出通用「新皮肤！」展示窗"),
        s(R3 + 19.6, "领取完成", "关掉展示窗回到蜕变页：金牌消失，底部显示「已获得皮肤」"),
    ]),
]

for name, title, raw, steps in CLIPS:
    out_mp4 = OUT / (name + ".mp4")
    rr.compose(str(RAW / raw), steps, str(out_mp4), title=title, rules=RULES)
    (OUT / (name + "_steps.json")).write_text(
        json.dumps({"title": title, "rules": RULES, "steps": [dict(x, shot="blank.png") for x in steps]}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print("ok", out_mp4, round(os.path.getsize(out_mp4) / 1024), "KB")
