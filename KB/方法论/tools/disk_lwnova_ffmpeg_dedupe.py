"""17:20 authorized D-drive LWNova ffmpeg content-preserving hardlinks."""
from pathlib import Path
import disk_ffmpeg_hardlink_dedupe as worker
worker.ROOTS=[Path(r"D:\CompetitorRender_fromE\LWNova_01a1f316_20261120")]
if __name__=="__main__":worker.main()
