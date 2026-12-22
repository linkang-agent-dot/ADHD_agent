"""Generate V06-only assets through the user's personal Volcengine Ark account.

Hard boundary: this helper imports only C:/ADHD_agent/avatar-replace and never calls
GRFal, x3-media, media-worker, or any company endpoint.
"""
from __future__ import annotations

import argparse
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


PAIN_PROMPT = (
    "生成一条连续的竖屏真人广告镜头。画面人物始终是同一名明确18岁的成年中国女性大学新生，"
    "黑色高马尾，夏日大学操场，人物衣着完整：宽松白色圆领短袖运动T恤和橄榄绿训练裤，"
    "白T里面是一件亮粉色运动打底层。严格延续首帧和尾帧的同一人物、同一服装、同一背景和亮粉色色影位置。"
    "动作按顺序发生：她刚运动停下，先用前臂快速擦一次额头汗水，急促呼吸；随后低头发现湿白T下"
    "亮粉色运动打底层的颜色很显眼，表情从难受变尴尬；最后双手只拉开白T衣摆和两侧，让黏身衣料离开身体，"
    "并抬眼看镜头。相机为轻微手持跟停后小幅推近，不旋转，不换装，不裸露，不新增人物。"
    "白T始终完整覆盖身体；只表达炎热、汗湿、黏身与彩色打底层透色的穿搭困扰。"
    "禁止字幕、标题、Logo、水印、界面文字，禁止口播和生成音频。"
)


AB_PROMPT = (
    "生成一张9:16竖版、写实电商实验台风格的单幅静态画面，不要人物，不要文字，不要标识。"
    "俯拍同一个暖白桌面，左右各放一块形状、尺寸、材质完全相同的平整圆角面料色板，"
    "左边色板为高饱和亮粉色，右边色板为自然暖调粉底肤色。两块色板上同时覆盖同一批次、"
    "同样厚度的半透明纯白棉布，白布边缘整齐并保持完全相同的张力。"
    "结果必须一眼可读：左侧亮粉色隔着白布仍明显透色，右侧粉底肤色隔着白布几乎融入、色差很弱。"
    "画面是单一完整实验构图，不要分镜拼图，不要服装廓形，不要内衣外形，不要人体，不要量尺或数据，"
    "柔和均匀顶光，真实布料纹理，商业产品摄影质感。"
)

VOICE_PROMPTS = {
    "A": (
        "生成一条15秒9:16竖屏真人口播视频，只为取得干净的中文旁白音轨。出镜者是一名明确18岁的成年中国女性大学新生，"
        "穿完整宽松迷彩军训T恤，站在安静的校园树荫下，自然面对镜头，语速利落但字句清楚。"
        "不得出现字幕、标题、贴片、Logo或水印。她必须完整且只说下面这段话，不增删卖点："
        "「军训最难受的，不只是热。汗一出，普通彩色内搭又黏又闷，肩带和边边还全透出来。换成粉底肤，先把色差压下去。」"
    ),
    "B": (
        "生成一条15秒9:16竖屏真人口播视频，只为取得干净的中文旁白音轨。出镜者是一名明确18岁的成年中国女性大学新生，"
        "穿完整宽松迷彩军训T恤，站在安静的校园树荫下，自然面对镜头，语速利落但字句清楚。"
        "不得出现字幕、标题、贴片、Logo或水印。她必须完整且只说下面这段话，不增删卖点："
        "「细肩带，一片式平整边缘，白T上就少几道抢镜的痕。冰丝面料，清爽透气，出汗以后也不容易黏身。"
        "换上以后，正面不透色，背面也少了勒痕凸起。军训白T内搭，选它更省心。」"
    ),
}


def provider() -> VolcProvider:
    cfg = load_config(AVATAR_ROOT / "config.yaml", require_key=True)
    # Personal-account safety assertion: do not silently accept another endpoint.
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
        "endpoint": "personal Volcengine Ark",
        "company_media_api_used": False,
        "prompt": prompt,
        "output": str(output),
        **extra,
    }
    (TASK_ROOT / "input" / f"{kind}_generation.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def generate_pain(p: VolcProvider) -> None:
    start = TASK_ROOT / "keyframes" / "BEFORE_sweaty_colortrace_start_KF06.png"
    end = TASK_ROOT / "keyframes" / "BEFORE_sweaty_colortrace_end_KF06.png"
    out = TASK_ROOT / "clips" / "S01_pain_sweaty_colortrace_SE_KF06.mp4"
    task_meta: dict = {}
    body_builder = p._data_url
    content = [
        {"type": "text", "text": PAIN_PROMPT},
        {"type": "image_url", "image_url": {"url": body_builder(start)}, "role": "first_frame"},
        {"type": "image_url", "image_url": {"url": body_builder(end)}, "role": "last_frame"},
    ]
    body = {
        "model": p.cfg.video_model,
        "content": content,
        "resolution": "720p",
        "ratio": "adaptive",
        "generate_audio": False,
        "watermark": False,
    }
    p._submit_and_poll(body, out, meta_out=task_meta)
    write_meta("S01_pain", PAIN_PROMPT, out, task_meta)
    print(f"VIDEO_DONE {out}")


def generate_ab(p: VolcProvider) -> None:
    out = TASK_ROOT / "keyframes" / "S02_color_AB_KF06.png"
    p.generate_image(AB_PROMPT, out, size="1440x2560")
    write_meta("S02_color_AB", AB_PROMPT, out, {})
    print(f"IMAGE_DONE {out}")


def generate_voice(p: VolcProvider) -> None:
    for part, prompt in VOICE_PROMPTS.items():
        out = TASK_ROOT / "clips" / f"VO_{part}_seedance_personal.mp4"
        task_meta: dict = {}
        body = {
            "model": p.cfg.video_model,
            "content": [{"type": "text", "text": prompt}],
            "resolution": "720p",
            "ratio": "9:16",
            "duration": 15,
            "generate_audio": True,
            "watermark": False,
        }
        p._submit_and_poll(body, out, meta_out=task_meta)
        write_meta(f"VOICE_{part}", prompt, out, task_meta)
        print(f"VOICE_DONE {part} {out}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("pain", "ab", "voice", "all"))
    args = parser.parse_args()
    p = provider()
    if args.mode in ("ab", "all"):
        generate_ab(p)
    if args.mode in ("pain", "all"):
        generate_pain(p)
    if args.mode in ("voice", "all"):
        generate_voice(p)


if __name__ == "__main__":
    main()
