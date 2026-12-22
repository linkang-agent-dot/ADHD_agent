# -*- coding: utf-8 -*-
"""阿米娜「一条成片」：seadance25 只锁首帧、一次生成 15s（照 3c 艾琳娜 pilot_A：task 20261111-164511-18cf）。
用法：python mk_long.py <条名 L1/L2/..> <首帧png>
☠只锁首帧、不锁尾帧（用户 11-11：「问题出在锁尾帧的风格问题」）；下一条首帧=上一条实际末帧（mk_step.py lastframe）。
每建一条就往 调用记录.json 记一次（用户在意成本）。
"""
import datetime, json, os, secrets, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASKS = os.path.expanduser(r"~\.claude\skills\x3-media\state\tasks")
STYLE = "保持首帧图片的半写实厚涂插画风格、光影和色调完全不变，不要变成3D、皮克斯、卡通、动漫或真人照片风格。"
CHAR = ("一位成年女性阿米娜，人物脸型、五官、发型与首帧完全一致：两条红褐色麻花辫，金色圈耳环，戴亮红色三角帽（只有细金边，没有任何徽章），"
        "宽松白衬衫，里面是她原本的红色泳衣，遮盖程度和首帧一致。夕阳下的海边木码头。"
        "观众是第一人称视角，只在画面边缘露出手和前臂，绝不露脸。画面里只有一根鱼竿。镜头稳定，动作流畅自然，不要抖动，不要剪切。")
TAIL = "不要添加任何新物件、字幕、文字或界面。"
BEATS = {
    "L1": ("0到3秒：她背对观众坐在码头边，双手握着鱼竿望着海面，海风吹动辫子。"
           "3到7秒：她察觉身后有人，慢慢回过头，越过肩膀看向观众，嘴角一翘，慵懒带笑地轻声说：“偷看多久啦？嗯？”尾音上挑，说完闭上嘴笑。"
           "7到11秒：观众的手从画面右下方伸过来，她单手握竿，另一只手轻轻拉住观众的手，放到自己腰侧的衬衫上。"
           "11到15秒：她往后靠近观众一点，侧过脸看着观众，微笑，停住不动，静静等待。"),
    "L2": ("0到4秒：她顺势往后靠进观众怀里，侧过脸，嘴唇贴近观众耳边，用极轻的气声笑着说：“手这么烫……是在想我吧？”说完闭上嘴笑。"
           "4到7秒：她把鱼竿靠在码头木桩上，慢慢转过身来正面对着观众。"
           "7到11秒：她面对面坐到观众腿上，一只手轻轻捧住观众的脸（手伸向镜头），低声笃定地说：“鱼不钓了。现在，只想钓你。”说完闭上嘴。"
           "11到15秒：她看着观众，嘴角带笑，白衬衫还搭在肩上，停住不动，静静等待。"),
}


LANG = {  # 五语：每种语言整条直接生成（用户 11-11：「对嘴型不如直接出5条不同语言」）；临时译文，正式走 Text 表
    "EN": ("英语", "How long have you been watching? Hm?"),
    "RU": ("俄语", "Давно ты подглядываешь? М?"),
    "DE": ("德语", "Wie lange schaust du schon zu? Hm?"),
    "FR": ("法语", "Ça fait longtemps que tu me regardes ? Hm ?"),
}
ZH_LINES = {"L1": "偷看多久啦？嗯？"}   # 多语替换目前只支持 L1（单句）；L2 起多句，上多语时按句表替换


def main():
    name, first = sys.argv[1], os.path.abspath(sys.argv[2])
    lang = sys.argv[3] if len(sys.argv) > 3 else "ZH"
    t = datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(2)
    beats = BEATS[name]
    if lang != "ZH":
        lname, line = LANG[lang]
        beats = beats.replace("轻声说：“" + ZH_LINES[name] + "”", f"用自然地道的{lname}轻声说：“{line}”")
    p = STYLE + CHAR + beats + TAIL
    tp = {"prompt": p, "reference_images": [first], "model": "seadance25", "ref_types": "首帧图像", "aspect_ratio": "9:16",
          "duration": 15, "resolution": "720p", "skip_prompt_enhance": True}
    d = {"schema_version": 1, "task_id": t, "status": "pending", "type": "general", "user_prompt": f"阿米娜一条成片 {name}（seadance25 只锁首帧 15s）",
         "goal": "阿米娜第2层 一条成片", "params": {"tool": "generate_video", "model": "seadance25", "prompt": p, "tool_params": tp,
         "reference_images": [first], "ref_types": "首帧图像", "aspect_ratio": "9:16", "duration": 15, "output_dir": HERE,
         "output_filename": f"{name}.mp4" if lang == "ZH" else f"{name}_{lang}.mp4", "postprocess": "none",
         "notes": "只调一次 generate_video。提交后立刻写 params._grfal_task_id，绝不重复提交；超时返回 pending_poll。内容拦截如实写 error 原文。"},
         "started_at": None, "finished_at": None, "result": None, "error": None, "retry_count": 0, "created_by": "main-agent"}
    json.dump(d, open(os.path.join(TASKS, t + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log = os.path.join(HERE, "调用记录.json")
    L = json.load(open(log, encoding="utf-8")) if os.path.exists(log) else []
    L.append({"time": t[:15], "task": t, "clip": name if lang == "ZH" else f"{name}_{lang}", "tool": "generate_video seadance25 15s 首帧", "first": os.path.basename(first)})
    json.dump(L, open(log, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(t, len(p))


if __name__ == "__main__":
    main()
