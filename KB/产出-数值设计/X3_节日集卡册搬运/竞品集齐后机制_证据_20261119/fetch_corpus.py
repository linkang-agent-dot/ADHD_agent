"""Read existing gamelab text only. Never downloads APKs or writes gamelab."""
import concurrent.futures,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE='https://gamelab.tap4fun.com'
KEY=os.environ['GAMELAB_APP_KEY']
GAMES=['wos','last_war','State_of_Survival','Top-Force','puzzles_and_survival','kinshot','age_of_origins']
def get(url,params=None):
    args=['curl.exe','-fsS','--max-time','90','-H','Authorization: Bearer '+KEY]
    if params:
        args+=['-G']
        for k,v in params.items():args+=['--data-urlencode',k+'='+v]
    return subprocess.check_output(args+[BASE+url])
def run(game):
    out=ROOT/game;out.mkdir(exist_ok=True)
    root=json.loads(get('/api/projects/'+game+'/entries'))
    (out/'root_entries.json').write_text(json.dumps(root,ensure_ascii=False,indent=2),encoding='utf-8')
    dirs=[r['name'] for r in root.get('items',[]) if r.get('dir')]
    if 'game_text' not in dirs:return {'game':game,'directories':dirs,'status':'no game_text'}
    entries=json.loads(get('/api/projects/'+game+'/entries',{'path':'game_text'}))
    (out/'game_text_entries.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf-8')
    files=[r for r in entries.get('items',[]) if not r.get('dir') and 'corpus' in r['name']]
    chosen=next((r for r in files if r['name']=='corpus_en_zh.jsonl'),None)
    if not chosen:return {'game':game,'status':'no standard corpus','files':[r['name'] for r in entries.get('items',[])]}
    raw=get(chosen['url']);(out/chosen['name']).write_bytes(raw)
    return {'game':game,'status':'downloaded existing text','bytes':len(raw),'path':str(out/chosen['name'])}
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for game,result in zip(GAMES,pool.map(run,GAMES)):print(json.dumps(result,ensure_ascii=False),flush=True)
