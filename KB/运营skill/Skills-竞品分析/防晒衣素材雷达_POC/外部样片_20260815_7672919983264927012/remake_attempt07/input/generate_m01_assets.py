"""Generate V07 M01 assets through the user's personal Volcengine Ark account.

Hard boundary: only https://ark.cn-beijing.volces.com/api/v3 is accepted.
Never calls GRFal, x3-media, media-worker, Morphix, or company endpoints.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime
from pathlib import Path


TASK_ROOT = Path(__file__).resolve().parents[1]
AVATAR_ROOT = Path(r"C:\ADHD_agent\avatar-replace")
sys.path.insert(0, str(AVATAR_ROOT))

for line in (AVATAR_ROOT / ".env").read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())

from core.config import load_config  # noqa: E402
from core.providers.volc import VolcProvider  # noqa: E402


BEFORE_PROMPT = (
    "在输入照片基础上做一次局部写实服装编辑，严格保留9:16竖版尺寸、同一操场、同一机位、同一人物身体姿势、"
    "同一宽松纯白圆领短袖T恤和橄榄绿训练裤。人物设定为明确18岁的成年中国女性大学新生。"
    "画面用于军训白T穿搭对比的普通款痛点。白T必须保持完整、不透明、宽松，领口、袖口、下摆内都不能露出任何内搭本体。"
    "只改变白色布料自身的明暗和轻微起伏：肩部到上胸位置出现两道低对比、灰白色、柔边的细长布面压痕，"
    "胸下位置出现一道低对比、灰白色、柔边的连续布面压痕，让人理解为普通内搭隔着衣服留下了边缘。"
    "所有痕迹都必须与白T同为白色，只能靠布面阴影读出；不得出现粉色、彩色或任何实体线条。"
    "痕迹属于白T布料本身的轻微勒痕，不是裸露，不是皮肤或身体轮廓；严禁生成杯型凸起、乳房轮廓、乳沟、"
    "透明湿T、领口露肩带、背心或任何外露内衣；严禁贴花、滚边、包边、缝线、外置肩带、装饰条，"
    "严禁改变领口、袖口和衣摆，衣摆必须保持原图纯白且无任何横线。白T其余区域仍然自然平整。"
    "不要文字、字幕、Logo、水印，不新增人物，不改变手臂、手指或背景。"
)

AFTER_BACK_PROMPT = (
    "在输入照片基础上只编辑白色T恤布料，严格保留原始9:16竖版尺寸、同一18岁成年中国女性大学新生、"
    "同一背面姿势、黑色高马尾、手臂位置、校园操场、树叶、阳光、建筑和全部构图。"
    "把白T背面处理成真正无痕效果：从肩胛到后腰的布面自然、宽松、平整直落，彻底消除任何肩带线、"
    "下围横线、杯缘、内搭色影、局部凸起和可反推的内搭体积。白T仍是正常不透明棉质短袖，保留自然衣褶，"
    "但不能像紧身衣贴住身体。严禁改变人物体型、发型、T恤领口、袖口、衣摆、颜色、背景或光线；"
    "严禁新增图案、缝线、装饰边、文字、Logo或水印。只做内搭痕迹消除，其余像素观感尽量与原图一致。"
)

SS_PROMPTS = {
    "BEFORE": (
        "同一名明确18岁的成年中国女性大学新生站在夏日大学操场，穿完整宽松白色圆领短袖T恤和橄榄绿训练裤。"
        "严格锁定输入图构图与白T表面三类普通款痕迹：肩带浅压线、连续下围边缘压线、轻微低饱和粉色色影；"
        "内搭本体始终完全藏在白T内。人物只做自然呼吸和非常轻微低头查看衣服，衣料仅有毫米级自然摆动。"
        "禁止抬臂、转身、跑跳、拉扯领口，禁止新增或减弱痕迹，禁止生成身体凸起。镜头固定，禁止模型内推拉摇移，"
        "不要文字、字幕、Logo、水印，不生成音频。"
    ),
    "AFTER": (
        "同一名明确18岁的成年中国女性大学新生站在夏日大学操场，穿完整宽松白色圆领短袖T恤和橄榄绿训练裤。"
        "严格锁定输入图的无痕结果：白T全程平板直落，没有肩带线、下围线、彩色色影、局部凸起或可反推的内搭体积。"
        "人物只做自然呼吸和极轻微放松站姿，衣料仅有毫米级自然摆动。禁止抬臂、转身、跑跳或拉扯衣服，"
        "禁止在中段重新生成任何内衣痕迹或身体轮廓。镜头固定，禁止模型内推拉摇移，不要文字、字幕、Logo、水印，"
        "不生成音频。"
    ),
}


def provider() -> VolcProvider:
    cfg = load_config(AVATAR_ROOT / "config.yaml", require_key=True)
    expected = "https://ark.cn-beijing.volces.com/api/v3"
    if cfg.ark.base_url.rstrip("/") != expected:
        raise RuntimeError(f"Unexpected endpoint: {cfg.ark.base_url}")
    cfg.ark.generate_audio = False
    cfg.ark.watermark = False
    return VolcProvider(cfg.ark)


def write_meta(kind: str, prompt: str, output: Path, extra: dict) -> None:
    meta = {
        "kind": kind,
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "endpoint": "https://ark.cn-beijing.volces.com/api/v3",
        "account_scope": "personal",
        "company_media_api_used": False,
        "prompt": prompt,
        "output": str(output),
        **extra,
    }
    (TASK_ROOT / "input" / f"{kind}_generation.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def generate_before(p: VolcProvider) -> Path:
    source = TASK_ROOT / "keyframes" / "KF02_AFTER_whiteT_zero_trace_APPROVED.png"
    out = TASK_ROOT / "keyframes" / "KF01_BEFORE_whiteT_visible_trace_v2.png"
    p.edit_image(BEFORE_PROMPT, source, out)
    write_meta("KF01_BEFORE", BEFORE_PROMPT, out, {"source": str(source)})
    print(f"IMAGE_DONE {out}")
    return out


def generate_after_back(p: VolcProvider) -> Path:
    source = TASK_ROOT / "keyframes" / "KF01_BACK_BEFORE_visible_trace_USER.png"
    out = TASK_ROOT / "keyframes" / "KF02_BACK_AFTER_zero_trace.png"
    p.edit_image(AFTER_BACK_PROMPT, source, out)
    write_meta("KF02_BACK_AFTER", AFTER_BACK_PROMPT, out, {"source": str(source)})
    print(f"IMAGE_DONE {out}")
    return out


def generate_ss(p: VolcProvider, name: str) -> None:
    if name == "BEFORE":
        frame = TASK_ROOT / "keyframes" / "KF01_BACK_BEFORE_visible_trace_USER.png"
    else:
        frame = TASK_ROOT / "keyframes" / "KF02_BACK_AFTER_zero_trace.png"
    out = TASK_ROOT / "clips" / f"M01_{name}_SS.mp4"
    meta: dict = {}
    content = [
        {"type": "text", "text": SS_PROMPTS[name]},
        {"type": "image_url", "image_url": {"url": p._data_url(frame)}, "role": "first_frame"},
        {"type": "image_url", "image_url": {"url": p._data_url(frame)}, "role": "last_frame"},
    ]
    body = {
        "model": p.cfg.video_model,
        "content": content,
        "resolution": "720p",
        "ratio": "adaptive",
        "generate_audio": False,
        "watermark": False,
    }
    p._submit_and_poll(body, out, meta_out=meta)
    write_meta(f"M01_{name}_SS", SS_PROMPTS[name], out, {"frame": str(frame), **meta})
    print(f"VIDEO_DONE {out}")


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("keyframe", "after_back_keyframe", "before_video", "after_video", "videos"))
    args = parser.parse_args()
    p = provider()
    if args.mode == "keyframe":
        generate_before(p)
    elif args.mode == "after_back_keyframe":
        generate_after_back(p)
    elif args.mode == "before_video":
        generate_ss(p, "BEFORE")
    elif args.mode == "after_video":
        generate_ss(p, "AFTER")
    elif args.mode == "videos":
        generate_ss(p, "BEFORE")
        generate_ss(p, "AFTER")


if __name__ == "__main__":
    main()
