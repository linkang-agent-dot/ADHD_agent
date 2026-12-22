"""03:55 E emergency: mixed-source online scopes and current media SHA guards."""
import datetime as dt,json,sys
from pathlib import Path
import disk_render_emergency_cleanup as worker
worker.OUT=Path(r'D:\CodexEvidence\DiskCleanup_01a1f7eb')
worker.AUTHORITY='11-21 03:55已批E紧急清理'
original_index=worker.index
def verified_index():
    ids,bindings,proof=original_index();roots=worker.EROOTS
    selected=[];checks={};rejected=[]
    for b in bindings:
        paths=[b.get('zip')]+[m['path'] for m in b.get('retained_media',[])]
        if not any(isinstance(p,str) and any(Path(p).is_relative_to(r) for r in roots) for p in paths):continue
        try:
            assert b['retained_media'],'no retained final-media hashes'
            for media in b['retained_media']:
                p=Path(media['path']);expected=media['sha256'].lower();key=(str(p),expected)
                if key not in checks:checks[key]=p.is_file() and worker.sha(p)==expected
                assert checks[key],'retained media missing/changed '+str(p)
            selected.append(b)
        except (OSError,AssertionError) as e:rejected.append({'id':b['id'],'receipt':b['receipt'],'reason':str(e)})
    cohort={b['id'] for b in bindings if b.get('source_role')=='lighting_replacement' and b.get('key','').startswith('last_war-skin-')}
    p=worker.OUT/('当前上线版本绑定核验_'+dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.json')
    p.write_text(json.dumps({'at':dt.datetime.now().astimezone().isoformat(),'lighting_replacement_unique_ids':sorted(cohort),'bindings_verified':len(selected),'final_media_verified':len(checks),'rejected':rejected,'bindings':selected},ensure_ascii=False,indent=1),encoding='utf-8')
    print('Verified bindings='+str(len(selected))+' lighting_replacement IDs='+str(len(cohort))+' rejected='+str(len(rejected)),flush=True)
    return ids,selected,proof
worker.index=verified_index
if __name__=='__main__':worker.main()
