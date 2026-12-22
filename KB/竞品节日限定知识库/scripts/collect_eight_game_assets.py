"""Read complete model catalogs and small image indexes for the eight user-selected games."""
import argparse,json,math,subprocess,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
READER=Path(__file__).with_name('gamelab_ui_read.py')
GAMES=['wos','last_war','lastz','dark_war_survival','last_asylum','puzzles_and_survival','Top-Force','State_of_Survival']


def get(game,action,name,parse=True,**params):
    out=CACHE/game/name
    receipt=out.with_suffix(out.suffix+'.receipt.json')
    if out.is_file() and receipt.is_file():
        meta=json.loads(receipt.read_text(encoding='utf-8'))
        assert meta['http']==200 and meta['bytes']==out.stat().st_size,out
        return json.loads(out.read_text(encoding='utf-8')) if parse else out
    cmd=[sys.executable,'-X','utf8',str(READER),action,'--project',game,'--out',str(out),'--quiet']
    for k,v in params.items():cmd.extend(['--'+k.replace('_','-'),str(v)])
    run=subprocess.run(cmd,capture_output=True,encoding='utf-8',errors='replace')
    if run.returncode:raise RuntimeError(run.stdout[:1000]+run.stderr[:500])
    return json.loads(out.read_text(encoding='utf-8')) if parse else out


def models(game):
    first=get(game,'assets','models_p1.json',asset_type='3d_model',page=1)
    items=list(first['items'])
    total=first.get('total') or 0
    for n in range(2,math.ceil(total/(first.get('page_size') or 60))+1):
        items.extend(get(game,'assets',f'models_p{n}.json',asset_type='3d_model',page=n)['items'])
    assert len(items)==len({a['id'] for a in items})==total,(game,total,len(items))
    target=CACHE/game/'models_all.json'
    target.write_text(json.dumps({'total':total,'groups':first.get('groups',[]),'items':items},ensure_ascii=False),encoding='utf-8')
    print(json.dumps({'game':game,'model_catalog_rows':total,'groups':first.get('groups',[])},ensure_ascii=False),flush=True)


def image_index(game):
    root=get(game,'entries','root.json')
    if not any(x['name']=='art_index' and x['dir'] for x in root['items']):
        print(json.dumps({'game':game,'art_index':'not listed at root'}),flush=True)
        return
    index=get(game,'entries','art_index_entries.json',path='art_index')
    selected=[x for x in index['items'] if not x['dir'] and x['name'] in ['images.json','ngui_atlas.json','models.json','assets_index.csv','art_index.csv','export_manifest.json','export_manifest_atlas.json']]
    for row in selected:get(game,'download','art_index/'+row['name'],parse=False,url=row['url'])
    print(json.dumps({'game':game,'indexes':[r['name'] for r in selected]},ensure_ascii=False),flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('mode',choices=['models','image-index'])
    ap.add_argument('--games',nargs='+',default=GAMES,choices=GAMES)
    args=ap.parse_args()
    for game in args.games:(models if args.mode=='models' else image_index)(game)
