import argparse
import json
import subprocess
from pathlib import Path

import cv2
import numpy as np


def label_cell(image, label):
    out = image.copy()
    cv2.rectangle(out, (0, 0), (out.shape[1], 34), (0, 0, 0), -1)
    cv2.putText(out, label, (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 255), 1, cv2.LINE_AA)
    return out


def resize_cell(image, size=(304, 540)):
    return cv2.resize(image, size, interpolation=cv2.INTER_AREA)


def write_png(path, image):
    ok, encoded = cv2.imencode('.png', image)
    if not ok:
        raise RuntimeError(f'cannot encode QA image: {path}')
    encoded.tofile(str(path))


def make_water_mask(color, alpha, frame_index):
    height, width = alpha.shape
    b, g, r = cv2.split(color.astype(np.float32))
    hsv = cv2.cvtColor(color, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)

    blue_hue = (h >= 84) & (h <= 136)
    saturated = s >= 72
    visible = v >= 42
    blue_dominant = (b >= r * 1.12 + 10.0) & (b >= g * 1.015 + 3.0)

    yy, xx = np.mgrid[0:height, 0:width]
    cup_and_hand = (xx <= 280) & (yy >= 90) & (yy <= 365)
    thin_hand_ribbon = (xx <= 330) & (yy >= 105) & (yy <= 500) & (alpha < 224)
    waist_ribbon = (xx >= 420) & (yy >= 365) & (yy <= 735) & (alpha < 224)
    safe_space = cup_and_hand | thin_hand_ribbon | waist_ribbon

    raw = blue_hue & saturated & visible & blue_dominant & safe_space
    if frame_index < 52:
        raw[:] = False
    confidence = np.clip((b - np.maximum(r + 8.0, g * 0.86 + 5.0)) / 74.0, 0.0, 1.0)
    confidence *= np.clip((s.astype(np.float32) - 58.0) / 150.0, 0.0, 1.0)
    confidence *= raw.astype(np.float32)

    binary = (confidence >= 0.10).astype(np.uint8)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(binary, 8)
    keep = np.zeros_like(binary)
    for index in range(1, count):
        area = int(stats[index, cv2.CC_STAT_AREA])
        if 2 <= area <= 9000:
            keep[labels == index] = 1

    base = np.clip(confidence * keep * 255.0, 0, 255).astype(np.uint8)
    base = cv2.dilate(base, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), iterations=1)
    soft = cv2.GaussianBlur(base, (0, 0), 1.25)
    soft[soft < 3] = 0
    return soft


def regrade_frame(frame, frame_index):
    color = frame[:, :608].copy()
    alpha_bgr = frame[:, 608:].copy()
    alpha = cv2.cvtColor(alpha_bgr, cv2.COLOR_BGR2GRAY)
    mask = make_water_mask(color, alpha, frame_index)
    weight = mask.astype(np.float32) / 255.0

    source = color.astype(np.float32)
    b, g, r = cv2.split(source)
    brightness = np.max(source, axis=2) / 255.0
    highlight = np.clip((brightness - 0.62) / 0.34, 0.0, 1.0)
    target_b = np.clip(np.maximum(b * 1.10 + 8.0, 92.0), 0, 255)
    target_g = np.clip(g * (0.60 + 0.20 * highlight), 0, 255)
    target_r = np.clip(r * (0.42 + 0.18 * highlight), 0, 255)
    target = cv2.merge([target_b, target_g, target_r])
    graded = np.clip(source * (1.0 - weight[..., None]) + target * weight[..., None], 0, 255).astype(np.uint8)

    alpha_floor = np.where(mask > 0, 26.0 + mask.astype(np.float32) * 0.82, 0.0)
    alpha_floor = np.clip(alpha_floor, 0, 235).astype(np.uint8)
    new_alpha = np.maximum(alpha, alpha_floor)
    alpha_out = cv2.cvtColor(new_alpha, cv2.COLOR_GRAY2BGR)
    combined = np.hstack([graded, alpha_out])
    return combined, color, graded, alpha, new_alpha, mask


def composite(color, alpha, background):
    a = alpha.astype(np.float32)[..., None] / 255.0
    return np.clip(color.astype(np.float32) * a + background.astype(np.float32) * (1.0 - a), 0, 255).astype(np.uint8)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--qa-dir', required=True)
    parser.add_argument('--hero-bg', required=True)
    parser.add_argument('--skip-encode', action='store_true')
    args = parser.parse_args()

    source_path = Path(args.input)
    output_path = Path(args.output)
    qa_dir = Path(args.qa_dir)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    qa_dir.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(source_path))
    if not cap.isOpened():
        raise RuntimeError(f'cannot open source: {source_path}')
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = float(cap.get(cv2.CAP_PROP_FPS))
    expected_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if (width, height) != (1216, 1080):
        raise RuntimeError(f'unexpected source size: {width}x{height}')
    if abs(fps - 24.0) > 0.001:
        raise RuntimeError(f'unexpected source fps: {fps}')

    ffmpeg_cmd = [
        'ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1216x1080', '-r', '24', '-i', '-',
        '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-pix_fmt', 'yuv420p',
        '-movflags', '+faststart', str(output_path),
    ]
    if args.skip_encode:
        if not output_path.exists():
            raise RuntimeError(f'cannot skip encode; output missing: {output_path}')
        encoder = None
    else:
        encoder = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)

    fixed_indices = {5, 72, 144, 228}
    samples = {}
    max_sample = None
    min_sample = None
    frame_index = 0
    mask_areas = []
    alpha_uplifts = []
    outside_rgb_max = 0
    outside_alpha_max = 0

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        combined, before_color, after_color, before_alpha, after_alpha, mask = regrade_frame(frame, frame_index)
        if encoder is not None:
            encoder.stdin.write(combined.tobytes())

        core = mask >= 24
        outside = mask == 0
        area = int(np.count_nonzero(core))
        mask_areas.append(area)
        uplift = after_alpha.astype(np.int16) - before_alpha.astype(np.int16)
        if area:
            alpha_uplifts.extend(uplift[core].tolist())
        if np.any(outside):
            outside_rgb_max = max(outside_rgb_max, int(np.abs(after_color.astype(np.int16) - before_color.astype(np.int16))[outside].max()))
            outside_alpha_max = max(outside_alpha_max, int(np.abs(after_alpha.astype(np.int16) - before_alpha.astype(np.int16))[outside].max()))

        record = (frame_index, before_color, after_color, before_alpha, after_alpha, mask)
        if frame_index in fixed_indices:
            samples[frame_index] = tuple(item.copy() if hasattr(item, 'copy') else item for item in record)
        if area > 0 and (max_sample is None or area > max_sample[0]):
            max_sample = (area, tuple(item.copy() if hasattr(item, 'copy') else item for item in record))
        if frame_index >= 36 and area >= 24 and (min_sample is None or area < min_sample[0]):
            min_sample = (area, tuple(item.copy() if hasattr(item, 'copy') else item for item in record))
        frame_index += 1

    cap.release()
    if encoder is not None:
        encoder.stdin.close()
        return_code = encoder.wait()
        if return_code != 0:
            raise RuntimeError(f'ffmpeg encoder failed: {return_code}')
    if frame_index != expected_frames:
        raise RuntimeError(f'frame count changed while reading: {frame_index} != {expected_frames}')

    selected = dict(samples)
    if max_sample is not None:
        selected[max_sample[1][0]] = max_sample[1]
    if min_sample is not None:
        selected[min_sample[1][0]] = min_sample[1]
    selected_rows = [selected[index] for index in sorted(selected)]

    before_after_rows = []
    mask_cells = []
    for index, before_color, after_color, before_alpha, after_alpha, mask in selected_rows:
        time_s = index / fps
        cells = [
            label_cell(resize_cell(before_color), f'{time_s:.3f}s BEFORE RGB'),
            label_cell(resize_cell(after_color), f'{time_s:.3f}s AFTER RGB'),
            label_cell(resize_cell(cv2.cvtColor(before_alpha, cv2.COLOR_GRAY2BGR)), f'{time_s:.3f}s BEFORE A'),
            label_cell(resize_cell(cv2.cvtColor(after_alpha, cv2.COLOR_GRAY2BGR)), f'{time_s:.3f}s AFTER A'),
        ]
        before_after_rows.append(np.hstack(cells))
        heat = cv2.applyColorMap(mask, cv2.COLORMAP_TURBO)
        mask_cells.append(label_cell(resize_cell(heat), f'{time_s:.3f}s WATER MASK'))
    write_png(qa_dir / 'before_after_rgb_alpha_contact.png', np.vstack(before_after_rows))
    if len(mask_cells) % 3:
        blank = np.zeros_like(mask_cells[0])
        while len(mask_cells) % 3:
            mask_cells.append(blank.copy())
    write_png(qa_dir / 'water_mask_contact.png', np.vstack([np.hstack(mask_cells[i:i + 3]) for i in range(0, len(mask_cells), 3)]))

    hero_bytes = np.fromfile(args.hero_bg, dtype=np.uint8)
    hero_bg = cv2.imdecode(hero_bytes, cv2.IMREAD_COLOR)
    if hero_bg is None:
        raise RuntimeError(f'cannot open hero background: {args.hero_bg}')
    hero_bg = cv2.resize(hero_bg, (608, 1080), interpolation=cv2.INTER_AREA)
    backgrounds = {
        'BLACK': np.zeros((1080, 608, 3), np.uint8),
        'WHITE': np.full((1080, 608, 3), 255, np.uint8),
        'WARM GOLD': np.full((1080, 608, 3), (64, 112, 176), np.uint8),
        'HERO BG': hero_bg,
    }
    risk = max_sample[1] if max_sample is not None else selected_rows[0]
    index, before_color, after_color, before_alpha, after_alpha, _ = risk
    comparison_rows = []
    for mode, color, alpha in [('BEFORE', before_color, before_alpha), ('AFTER', after_color, after_alpha)]:
        cells = []
        for name, bg in backgrounds.items():
            cells.append(label_cell(resize_cell(composite(color, alpha, bg)), f'{index / fps:.3f}s {mode} / {name}'))
        comparison_rows.append(np.hstack(cells))
    write_png(qa_dir / 'composite_before_after_4_backgrounds.png', np.vstack(comparison_rows))

    uplift_array = np.asarray(alpha_uplifts, dtype=np.float32) if alpha_uplifts else np.zeros(1, np.float32)
    nonzero_frames = [i for i, area in enumerate(mask_areas) if area > 0]
    stats = {
        'source': str(source_path),
        'output': str(output_path),
        'width': width,
        'height': height,
        'fps': fps,
        'frame_count': frame_index,
        'duration_seconds': frame_index / fps,
        'mask_nonzero_frame_first': nonzero_frames[0] if nonzero_frames else None,
        'mask_nonzero_frame_last': nonzero_frames[-1] if nonzero_frames else None,
        'risk_frame_most_visible': max_sample[1][0] if max_sample else None,
        'risk_frame_thinnest_detected': min_sample[1][0] if min_sample else None,
        'mask_core_pixels_total': int(sum(mask_areas)),
        'mask_core_pixels_peak_frame': int(max(mask_areas) if mask_areas else 0),
        'alpha_uplift_mean_in_mask': float(uplift_array.mean()),
        'alpha_uplift_p95_in_mask': float(np.percentile(uplift_array, 95)),
        'alpha_uplift_max_in_mask': int(uplift_array.max()),
        'preencode_mask_outside_rgb_max_abs_diff': outside_rgb_max,
        'preencode_mask_outside_alpha_max_abs_diff': outside_alpha_max,
        'algorithm': 'high-saturation blue confidence restricted to hand/cup/ribbon and rear-waist water zones; connected-component size guard; 1px dilation + 1.25px Gaussian soft edge; cobalt RGB regrade; newAlpha=max(oldAlpha, softWaterMask floor)',
    }
    (qa_dir / 'water_regrade_stats.json').write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == '__main__':
    main()
