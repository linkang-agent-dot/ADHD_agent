"""Same SHA hardlink policy on the17:20 explicitly listed SS collaboration root."""
from pathlib import Path
import disk_ffmpeg_hardlink_dedupe as worker
worker.ROOTS=[Path(r"E:\CompetitorRender\SS_01a1f6a7_20261120")]
if __name__=="__main__":worker.main()
