import argparse
import json
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw


WIDTH = 1080
HEIGHT = 1920
FPS = 24.0
SBS_WIDTH = 1216
SBS_HEIGHT = 1080
HALF_WIDTH = SBS_WIDTH // 2
ROI_Y = 1344
CORE_ALPHA = 192
REMOVE_ALPHA_MAX = 159
EDGE_MARGIN = 3
FOOT_AXIS_X_MIN = 490
FOOT_AXIS_X_MAX = 580
FOOT_DETAIL_ALPHA = 160
FOOT_DETAIL_SATURATION = 42
FOOT_REFLECTION_SATURATION_MAX = 44
FOOT_REFLECTION_LUMA_MIN = 25
FOOT_REFLECTION_LUMA_MAX = 120
ACCEPTANCE_TIMES = [0.0, 0.2, 2.0, 5.0, 9.5]


def exact_read(stream, size):
    chunks = []
    remaining = size
    while remaining:
        chunk = stream.read(remaining)
        if not chunk:
            break
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def alpha_cleanup(frame):
    before = frame.copy()
    alpha = frame[:, :, 3]
    core = alpha >= CORE_ALPHA
    rows = np.arange(HEIGHT, dtype=np.int32)[:, None]
    bottom = np.where(core, rows, -1).max(axis=0)

    # Fill any rare core-less columns from the nearest valid column. The mask is
    # still restricted to the lower 30% and low/medium alpha pixels.
    valid = np.flatnonzero(bottom >= 0)
    if valid.size:
        missing = np.flatnonzero(bottom < 0)
        if missing.size:
            bottom[missing] = np.interp(missing, valid, bottom[valid]).astype(np.int32)

    yy = np.arange(HEIGHT, dtype=np.int32)[:, None]
    below_opaque_contour = yy > (bottom[None, :] + EDGE_MARGIN)
    floor_spill_mask = (
        (yy >= ROI_Y)
        & below_opaque_contour
        & (alpha > 0)
        & (alpha <= REMOVE_ALPHA_MAX)
    )

    # The remove-background pass can encode the shoe reflection with high alpha,
    # so the contour rule alone cannot remove it. Preserve the last textured /
    # bright / truly dark shoe pixel in each central foot-axis column, then clear
    # only the muted brown-gray continuation below that shoe tip.
    rgb = frame[:, :, :3]
    saturation = rgb.max(axis=2).astype(np.int16) - rgb.min(axis=2).astype(np.int16)
    luma = rgb.astype(np.float32).mean(axis=2)
    detail = (
        (alpha >= FOOT_DETAIL_ALPHA)
        & (yy >= ROI_Y)
        & (
            (saturation >= FOOT_DETAIL_SATURATION)
            | (luma >= FOOT_REFLECTION_LUMA_MAX)
            | (luma < FOOT_REFLECTION_LUMA_MIN)
        )
    )
    detail_bottom = np.where(detail, yy, -1).max(axis=0)
    xx = np.arange(WIDTH, dtype=np.int32)[None, :]
    foot_reflection_mask = (
        (xx >= FOOT_AXIS_X_MIN)
        & (xx <= FOOT_AXIS_X_MAX)
        & (yy > (detail_bottom[None, :] + EDGE_MARGIN))
        & (detail_bottom[None, :] >= 0)
        & (alpha > 0)
        & (saturation <= FOOT_REFLECTION_SATURATION_MAX)
        & (luma >= FOOT_REFLECTION_LUMA_MIN)
        & (luma <= FOOT_REFLECTION_LUMA_MAX)
    )
    mask = floor_spill_mask | foot_reflection_mask

    frame[mask, 3] = 0

    outside = ~mask
    rgb_outside_diff = int(np.max(np.abs(frame[:, :, :3][outside].astype(np.int16) - before[:, :, :3][outside].astype(np.int16))))
    alpha_outside_diff = int(np.max(np.abs(frame[:, :, 3][outside].astype(np.int16) - before[:, :, 3][outside].astype(np.int16))))
    upper_body_touched = int(np.count_nonzero(mask[:ROI_Y]))
    return frame, mask, {
        "changed_pixels": int(np.count_nonzero(mask)),
        "floor_spill_pixels": int(np.count_nonzero(floor_spill_mask)),
        "foot_reflection_pixels": int(np.count_nonzero(foot_reflection_mask)),
        "bbox": mask_bbox(mask),
        "rgb_byte_diff_outside_mask": rgb_outside_diff,
        "alpha_byte_diff_outside_mask": alpha_outside_diff,
        "mask_pixels_above_roi": upper_body_touched,
    }


def mask_bbox(mask):
    ys, xs = np.where(mask)
    if not len(xs):
        return None
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


def composite(rgba, background):
    rgb = rgba[:, :, :3].astype(np.float32)
    alpha = rgba[:, :, 3:4].astype(np.float32) / 255.0
    bg = np.empty_like(rgb)
    bg[:, :] = np.array(background, dtype=np.float32)
    return np.clip(rgb * alpha + bg * (1.0 - alpha), 0, 255).astype(np.uint8)


def sbs_frame(rgba):
    rgb = rgba[:, :, :3].astype(np.float32)
    alpha = rgba[:, :, 3].astype(np.float32) / 255.0
    premult = np.clip(rgb * alpha[:, :, None], 0, 255).astype(np.uint8)
    left = cv2.resize(premult, (HALF_WIDTH, SBS_HEIGHT), interpolation=cv2.INTER_LANCZOS4)
    alpha_half = cv2.resize(rgba[:, :, 3], (HALF_WIDTH, SBS_HEIGHT), interpolation=cv2.INTER_LANCZOS4)
    right = cv2.cvtColor(alpha_half, cv2.COLOR_GRAY2RGB)
    return np.hstack([left, right])


def diagnostic_images(out_dir, label, before, after, mask, stats):
    mask_rgba = before.copy()
    overlay = mask_rgba[:, :, :3].copy()
    overlay[mask] = (255, 32, 32)
    mask_vis = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    mask_vis[:, :, :] = before[:, :, :3]
    mask_vis = cv2.addWeighted(mask_vis, 0.38, overlay, 0.62, 0)
    mask_vis[~mask] = (mask_vis[~mask] * 0.28).astype(np.uint8)
    Image.fromarray(mask_vis).save(out_dir / f"cleanup_mask_{label}.png")

    bg = (143, 107, 56)
    before_comp = composite(before, bg)
    after_comp = composite(after, bg)
    compare = np.hstack([before_comp, after_comp, mask_vis])
    canvas = Image.fromarray(compare)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 0, compare.shape[1], 46), fill=(0, 0, 0))
    draw.text((18, 14), "BEFORE", fill=(255, 255, 255))
    draw.text((WIDTH + 18, 14), "AFTER", fill=(255, 255, 255))
    draw.text((WIDTH * 2 + 18, 14), f"MASK  pixels={stats['changed_pixels']}  bbox={stats['bbox']}", fill=(255, 255, 255))
    canvas.save(out_dir / f"before_after_mask_{label}.png")

    triptych = np.hstack([
        composite(after, (0, 0, 0)),
        composite(after, (255, 255, 255)),
        composite(after, bg),
    ])
    Image.fromarray(triptych).save(out_dir / f"after_triptych_{label}.png")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--transparent-output", required=True)
    parser.add_argument("--sbs-output", required=True)
    parser.add_argument("--validation-dir", required=True)
    args = parser.parse_args()

    input_path = Path(args.input)
    transparent_output = Path(args.transparent_output)
    sbs_output = Path(args.sbs_output)
    validation_dir = Path(args.validation_dir)
    validation_dir.mkdir(parents=True, exist_ok=True)
    transparent_output.parent.mkdir(parents=True, exist_ok=True)
    sbs_output.parent.mkdir(parents=True, exist_ok=True)

    decode_cmd = [
        "ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", str(input_path),
        "-map", "0:v:0", "-an", "-f", "rawvideo", "-pix_fmt", "rgba", "pipe:1",
    ]
    alpha_encode_cmd = [
        "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
        "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "pipe:0", "-an",
        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-crf", "18", "-b:v", "0",
        "-deadline", "good", "-cpu-used", "2", "-row-mt", "1", "-auto-alt-ref", "0",
        "-metadata:s:v:0", "alpha_mode=1", str(transparent_output),
    ]
    sbs_encode_cmd = [
        "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{SBS_WIDTH}x{SBS_HEIGHT}", "-r", str(FPS), "-i", "pipe:0", "-an",
        "-vf", "fps=30", "-c:v", "libx264", "-preset", "slow", "-crf", "18",
        "-pix_fmt", "yuv420p", "-aspect", "152:135", "-movflags", "+faststart", str(sbs_output),
    ]

    decoder = subprocess.Popen(decode_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    alpha_encoder = subprocess.Popen(alpha_encode_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    sbs_encoder = subprocess.Popen(sbs_encode_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    frame_bytes = WIDTH * HEIGHT * 4
    acceptance_indices = {int(round(t * FPS)): f"t{i:02d}_{t:.1f}s" for i, t in enumerate(ACCEPTANCE_TIMES)}
    acceptance_stats = {}
    total_changed = 0
    frames_changed = 0
    frame_index = 0
    max_rgb_outside_diff = 0
    max_alpha_outside_diff = 0
    upper_body_touched = 0

    try:
        while True:
            raw = exact_read(decoder.stdout, frame_bytes)
            if not raw:
                break
            if len(raw) != frame_bytes:
                raise RuntimeError(f"short RGBA frame {frame_index}: {len(raw)} / {frame_bytes}")
            before = np.frombuffer(raw, dtype=np.uint8).reshape((HEIGHT, WIDTH, 4)).copy()
            after, mask, stats = alpha_cleanup(before.copy())
            alpha_encoder.stdin.write(after.tobytes())
            sbs_encoder.stdin.write(sbs_frame(after).tobytes())

            changed = stats["changed_pixels"]
            total_changed += changed
            frames_changed += int(changed > 0)
            max_rgb_outside_diff = max(max_rgb_outside_diff, stats["rgb_byte_diff_outside_mask"])
            max_alpha_outside_diff = max(max_alpha_outside_diff, stats["alpha_byte_diff_outside_mask"])
            upper_body_touched += stats["mask_pixels_above_roi"]

            if frame_index in acceptance_indices:
                label = acceptance_indices[frame_index]
                diagnostic_images(validation_dir, label, before, after, mask, stats)
                acceptance_stats[label] = {"frame_index": frame_index, **stats}
            frame_index += 1
    finally:
        if decoder.stdout:
            decoder.stdout.close()
        if alpha_encoder.stdin:
            alpha_encoder.stdin.close()
        if sbs_encoder.stdin:
            sbs_encoder.stdin.close()

    decoder_stderr = decoder.stderr.read().decode("utf-8", errors="replace")
    alpha_stderr = alpha_encoder.stderr.read().decode("utf-8", errors="replace")
    sbs_stderr = sbs_encoder.stderr.read().decode("utf-8", errors="replace")
    decoder_rc = decoder.wait()
    alpha_rc = alpha_encoder.wait()
    sbs_rc = sbs_encoder.wait()
    if decoder_rc or alpha_rc or sbs_rc:
        raise RuntimeError(json.dumps({
            "decoder_rc": decoder_rc,
            "alpha_encoder_rc": alpha_rc,
            "sbs_encoder_rc": sbs_rc,
            "decoder_stderr": decoder_stderr[-2000:],
            "alpha_stderr": alpha_stderr[-2000:],
            "sbs_stderr": sbs_stderr[-2000:],
        }, ensure_ascii=False))

    report = {
        "source": str(input_path),
        "transparent_output": str(transparent_output),
        "sbs_output": str(sbs_output),
        "algorithm": {
            "roi_y_min": ROI_Y,
            "core_alpha_min": CORE_ALPHA,
            "remove_alpha_max": REMOVE_ALPHA_MAX,
            "edge_margin_px": EDGE_MARGIN,
            "foot_axis_x": [FOOT_AXIS_X_MIN, FOOT_AXIS_X_MAX],
            "rule": "Remove lower-ROI alpha spill below the opaque skirt contour plus only the muted low-saturation continuation below each central shoe-tip detail boundary; RGB bytes are never edited.",
        },
        "frames_decoded": frame_index,
        "frames_changed": frames_changed,
        "total_changed_pixels": total_changed,
        "proof": {
            "max_rgb_byte_diff_outside_mask": max_rgb_outside_diff,
            "max_alpha_byte_diff_outside_mask": max_alpha_outside_diff,
            "mask_pixels_above_roi": upper_body_touched,
        },
        "acceptance_frames": acceptance_stats,
    }
    (validation_dir / "cleanup_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
