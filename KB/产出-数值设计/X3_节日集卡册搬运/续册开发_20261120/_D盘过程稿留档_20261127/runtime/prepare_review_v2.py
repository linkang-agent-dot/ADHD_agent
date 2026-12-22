from pathlib import Path
root=Path(__file__).parent
s=(root/'review_video.py').read_text(encoding='utf-8')
s=s.replace('集卡册续册_合流交叉点补验.mp4','集卡册续册_合流交叉点补验_阶段标注版.mp4').replace("root/'recording-timeline.json'","root/'recording-timeline-v2.json'").replace("root/'video-review'","root/'video-review-v2'").replace("root/'video-review.json'","root/'video-review-v2.json'").replace("root/'video-full-decode.log'","root/'video-v2-full-decode.log'")
p=root/'review_video_v2.py';assert not p.exists();p.write_text(s,encoding='utf-8')
