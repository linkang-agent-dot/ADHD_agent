import hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).parent
manifest=json.loads((ROOT/'sources.json').read_text(encoding='utf-8'))
paths=['client/Assets/Res/UI/Prefab/CardBook/UICardBook.prefab',
       'client/Assets/Scripts/UI/CardBook/MiniGameCardItem.cs',
       'client/Assets/Scripts/UI/CardBook/MiniGameCardItem.cs.meta']
result={}
for branch,entry in manifest.items():
    data={}
    for path in paths:
        raw=subprocess.check_output(['git','-C','C:/x3-project','show',entry['sha']+':'+path])
        (ROOT/branch/Path(path).name).write_bytes(raw)
        data[Path(path).name]=raw.decode('utf-8-sig')
    guid=re.search(r'^guid: (\w+)',data['MiniGameCardItem.cs.meta'],re.M).group(1)
    text=data['UICardBook.prefab']
    docs={m.group(1):(m.group(0),text.count('\n',0,m.start())+1) for m in re.finditer(r'^--- !u!\d+ &(-?\d+)[^\n]*\n(?:(?!^--- !u!).*\n?)*',text,re.M)}
    cards=[]
    for fileid,(doc,line) in docs.items():
        if f'guid: {guid},' not in doc:continue
        listener=re.search(r'^  TriggerListener: \{fileID: (\d+)\}',doc,re.M)
        if not listener:continue
        target=listener.group(1)
        listener_doc,listener_line=docs.get(target,('',None))
        card_go=re.search(r'^  m_GameObject: \{fileID: (\d+)\}',doc,re.M)
        listener_go=re.search(r'^  m_GameObject: \{fileID: (\d+)\}',listener_doc,re.M)
        cards.append({'component':fileid,'line':line,'listener':target,'listener_line':listener_line,
          'same_game_object':bool(card_go and listener_go and card_go.group(1)==listener_go.group(1)),
          'listener_is_event_trigger': 'guid: 1da2a900e79078449848779d2f553a64,' in listener_doc})
    assert cards and all(x['listener']!='0' and x['listener_is_event_trigger'] for x in cards),cards
    result[branch]={'source_commit':entry['sha'],'prefab_sha256':hashlib.sha256((ROOT/branch/'UICardBook.prefab').read_bytes()).hexdigest(),'mini_game_card_script_guid':guid,'card_bindings':cards,'runtime_verified_this_round':False}
(ROOT/'原详情卡位绑定静态核实.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
