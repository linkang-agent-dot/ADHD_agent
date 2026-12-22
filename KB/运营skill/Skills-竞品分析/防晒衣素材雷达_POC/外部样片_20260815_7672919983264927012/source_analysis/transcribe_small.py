from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

from faster_whisper import WhisperModel


ROOT = Path(__file__).resolve().parent
VIDEO = ROOT / "000 源片" / "source_7672919983264927012.mp4"
OUT_DIR = ROOT / "pipeline" / "analysis"
OUT_DIR.mkdir(parents=True, exist_ok=True)

with tempfile.TemporaryDirectory() as temp_dir:
    wav = Path(temp_dir) / "audio.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(VIDEO), "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(wav)],
        check=True,
    )
    model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
    segments, _ = model.transcribe(
        str(wav), language="zh", word_timestamps=True, vad_filter=False,
        initial_prompt="军训场景内衣带货口播，简体中文。",
    )
    rows = []
    for segment in segments:
        rows.append({
            "start": round(segment.start, 3),
            "end": round(segment.end, 3),
            "text": segment.text.strip(),
            "words": [
                {"w": word.word, "s": round(word.start, 3), "e": round(word.end, 3)}
                for word in (segment.words or [])
            ],
        })

json_path = OUT_DIR / "source_7672919983264927012_small.json"
txt_path = OUT_DIR / "source_7672919983264927012_small.txt"
json_path.write_text(json.dumps({"video": VIDEO.name, "segments": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
txt_path.write_text(
    "\n".join(f"[{row['start']:7.2f} - {row['end']:7.2f}] {row['text']}" for row in rows),
    encoding="utf-8",
)
print(txt_path)
