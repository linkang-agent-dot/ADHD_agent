"""Validate the bounded DarkWar static loader trace, keeping runtime selection open."""
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
from lua54_static import Reader, OPS

BASE=Path('D:/gamelab_cache/dark_war_survival/source_trace_20261117')
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'DarkWar'

def parse(name):
    r=Reader((BASE/name).read_bytes());p=r.proto();assert r.i==len(r.b)
    return p

def instructions(p):
    result=[(pc+1,p['lines'][pc],OPS[w&127]) for pc,w in enumerate(p['code'])]
    for child in p['children']:result.extend(instructions(child))
    return result

global_code=parse('game_global_extracted/Global.bytes')
reference=(Path('D:/gamelab_cache/dark_war_survival/probe_20261116/code/Global.lst')).read_text(encoding='utf-8')
expected=[(int(a),int(b),c) for a,b,c in re.findall(r'^\s*(\d+)\s+\[(\d+)\]\s+([A-Z0-9]+)',reference,re.M)]
actual=instructions(global_code)
assert actual==expected,'parser differs from independently exported luac listing'
local=parse('sdk_common_extracted/LocalController.bytes')
assert local['source'].endswith('/SlgEngine/Main/LuaScripts/Common/LocalController.lua')
assert len(local['children'])==47
init,load,get_table,visit,get_data=[local['children'][i] for i in [2,15,17,24,39]]
assert 'LuaDatatable.' in init['constants'] and 'xmlPath' in init['constants']
assert 'require' in load['children'][0]['constants']
assert 'xmlPath' in load['children'][0]['constants']
assert 'getTable' in visit['constants'] and 'getValue' in get_data['constants']
assert 'LoadTable' in get_table['constants'] and get_table['upvalue_names'][1]=='ENABLE_ABTEST'
ab=local['children'][16]
assert {'CheckSwitch','ABtest_','abTest','_B','_b','_GM'}<=set(v for v in ab['constants'] if isinstance(v,str))
main=parse('datatable_c_extracted/chrismas_main.bytes')
assert '241713;1;1;1|241714;1;5;5|241715;1;10;10' in main['constants']
assert 'SlgEngine.Common.LocalController' in global_code['constants']
manifest=[]
for name in ['sdk_common.bundle','sdk_common55.bundle','datatable_c.bundle','game_global.bundle']:
    f=BASE/name;origin=json.loads(f.with_name(f.name+'.origin.json').read_text())
    manifest.append({'file':str(f),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),**origin})
(OUT/'source_trace_manifest.json').write_text(json.dumps({'sources':manifest,
    'scope':'selected inner ZIP member CRC checked; parent APK/XAPK not fully downloaded or hashed'},ensure_ascii=False,indent=2),encoding='utf-8')
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS_WITH_GAPS',
    'parser_crosscheck':{'reference':'probe_20261116/code/Global.lst','matching_instructions':len(actual),
        'checks':'all source-line/opcode/PC tuples, recursive prototypes; all chunk bytes consumed'},
    'observations':[
        {'file':'Global.lua','line':139,'fact':'requires SlgEngine.Common.LocalController'},
        {'file':'LocalController.lua','line':56,'fact':'5.4 module initializes xmlPath to LuaDatatable.'},
        {'file':'LocalController.lua','line':433,'fact':'visitTable calls getTable'},
        {'file':'LocalController.lua','line':767,'fact':'GetTableData calls instance.getValue'},
        {'file':'LocalController.lua','line':335,'fact':'uncached getTable calls LoadTable, with conditional AB name selection'},
        {'file':'LocalController.lua','line':257,'fact':'LoadTable requires xmlPath concatenated with table name'},
        {'file':'LocalController.lua','line':278,'fact':'AB selector reads DataConfig switch, player abTest and optional GM paths'}],
    'raw_table_anchor':'selected datatable C bundle contains chrismas_main and chrismas_tree; main has the datatable material string',
    'limitations':[
        '5.4 loader path established; matching 5.5 LocalController extracted but not fully disassembled or claimed equivalent',
        'no live player AB state, effective hotfix, complete module override audit, or server reward payload',
        'Net/Msgs embedded tables remain a separate source; this trace does not prove their effective use or disuse',
        'no upgrade-cost sum, donation output, gift price, ROI, odds or server-award conclusion']}
(OUT/'source_trace_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':proof['result'],'parser_matching_instructions':len(actual),'bundle_sources':len(manifest),
    'bundle_bytes':sum(r['bytes'] for r in manifest)},ensure_ascii=False))
