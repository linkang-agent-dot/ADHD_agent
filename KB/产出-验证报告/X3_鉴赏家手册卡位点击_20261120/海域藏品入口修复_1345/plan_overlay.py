import hashlib,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from session_runtime import ROOT,REPO,FILES,save
editor=json.loads((ROOT/'editor-before-private.json').read_text(encoding='utf-8'))
assert not editor['play'] and not editor['compiling'] and not editor['sceneDirty']
for rel in FILES:
    source=ROOT/'original'/rel;target=ROOT/'staged'/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(source.read_bytes())
def edit(rel,old,new):
    p=ROOT/'staged'/rel;raw=p.read_bytes();nl='\r\n' if b'\r\n' in raw else '\n';text=raw.decode('utf-8').replace('\r\n','\n');assert text.count(old)==1,(rel,text.count(old));text=text.replace(old,new);p.write_bytes(text.replace('\n',nl).encode('utf-8'))
edit(FILES[0],'int curBookId = CardMgr.Instance.GetCardBookIdAuto();','int curBookId = UICardBookEntrance.ResolveOrdinaryEntryBookId(\n                CardMgr.Instance.GetCardBookIdAuto());')
edit(FILES[1],'''            if (!IsFestivalBook(auto))
            {
                return auto;
            }
            var sorted = CardMgr.Instance.GetSortedCardBookIds(CardMgr.Instance.GetCurrentAllUnlockCardBookIdList());
            foreach (var id in sorted)
            {
                if (!IsFestivalBook(id))
                {
                    return id;
                }
            }
            return auto;''','''            return ResolveOrdinaryEntryBookId(auto);
        }

        /// <summary>普通入口优先选择普通册，避免自动选出的节日册被当成显式选择；仅剩节日册时保留原回退。</summary>
        public static int ResolveOrdinaryEntryBookId(int autoBookId)
        {
            if (!IsFestivalBook(autoBookId))
            {
                return autoBookId;
            }
            var sorted = CardMgr.Instance.GetSortedCardBookIds(CardMgr.Instance.GetCurrentAllUnlockCardBookIdList());
            foreach (var id in sorted)
            {
                if (!IsFestivalBook(id))
                {
                    return id;
                }
            }
            return autoBookId;''')
handbook=ROOT/'staged'/FILES[2];text=handbook.read_text(encoding='utf-8-sig');assert 'cardTemplate.TriggerListener' not in text,'Unexpected old3 present; inspect before removal'
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).parents[1]/'runtime/fix_prefab.py'),str(ROOT/'staged')],check=True)
case=Path(__file__).parent
inspection=json.loads((case/'inspection.json').read_text(encoding='utf-8'))
inspection['targets']+= [str(REPO/p) for p in FILES if str(REPO/p) not in inspection['targets']]
inspection['references'].append(str(ROOT/'baseline.json'))
inspection['nodes'].append({'path':'Shared UICardBookHandbook/Content/Page/GridViewport/Grid/Slot/Card','parent_chain':['UICardBookHandbook','Content','Page','GridViewport','Grid','Slot'],'layout_owner':'Existing prefab Slot/Grid unchanged; serialize nested component listener only. Entry changes are code routing only.','layout':{'source_prefab_guid':'46489831c31926e47b8a6689a94635a0','component':5064700587575075298,'own_listener':2370231362753562647,'new_override_fileID':9000000000000000001,'old3_in_baseline':False},'binding_review':'Current main baseline has no old OnLoad3; final state therefore already satisfies removal. Stage exact existing 17-line nested-instance listener override; do not copy full candidate prefab over B changes.'})
(case/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
save('overlay-plan.json',{'files':{p:{'before':hashlib.sha256((ROOT/'original'/p).read_bytes()).hexdigest(),'after':hashlib.sha256((ROOT/'staged'/p).read_bytes()).hexdigest()} for p in FILES},'handbook_old3_already_absent':True})
print('staged exact authorized overlay; main untouched; inspection extended')
