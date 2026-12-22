import argparse
import json
import subprocess
from pathlib import Path

import cv2
import numpy as np


SBS_WIDTH = 1216
HALF_WIDTH = 608
HEIGHT = 1080
FPS = 24.0
EARLY_CLEAN_END = 51


def write_png(path: Path, image: np.ndarray) -> None:
    ok, encoded = cv2.imencode('.png', image)
    if not ok:
        raise RuntimeError(f'cannot encode PNG: {path}')
    encoded.tofile(str(path))


def read_image(path: Path) -> np.ndarray:
    image = cv2.imdecode(np.fromfile(str(path), dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise RuntimeError(f'cannot read image: {path}')
    return image


def label_cell(image: np.ndarray, label: str, size=(304, 540)) -> np.ndarray:
    out = cv2.resize(image, size, interpolation=cv2.INTER_AREA)
    cv2.rectangle(out, (0, 0), (out.shape[1], 34), (0, 0, 0), -1)
    cv2.putText(out, label, (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                (255, 255, 255), 1, cv2.LINE_AA)
    return out


def composite(color: np.ndarray, alpha: np.ndarray, background: np.ndarray) -> np.ndarray:
    a = alpha.astype(np.float32)[..., None] / 255.0
    return np.clip(color.astype(np.float32) * a + background.astype(np.float32) * (1.0 - a),
                   0, 255).astype(np.uint8)


def split_sbs(frame: np.ndarray):
    color = frame[:, :HALF_WIDTH].copy()
    alpha = cv2.cvtColor(frame[:, HALF_WIDTH:], cv2.COLOR_BGR2GRAY)
    return color, alpha


def connected_components(mask: np.ndarray):
    count, labels, stats, centroids = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    return count, labels, stats, centroids


def choose_early_subject(dynamic_mask: np.ndarray, previous: np.ndarray | None, frame_index: int):
    kernel3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    tidy = cv2.morphologyEx(dynamic_mask.astype(np.uint8), cv2.MORPH_OPEN, kernel3)
    tidy = cv2.morphologyEx(tidy, cv2.MORPH_CLOSE, kernel3)
    count, labels, stats, centroids = connected_components(tidy)

    previous_near = None
    if previous is not None and np.any(previous):
        previous_near = cv2.dilate(previous.astype(np.uint8),
                                   cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (51, 51))) > 0

    candidates = []
    for component in range(1, count):
        x, y, w, h, area = [int(v) for v in stats[component]]
        if area < 18:
            continue
        if w > 360 and h < 190:
            continue
        if w > 520:
            continue
        if h < 8:
            continue
        comp = labels == component
        overlap = float(np.count_nonzero(comp & previous_near)) / max(area, 1) if previous_near is not None else 0.0
        cx, cy = centroids[component]
        rightness = float(cx) / HALF_WIDTH
        verticality = min(float(h) / max(w, 1), 5.0)
        score = float(area) + overlap * 50000.0 + rightness * 900.0 + verticality * 45.0
        if frame_index <= 12 and x + w >= HALF_WIDTH - 24:
            score += 1200.0
        if frame_index <= 12 and cx < HALF_WIDTH * 0.52:
            score -= 900.0
        candidates.append((score, component, comp, (x, y, w, h, area), overlap))

    if not candidates:
        return np.zeros_like(dynamic_mask, dtype=np.uint8), None
    candidates.sort(key=lambda item: item[0], reverse=True)
    _, chosen_component, chosen, chosen_stats, chosen_overlap = candidates[0]

    selected = chosen.astype(np.uint8)
    near = cv2.dilate(selected, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))) > 0
    for _, component, comp, stats, _ in candidates[1:]:
        area = stats[4]
        if area >= 12 and np.any(comp & near):
            selected[comp] = 1

    details = {
        'component': int(chosen_component),
        'bbox': list(chosen_stats[:4]),
        'area': int(chosen_stats[4]),
        'previous_overlap': chosen_overlap,
        'candidate_count': len(candidates),
    }
    return selected, details


def clean_early_frame(color: np.ndarray, alpha: np.ndarray, base_color: np.ndarray,
                      base_alpha: np.ndarray, previous: np.ndarray | None, frame_index: int):
    if frame_index == 0:
        zero = np.zeros_like(alpha)
        return np.zeros_like(color), zero, zero, {'forced_empty_frame0': True}

    alpha_delta = alpha.astype(np.int16) - base_alpha.astype(np.int16)
    rgb_delta = np.max(np.abs(color.astype(np.int16) - base_color.astype(np.int16)), axis=2)
    dynamic = (((alpha_delta >= 16) & (alpha >= 20)) |
               ((rgb_delta >= 24) & (alpha >= 28)))

    subject, details = choose_early_subject(dynamic, previous, frame_index)
    if not np.any(subject):
        zero = np.zeros_like(alpha)
        return np.zeros_like(color), zero, zero, details or {'subject_missing': True}

    keep = cv2.dilate(subject, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) > 0
    soft_dynamic = ((alpha_delta >= 5) | (rgb_delta >= 10)) & (alpha >= 2)
    soft_dynamic = cv2.dilate(soft_dynamic.astype(np.uint8),
                              cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0
    keep &= soft_dynamic

    cleaned_alpha = np.where(keep, alpha, 0).astype(np.uint8)
    cleaned_alpha[cleaned_alpha <= 2] = 0
    cleaned_color = color.copy()
    cleaned_color[cleaned_alpha == 0] = 0
    return cleaned_color, cleaned_alpha, subject, details


def water_score(color: np.ndarray, alpha: np.ndarray) -> int:
    hsv = cv2.cvtColor(color, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    b, g, r = cv2.split(color.astype(np.float32))
    yy, xx = np.mgrid[0:HEIGHT, 0:HALF_WIDTH]
    cup_and_hand = (xx <= 280) & (yy >= 90) & (yy <= 365)
    thin_hand_ribbon = (xx <= 330) & (yy >= 105) & (yy <= 500) & (alpha < 224)
    waist_ribbon = (xx >= 420) & (yy >= 365) & (yy <= 735) & (alpha < 224)
    safe_space = cup_and_hand | thin_hand_ribbon | waist_ribbon
    blue = ((h >= 84) & (h <= 136) & (s >= 72) & (v >= 42) &
            (b >= r * 1.12 + 10.0) & (b >= g * 1.015 + 3.0) &
            (alpha >= 5) & safe_space)
    return int(np.count_nonzero(blue))


def make_contacts(output_path: Path, qa_dir: Path, sample_indices: list[int], hero_bg_path: Path):
    cap = cv2.VideoCapture(str(output_path))
    if not cap.isOpened():
        raise RuntimeError(f'cannot decode output for QA: {output_path}')
    wanted = set(sample_indices)
    frames = {}
    index = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if index in wanted:
            frames[index] = frame.copy()
        index += 1
    cap.release()
    missing = wanted.difference(frames)
    if missing:
        raise RuntimeError(f'missing QA frames: {sorted(missing)}')

    rgb_cells = []
    alpha_cells = []
    for frame_index in sample_indices:
        color, alpha = split_sbs(frames[frame_index])
        rgb_cells.append(label_cell(color, f'{frame_index / FPS:.3f}s RGB'))
        alpha_cells.append(label_cell(cv2.cvtColor(alpha, cv2.COLOR_GRAY2BGR),
                                      f'{frame_index / FPS:.3f}s ALPHA'))

    columns = 4
    while len(rgb_cells) % columns:
        rgb_cells.append(np.zeros_like(rgb_cells[0]))
        alpha_cells.append(np.zeros_like(alpha_cells[0]))
    rgb_contact = np.vstack([np.hstack(rgb_cells[i:i + columns])
                             for i in range(0, len(rgb_cells), columns)])
    alpha_contact = np.vstack([np.hstack(alpha_cells[i:i + columns])
                               for i in range(0, len(alpha_cells), columns)])
    write_png(qa_dir / 'final_decoded_rgb_contact.png', rgb_contact)
    write_png(qa_dir / 'final_decoded_alpha_contact.png', alpha_contact)

    hero = read_image(hero_bg_path)
    hero = cv2.resize(hero, (HALF_WIDTH, HEIGHT), interpolation=cv2.INTER_AREA)
    backgrounds = {
        'BLACK': np.zeros((HEIGHT, HALF_WIDTH, 3), np.uint8),
        'WHITE': np.full((HEIGHT, HALF_WIDTH, 3), 255, np.uint8),
        'WARM GOLD': np.full((HEIGHT, HALF_WIDTH, 3), (64, 112, 176), np.uint8),
        'ACTIVE HERO BG': hero,
    }
    composite_rows = []
    for frame_index in sample_indices:
        color, alpha = split_sbs(frames[frame_index])
        row = []
        for name, background in backgrounds.items():
            row.append(label_cell(composite(color, alpha, background),
                                  f'{frame_index / FPS:.3f}s / {name}'))
        composite_rows.append(np.hstack(row))
    write_png(qa_dir / 'final_composite_4_backgrounds_contact.png', np.vstack(composite_rows))
    return frames


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--qa-dir', required=True)
    parser.add_argument('--hero-bg', required=True)
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)
    qa_dir = Path(args.qa_dir)
    hero_bg_path = Path(args.hero_bg)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    qa_dir.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(input_path))
    if not cap.isOpened():
        raise RuntimeError(f'cannot open input: {input_path}')
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = float(cap.get(cv2.CAP_PROP_FPS))
    expected_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if (width, height) != (SBS_WIDTH, HEIGHT):
        raise RuntimeError(f'unexpected input size: {width}x{height}')
    if abs(fps - FPS) > 0.001:
        raise RuntimeError(f'unexpected input fps: {fps}')
    ok, frame0 = cap.read()
    if not ok:
        raise RuntimeError('cannot decode input frame0')
    base_color, base_alpha = split_sbs(frame0)
    cap.release()

    ffmpeg_command = [
        'ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{SBS_WIDTH}x{HEIGHT}', '-r', '24', '-i', '-',
        '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '10', '-pix_fmt', 'yuv420p',
        '-movflags', '+faststart', str(output_path),
    ]
    encoder = subprocess.Popen(ffmpeg_command, stdin=subprocess.PIPE)

    cap = cv2.VideoCapture(str(input_path))
    previous = None
    frame_index = 0
    water_scores = []
    tracking = {}
    preencode_samples = {}
    rgb_cleared_pixels = 0
    alpha_removed_pixels = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        color, alpha = split_sbs(frame)
        if frame_index <= EARLY_CLEAN_END:
            clean_color, clean_alpha, previous, details = clean_early_frame(
                color, alpha, base_color, base_alpha, previous, frame_index)
            tracking[str(frame_index)] = details
        else:
            clean_alpha = alpha.copy()
            clean_alpha[clean_alpha <= 2] = 0
            clean_color = color.copy()
            clean_color[clean_alpha == 0] = 0

        alpha_removed_pixels += int(np.count_nonzero(alpha > clean_alpha))
        rgb_cleared_pixels += int(np.count_nonzero(np.any((color != 0) & (clean_alpha[..., None] == 0), axis=2)))
        combined = np.hstack([clean_color, cv2.cvtColor(clean_alpha, cv2.COLOR_GRAY2BGR)])
        encoder.stdin.write(combined.tobytes())
        water_scores.append(water_score(clean_color, clean_alpha) if frame_index >= 52 else 0)
        if frame_index in {0, 5, 12, 24, 36, 48, 240}:
            preencode_samples[frame_index] = combined.copy()
        frame_index += 1

    cap.release()
    encoder.stdin.close()
    return_code = encoder.wait()
    if return_code != 0:
        raise RuntimeError(f'ffmpeg encoder failed: {return_code}')
    if frame_index != expected_frames:
        raise RuntimeError(f'frame count changed: {frame_index} != {expected_frames}')

    water_peak = int(np.argmax(np.asarray(water_scores)))
    sample_indices = [0, 5, 12, 24, 36, 48, water_peak, frame_index - 1]
    sample_indices = list(dict.fromkeys(sample_indices))
    decoded_frames = make_contacts(output_path, qa_dir, sample_indices, hero_bg_path)

    exact_frame0_color, exact_frame0_alpha = split_sbs(decoded_frames[0])
    decoded_stats = {
        'exact_frame0_rgb_max': int(exact_frame0_color.max()),
        'exact_frame0_alpha_max': int(exact_frame0_alpha.max()),
        'exact_frame0_rgb_nonblack_gt8': int(np.count_nonzero(np.max(exact_frame0_color, axis=2) > 8)),
        'exact_frame0_alpha_nonblack_gt8': int(np.count_nonzero(exact_frame0_alpha > 8)),
    }

    stats = {
        'input': str(input_path),
        'output': str(output_path),
        'width': width,
        'height': height,
        'fps': fps,
        'frame_count': frame_index,
        'duration_seconds_by_frames': frame_index / fps,
        'early_clean_last_frame': EARLY_CLEAN_END,
        'early_clean_last_time': EARLY_CLEAN_END / fps,
        'water_peak_frame': water_peak,
        'water_peak_time': water_peak / fps,
        'water_peak_blue_pixels': int(water_scores[water_peak]),
        'alpha_pixels_removed_preencode': alpha_removed_pixels,
        'rgb_pixels_cleared_preencode': rgb_cleared_pixels,
        'sample_frames': sample_indices,
        'decoded_frame0': decoded_stats,
        'algorithm': (
            'frame0 forced empty; frames1-51 subject isolated by positive alpha/RGB delta against exact frame0, '
            'temporal component tracking and bounded soft-edge dilation; frame52 onward alpha preserved; RGB cleared '
            'only where final alpha is zero, with no alpha multiplication or timeline resampling'
        ),
        'tracking': tracking,
    }
    (qa_dir / 'nobg_fix_stats.json').write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({key: value for key, value in stats.items() if key != 'tracking'}, ensure_ascii=False))


if __name__ == '__main__':
    main()
