"""Read-only paired Chrome Performance recheck; reuse the previously validated CDP driver."""
from pathlib import Path
import sys,types,json,hashlib
R=Path(__file__).parent/'performance-recheck';R.mkdir(exist_ok=True);P=R.parents[2]
OLD=P/'reports/performance-v3/profile_cast.py';BASELINE=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/master-only/standalone-check/index.html');CURRENT=P/'index.html'
assert OLD.exists() and BASELINE.exists() and CURRENT.exists()
SOURCES={'before':BASELINE,'after':CURRENT};frozen={k:hashlib.sha256(v.read_bytes()).hexdigest()for k,v in SOURCES.items()}
src=OLD.read_text(encoding='utf-8').replace("if __name__=='__main__':main()",'')
src=src.replace("page.locator('.rewardLayer').click(position={'x':650,'y':700})","page.wait_for_function(\"modal==='reward'\");page.locator('[data-action=rewardclose]').dispatch_event('click')")
src=src.replace("page.evaluate('__perf.start()');page.locator('#cast').click()","page.evaluate('()=>{S.multi=1;S.skip=false;S.storm=false;S.rod=0;gmQuality=1;persist()}');page.evaluate('__perf.start()');page.locator('#cast').click()")
src=src.replace("hashlib.sha256((P/a.html).read_bytes()).hexdigest()","hashlib.sha256(SOURCES[a.html].read_bytes()).hexdigest()")
src=src.replace("page.wait_for_timeout(500)\n    dom=", "page.add_style_tag(content='#gmBar,#toolsToggle,#tools{display:none!important}');page.evaluate('fit()');page.wait_for_timeout(500)\n    dom=")
src=src.replace("before={x['name']:x['value']", "video_before=page.evaluate(\"[...document.querySelectorAll('video')].map(v=>({key:v.dataset.clip,total:v.getVideoPlaybackQuality().totalVideoFrames,dropped:v.getVideoPlaybackQuality().droppedVideoFrames}))\")\n    before={x['name']:x['value']")
src=src.replace("perf['dom']=dom;", "perf['video_quality_before']=video_before;perf['video_quality_after']=page.evaluate(\"[...document.querySelectorAll('video')].map(v=>({key:v.dataset.clip,total:v.getVideoPlaybackQuality().totalVideoFrames,dropped:v.getVideoPlaybackQuality().droppedVideoFrames}))\");perf['dom']=dom;")
mod=types.ModuleType('reused_perf_driver');mod.__file__=str(OLD);exec(compile(src,str(OLD),'exec'),mod.__dict__);mod.R=R;mod.P=P;mod.V=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/performance-recheck');mod.SOURCES=SOURCES
class MappedHandler(mod.Handler):
 def translate_path(self,path):
  key=path.split('?',1)[0].strip('/')
  return str(SOURCES[key])if key in SOURCES else super().translate_path(path)
mod.Handler=MappedHandler
for trial in range(2):
 for label in ['before','after']:
  sys.argv=[str(OLD),label,'--html',label,'--runs','1','--offset',str(trial),'--trace-profile','standard'];mod.main()
assert all(hashlib.sha256(v.read_bytes()).hexdigest()==frozen[k]for k,v in SOURCES.items())
(R/'sources.json').write_text(json.dumps({'sources':{k:{'path':str(v),'sha256':frozen[k]}for k,v in SOURCES.items()},'scope':'previous master-only delivery vs current X3-subviews delivery; identical explicit GM ordinary cast; no production edits','driver':str(OLD)},ensure_ascii=False,indent=2),encoding='utf-8')
