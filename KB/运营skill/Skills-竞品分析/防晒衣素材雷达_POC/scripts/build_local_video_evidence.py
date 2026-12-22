"""Build auditable local evidence for downloaded short videos.

Outputs timestamped contact sheets and local faster-whisper transcripts. No
network service is used by this script.
"""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np


def frame_interval(duration: float) -> float:
    if duration <= 60:
        return 2.0
    if duration <= 180:
        return 4.0
    return 8.0


def format_time(seconds: float) -> str:
    minutes = int(seconds // 60)
    remainder = seconds - minutes * 60
    return f"{minutes:02d}:{remainder:05.2f}"


def write_jpeg(path: Path, image: np.ndarray, quality: int) -> None:
    """Write JPEGs reliably when the Windows path contains Chinese characters."""
    ok, encoded = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, quality])
    if not ok:
        raise RuntimeError(f"JPEG 编码失败：{path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded.tofile(str(path))
    if not path.exists() or path.stat().st_size == 0:
        raise RuntimeError(f"JPEG 写入失败：{path}")


def build_frames(video_path: Path, output_dir: Path) -> dict:
    capture = cv2.VideoCapture(str(video_path))
    if not capture.isOpened():
        raise RuntimeError(f"无法打开视频：{video_path}")
    fps = float(capture.get(cv2.CAP_PROP_FPS) or 0)
    frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration = frame_count / fps if fps > 0 else 0
    interval = frame_interval(duration)
    times = list(np.arange(0, max(duration, 0.001), interval, dtype=float))
    if duration > 0 and (not times or duration - times[-1] > 0.75):
        times.append(max(0.0, duration - 0.15))

    frame_dir = output_dir / video_path.stem / "frames"
    sheet_dir = output_dir / video_path.stem / "sheets"
    frame_dir.mkdir(parents=True, exist_ok=True)
    sheet_dir.mkdir(parents=True, exist_ok=True)
    entries = []
    thumbs = []
    for index, timestamp in enumerate(times):
        capture.set(cv2.CAP_PROP_POS_MSEC, timestamp * 1000)
        ok, frame = capture.read()
        if not ok:
            continue
        label = format_time(timestamp)
        cv2.rectangle(frame, (0, frame.shape[0] - 68), (230, frame.shape[0]), (0, 0, 0), -1)
        cv2.putText(
            frame,
            label,
            (14, frame.shape[0] - 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.25,
            (255, 255, 255),
            3,
            cv2.LINE_AA,
        )
        frame_path = frame_dir / f"frame_{index:03d}_{int(timestamp * 1000):08d}ms.jpg"
        write_jpeg(frame_path, frame, 88)
        thumb_width = 216
        thumb_height = int(frame.shape[0] * thumb_width / frame.shape[1])
        thumbs.append(cv2.resize(frame, (thumb_width, thumb_height)))
        entries.append({"time_sec": round(timestamp, 3), "frame": str(frame_path)})
    capture.release()

    sheet_paths = []
    columns, rows = 5, 3
    per_sheet = columns * rows
    for sheet_index in range(0, len(thumbs), per_sheet):
        batch = thumbs[sheet_index : sheet_index + per_sheet]
        height, width = batch[0].shape[:2]
        canvas = np.full((rows * height, columns * width, 3), 24, dtype=np.uint8)
        for offset, thumb in enumerate(batch):
            row, column = divmod(offset, columns)
            canvas[row * height : (row + 1) * height, column * width : (column + 1) * width] = thumb
        sheet_path = sheet_dir / f"sheet_{sheet_index // per_sheet + 1:02d}.jpg"
        write_jpeg(sheet_path, canvas, 90)
        sheet_paths.append(str(sheet_path))

    manifest = {
        "video": str(video_path),
        "duration_sec": round(duration, 3),
        "fps": round(fps, 3),
        "sample_interval_sec": interval,
        "frames": entries,
        "sheets": sheet_paths,
    }
    manifest_path = output_dir / video_path.stem / "frame_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def transcribe(videos: list[Path], output_dir: Path, model_name: str) -> None:
    import av
    from faster_whisper import WhisperModel

    model = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=4)
    for video_path in videos:
        item_dir = output_dir / video_path.stem
        item_dir.mkdir(parents=True, exist_ok=True)
        with av.open(str(video_path)) as container:
            has_audio = bool(container.streams.audio)
        if not has_audio:
            payload = {
                "video": str(video_path),
                "status": "no_audio_stream",
                "language": None,
                "language_probability": None,
                "duration_sec": None,
                "segments": [],
                "full_text": "",
            }
            (item_dir / "transcript.json").write_text(
                json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            continue
        segments, info = model.transcribe(
            str(video_path),
            language="zh",
            beam_size=5,
            vad_filter=True,
            condition_on_previous_text=True,
        )
        rows = []
        for segment in segments:
            text = segment.text.strip()
            if text:
                rows.append(
                    {
                        "start": round(segment.start, 3),
                        "end": round(segment.end, 3),
                        "text": text,
                    }
                )
        payload = {
            "video": str(video_path),
            "status": "transcribed",
            "language": info.language,
            "language_probability": round(info.language_probability, 5),
            "duration_sec": round(info.duration, 3),
            "segments": rows,
            "full_text": "".join(row["text"] for row in rows),
        }
        (item_dir / "transcript.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--media-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--mode", choices=("frames", "transcribe", "all"), default="all")
    parser.add_argument("--model", default="small")
    parser.add_argument(
        "--ids",
        help="可选逗号分隔素材 ID，例如 DY-0006,DY-0007；留空处理全部",
    )
    args = parser.parse_args()
    videos = sorted(args.media_dir.glob("DY-????.mp4"))
    if args.ids:
        selected = {value.strip() for value in args.ids.split(",") if value.strip()}
        videos = [video for video in videos if video.stem in selected]
    if not videos:
        raise RuntimeError("没有找到 DY-????.mp4")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    if args.mode in ("frames", "all"):
        for video in videos:
            build_frames(video, args.output_dir)
    if args.mode in ("transcribe", "all"):
        transcribe(videos, args.output_dir, args.model)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
