"""Check reconstructed LuaJIT condition/list branches without executing game bytecode."""
import hashlib
import json
from datetime import datetime
from pathlib import Path
from police_probe import BASE, table, language

OUT=Path(__file__).resolve().parent.parent/'PoliceChief'
code_dir=BASE/'code'
def code(name):return (code_dir/(name+'.decompiled.lua')).read_text(encoding='utf-8')
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
const=code('ConditionConsts'); utils=code('ConditionUtils'); wrapper=code('SettingSkinTable')
window=code('ExteriorWindow'); exterior=code('Exterior')
assert 'ACTIVITY_IS_OPENING = 1204' in const
assert 'local function getActivityIsOpening(params)' in utils
assert 'startTime <= xyd.utils.time.getServerTime() and xyd.utils.time.getServerTime() <= endTime' in utils
assert '[ConditionType.ACTIVITY_IS_OPENING] = {' in utils
assert 'func = getActivityIsOpening,\n\t\tcompare = CompareFuncType.EQUAL' in utils
assert 'ConditionValuePositionCache[conditionType] = #conditionParams' in utils
assert 'ConditionUtils.checkConditionsMeet3(row:condition_type(), row:condition())' in wrapper
assert 'return self:getRowValue(tableId, "is_show_unlock", 1) == 1' in wrapper
branch='ExteriorModel:isOwned(id) or ExteriorModel:canUnlock(id) or SettingSkinTable:isConditionMeet(id) and SettingSkinTable:isShowUnlock(id)'
assert branch in window
assert 'xyd.models.backpack:getItemNum(itemId) > 0' in exterior
assert 'xyd.getServerTime() < info[tableId].endTime' in exterior
assert 'local BACKEND_PERMANENT_TIME = 4102329599.0' in exterior
assert 'endTime == MAX_INT32' in exterior
skins=table('setting_skin'); acts=table('activity'); lang=language()
for key in ['20009','60002']:
    assert skins[key]['condition_type']=='1204' and skins[key]['condition']=='10129;1'
    assert skins[key]['is_show_unlock']=='1'
assert lang[acts['10129']['text_title']]=='Pumpkin Chase'
asm_const=(code_dir/'ConditionConsts.asm.txt').read_text(encoding='utf-8-sig')
asm_utils=(code_dir/'ConditionUtils.asm.txt').read_text(encoding='utf-8-sig')
assert '[ACTIVITY_IS_OPENING] = 1204' in asm_const
assert 'startTime > xyd.utils.time.getServerTime' in asm_utils and 'xyd.utils.time.getServerTime > endTime' in asm_utils
tool_zip=Path('D:/gamelab_cache/tools/luajit-decompiler-master.zip')
files=[]
for name in ['ConditionConsts','ConditionUtils','SettingSkinTable','ExteriorWindow','Exterior','Tables','TablesConfig','PayUtils']:
    raw=code_dir/(name+'.lua'); derived=code_dir/(name+'.decompiled.lua')
    assert raw.read_bytes().startswith(b'\x1bLJ\x02')
    files.append({'source':str(raw),'source_sha256':digest(raw),'derived':str(derived),'derived_sha256':digest(derived)})
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
    'scope':'reconstructed static LuaJIT2.1; no game code execution or runtime assertion',
    'tool':{'source':'https://github.com/Dr-MTN/luajit-decompiler','zip':str(tool_zip),'zip_sha256':digest(tool_zip),
            'command':'python -X utf8 main.py --file SOURCE --output DERIVED; --asm for constant/time-branch cross-check',
            'limits':'prototype decompiler, reconstructed branches only; original bytecode retained'},
    'files':files,'skin_rows':[skins[k] for k in ['20009','60002']],
    'activity10129':acts['10129'],'activity_name':'Pumpkin Chase',
    'condition_semantics':'first parameter10129 selects activity; empty value_position uses last parameter1; EQUAL compares active interval result to1',
    'list_expression':branch,
    'list_rule':'owned OR holding any unlock item OR (condition passes AND is_show_unlock1)',
    'limitations':['list inclusion is not server unlock/equip authority or a proof of actual player ownership',
                  'condition does not establish permanent-item expiry after festival; other gates/patches may exist',
                  'PayUtils routes regional payment options; 30000 points to cash conversion still unresolved',
                  'no independent binding of these lua_src files to the currently running client/hotfix']}
(OUT/'exterior_condition_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','condition1204':'activity interval','activity':10129,'owned_or_item_bypasses_list_condition':True,'cash_conversion_resolved':False},ensure_ascii=False))
