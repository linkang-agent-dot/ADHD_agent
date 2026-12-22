import json
import os
import sys
import subprocess
import concurrent.futures
from pathlib import Path

os.environ.pop("GRFAL_COOKIE", None)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CALL_GRFAL = r"C:\Users\linkang\.agents\skills\grfal-api\scripts\call_grfal.py"
A_DIR = Path(r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_圣诞皮肤规划_20261125\区分度改稿_20261126\gpt优化_sbs_20261126\_补齐与进包_20261130\A_俱乐部")
WORK = Path(r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_圣诞皮肤规划_20261125\区分度改稿_20261126\gpt优化_sbs_20261126\_补齐与进包_20261130\A_俱乐部_17支重修")
WORK.mkdir(parents=True, exist_ok=True)
(WORK / "raw").mkdir(exist_ok=True)

# 17 failed club videos from A_俱乐部/manifest.json
TARGETS = [
    # 12 copied old videos
    ("101707", "idle"),
    ("101707", "greet"),
    ("101709", "idle"),
    ("101709", "greet"),
    ("104007", "idle"),
    ("104007", "greet"),
    ("104007", "touch_head_high"),
    ("104007", "touch_body_high"),
    ("104008", "idle"),
    ("104008", "greet"),
    ("104009", "idle"),
    ("104009", "greet"),
    # 5 new 104009 videos (SSIM 0.935~0.939)
    ("104009", "reject"),
    ("104009", "touch_head_low"),
    ("104009", "touch_hand_low"),
    ("104009", "touch_hand_high"),
    ("104009", "touch_body_high"),
]

HERO = {
    "101707": "1017", "101709": "1017",
    "104007": "1040", "104008": "1040", "104009": "1040",
}

_SEM = "成年女骑士，粉色长卷发向身后右侧大幅飘散、额前细冠饰"
_ELY = "成年冰雪女神，银白色及地长发向身后右侧飘散、头后垂着长长的透明薄纱头纱"

DESC = {
    "101707": _SEM + "；银色鳞片肩甲与银色长护臂；深海军蓝胸衣配银色荆棘纹饰；深蓝外层、绯红内衬的多层荷叶边长裙，双腿高开衩；银色鳞甲过膝高跟长靴；左手叉腰，右手自然垂在身侧",
    "101709": _SEM + "；黑色与金色鳞片肩甲和护臂；黑色胸衣配金色纹饰；黑色多层荷叶边长裙配紫色内衬与金色滚边，双腿高开衩；黑金鳞甲过膝高跟长靴；一只手叉腰，另一只手自然垂在身侧",
    "104007": _ELY + "；银色冰晶王冠；右手托举一颗冰蓝色发光的星纹晶球在肩旁，左手叉腰；金色镂空肩饰与金色纱质长袖；白金与深红胸衣；深红色高开衩内裙外罩冰蓝色水晶质感多层裙摆，裙摆有金色描边；金色细高跟鞋",
    "104008": _ELY + "（黑色透纱）；紫晶黑金王冠；右手托举一颗紫色发光的星纹晶球在肩旁，左手叉腰；黑金胸衣与黑色纱质长袖；黑色高开衩内裙外罩紫色星光水晶质感多层裙摆，金色描边；金色细高跟鞋",
    "104009": _ELY + "（金色透纱）；金色王冠；右手托举一颗金色发光的星纹晶球在肩旁，左手叉腰；白金与深翡翠绿胸衣；深翡翠绿高开衩内裙外罩金色透纱多层裙摆，金色描边；金色细高跟鞋",
}

FREE = {"1017": "自然垂在身侧的右手", "1040": "叉在腰间的左手"}
KEEP = {
    "1017": "叉腰的手若离开腰部最后必须回到原位",
    "1040": "右手托举的晶球始终完整地托在掌上，不变形、不脱手、不换手",
}
INTACT = {
    "1017": "全身、长发、冠饰、肩甲、护臂、长裙和长靴",
    "1040": "全身、王冠、头纱、长发、晶球、长裙和高跟鞋",
}

ACTIONS = {
    "greet": (
        "0~0.6秒原姿势完全静停；0.6~1.6秒看向观众露出灿烂微笑，上身优雅欠身约10度、头微微点下；"
        "1.6~3.0秒{free}抬到肩高向观众明显挥手两次，手腕左右摆动幅度清晰可见；"
        "3.0~4.2秒缓慢收回手、上身回正；4.2~5.0秒完全回到首帧站姿一动不动静停。"
    ),
    "reject": (
        "0~0.6秒原姿势完全静停；0.6~1.8秒带着礼貌的歉意微笑，把{free}抬到胸前、掌心朝外轻轻左右摆动两次表示不用了，同时头明显向一侧摇动约10度；"
        "1.8~3.0秒上身微微后仰约5度、眉头轻蹙、保持礼貌微笑看着观众；"
        "3.0~4.2秒手缓慢放回原位，头和上身回正；4.2~5.0秒完全回到首帧姿势一动不动静停。"
    ),
    "touch_head_low": (
        "0~0.6秒原姿势完全静停；0.6~2.2秒角色本人头部明显向侧后方偏开约10度、双肩一缩，眉毛轻蹙露出略带戒备的礼貌表情，"
        "{free}抬到肩旁做出轻挡的手势；2.2~4.0秒手放下、头回正、表情恢复；4.0~5.0秒完全回到首帧姿势一动不动静停。画面里只有角色一个人。"
    ),
    "touch_head_high": (
        "0~0.6秒原姿势完全静停；0.6~2.4秒角色本人头部主动向一侧歪约12度迎向观众，眼睛保持睁开、笑意明显，露出甜美开心的笑容，"
        "双肩轻轻放松耸动一下；2.4~4.1秒头缓慢回正；4.1~5.0秒完全回到首帧姿势一动不动静停。画面里只有角色一个人。"
    ),
    "touch_hand_low": (
        "0~0.6秒原姿势完全静停；0.6~2.2秒{free}向后缩回约15厘米、手指收拢，身体微微侧转约8度，看向观众露出惊讶又矜持的表情；"
        "2.2~4.0秒手慢慢回到原位、身体回正；4.0~5.0秒完全回到首帧姿势一动不动静停。画面里只有角色一个人。"
    ),
    "touch_hand_high": (
        "0~0.6秒原姿势完全静停；0.6~2.4秒{free}向观众方向明显伸出约20厘米、掌心朝上像要牵手，同时温柔微笑并点头一次；"
        "2.4~4.1秒手缓慢收回原位；4.1~5.0秒完全回到首帧姿势一动不动静停。画面里只有角色一个人。"
    ),
    "touch_body_high": (
        "0~0.6秒原姿势完全静停；0.6~2.4秒双肩愉快地耸起再放下，上身向观众方向轻轻前倾约8度、头微倾，露出害羞又开心的笑容，{free}轻掩在胸前；"
        "2.4~4.1秒手放回原位、上身回正；4.1~5.0秒完全回到首帧姿势一动不动静停。画面里只有角色一个人。"
    ),
}


def build_prompt(sid, act):
    h = HERO[sid]
    free, keep, intact = FREE[h], KEEP[h], INTACT[h]
    veil_lock = (
        "金色透纱头纱和金色外裙摆全程保持质感稳定不闪烁，动作结束前完全落回首帧相同的褶皱、形状和光影位置，不能停留在飘起状态。"
        if sid == "104009"
        else ""
    )
    if act == "idle":
        return (
            f"5秒固定机位的单人插画动态肖像。画面中的成年角色与首帧完全一致：{DESC[sid]}。"
            "把人物的脸部当作一张完全静止的照片：整张脸、两只睁开的眼睛、闭合的嘴唇、眉毛、视线、表情从第一帧到最后一帧完全保持不变。"
            "脸部不要进行任何动画；不眨眼、不闭眼、不动嘴、不说话、不点头。"
            "仅最末端的几缕头发与裙摆最外边缘极其轻缓地微摆一次后迅速回稳，身体、肩膀、双臂、双手、双脚和服装主体原地完全静止；"
            f"{keep}。{veil_lock}"
            "镜头固定，人物全身比例、站位和双脚脚底位置全程纹丝不动，不踮脚不挪脚不上下起伏。"
            f"{intact}始终完整在画内。保留首帧插画画风、面容、服装、材质、全部道具和光照。"
            "均匀纯灰#555555背景，无地面、阴影、场景、粒子、文字或水印。"
            "开头0.6秒与结尾0.8秒完全静止定格，与首帧和尾帧像素级一致，便于无缝循环。"
            "Only subtle hair tips and outer skirt edge move gently once; face, eyes, lips, torso, hands, feet and props stay completely still. No blink, no speech, no camera motion."
        )
    else:
        return (
            f"5秒单一成年游戏角色俱乐部互动短动作。完全忠于首帧已确认的角色外貌与造型：{DESC[sid]}。"
            f"{ACTIONS[act].format(free=free)}{keep}。动作幅度清楚可见，但双脚完全粘地不动。"
            "画面中绝对不出现任何其他人的手、手臂或身体，只有角色本人。"
            "全身高度和双脚脚底位置全程不升不降，不踮脚、不跳、不下蹲、不走步、不换重心。"
            f"{veil_lock}"
            "全程睁眼看镜头，不允许长闭眼，不说话。镜头完全固定，人物身体大小和中心位置全程固定。"
            f"{intact}始终完整在画内。只做上面描述的一次动作，不增加任何人、手、道具，不变装不变色，不更改脸、发型、王冠饰品、服装配色、金属纹样或道具形状。"
            "保持原立绘的插画风格、光照与色调。背景均匀纯灰#555555，无地面、阴影、粒子、场景、文字、字幕、UI、水印。"
            "首尾完全同一姿势，开头0.6秒和结尾0.8秒完全静止定格，连裙摆、头纱和发梢都精准回到首帧原位，便于无缝循环。"
            "ABSOLUTELY NO text or letters. No camera motion, zoom, crop, walking, extra limb or extra prop."
        )


def submit_one(item):
    sid, act = item
    key = f"{sid}_{act}"
    ref = (A_DIR / "references" / f"{sid}_idle_anchor.png").as_posix()
    assert Path(ref).exists(), f"Missing anchor: {ref}"
    prompt = build_prompt(sid, act)
    params = {
        "prompt": prompt,
        "model": "seadance25",
        "ref_types": "首帧图像,尾帧图像",
        "aspect_ratio": "3:4",
        "duration": 5,
        "resolution": "720p",
        "skip_prompt_enhance": True,
    }
    cmd = [
        sys.executable, CALL_GRFAL,
        "--tool", "generate_video",
        "--params", json.dumps(params, ensure_ascii=False),
        "--file", f"reference_images={ref}",
        "--file", f"reference_images={ref}",
    ]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        d = json.loads(p.stdout)
    except Exception:
        d = {"success": False, "raw": p.stdout[:300], "stderr": p.stderr[:300], "rc": p.returncode}
    d["skin"] = sid
    d["action"] = act
    d["anchor"] = ref
    d["prompt"] = prompt
    return key, d


def main():
    tasks_path = WORK / "raw_tasks_r1.json"
    existing = json.loads(tasks_path.read_text(encoding="utf-8")) if tasks_path.exists() else {}
    todo = [(s, a) for s, a in TARGETS if not (existing.get(f"{s}_{a}", {}).get("success") and existing.get(f"{s}_{a}", {}).get("task_id"))]
    print(f"Total targets: {len(TARGETS)}, to submit: {len(todo)}", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(submit_one, t) for t in todo]
        for fut in concurrent.futures.as_completed(futs):
            k, d = fut.result()
            existing[k] = d
            print(f"  SUBMIT {k}: success={d.get('success')} tid={d.get('task_id')} err={d.get('error')}", flush=True)
            tasks_path.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
    ok = sum(1 for v in existing.values() if v.get("success") and v.get("task_id"))
    print(f"DONE: {ok}/{len(TARGETS)} submitted -> {tasks_path}", flush=True)


if __name__ == "__main__":
    main()
