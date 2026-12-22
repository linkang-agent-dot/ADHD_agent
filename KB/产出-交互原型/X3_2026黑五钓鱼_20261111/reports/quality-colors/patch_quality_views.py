from pathlib import Path
p=Path(__file__).resolve().parents[2]/'revision-v2/x3_views.js'
s=p.read_text(encoding='utf-8')
def change(old,new,count=1):
    global s
    assert s.count(old)==count,(old[:100],s.count(old),count)
    s=s.replace(old,new)
change("'x3_item_frame_'+(f.quality+1)","fishQualityFrame(f.quality)",3)
change('data-id="${f.id}" ${disabled?', 'data-id="${f.id}" data-quality="${f.quality}" ${disabled?')
change('style="background-image:url(\'${A[fishQualityFrame(f.quality)]}\')"', 'style="${fishQualityStyle(f.quality)}background-image:url(\'${A[fishQualityFrame(f.quality)]}\')"')
change('<div class="x3FishDetail">','<div class="x3FishDetail" data-quality="${f?.quality||1}" style="${fishQualityStyle(f?.quality||1)}">')
change("<h3>${f?.name||''}</h3>","<h3 class=\"fishQualityName\">${f?.name||''}</h3>")
change('<div class="x3RecordFish">${img(\'fish\'+f.id)}<b>${f.name}</b>', '<div class="x3RecordFish" data-quality="${f.quality}" style="${fishQualityStyle(f.quality)}">${img(\'fish\'+f.id)}<b class="fishQualityName">${f.name}</b>')
change('<div class="x3RecordFish">${img(\'fish\'+r.worldRecord.id)}<h3>', '<div class="x3RecordFish" data-quality="${FISH.find(f=>f.id===r.worldRecord.id).quality}" style="${fishQualityStyle(FISH.find(f=>f.id===r.worldRecord.id).quality)}">${img(\'fish\'+r.worldRecord.id)}<h3 class="fishQualityName">')
p.write_text(s,encoding='utf-8')
print('Color bindings updated; no business expressions changed')
