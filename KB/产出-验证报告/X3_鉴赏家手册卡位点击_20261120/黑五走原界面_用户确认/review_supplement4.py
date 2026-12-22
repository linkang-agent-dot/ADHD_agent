from pathlib import Path
import runtime_session4
path=Path(__file__).with_name('review_combined_runtime.py')
code=path.read_text(encoding='utf-8').replace("'frames-combined'","'frames-supplement'").replace('海域原界面与独立节日手册_完整实机.mp4','海域选册副作用与黑五三点补验_连续实机.mp4').replace('接触表_完整实机.png','接触表_三点补验.png')
exec(compile(code,str(path),'exec'),{'__name__':'__main__','__file__':str(path)})
