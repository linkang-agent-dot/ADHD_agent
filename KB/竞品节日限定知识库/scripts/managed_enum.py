"""Read enum constants from managed PE metadata lazily; never loads/executes the DLL."""
import argparse
import json
import re
import sys
from pathlib import Path

ap=argparse.ArgumentParser(__doc__);ap.add_argument('source',type=Path)
ap.add_argument('--match',required=True);ap.add_argument('--python-libs',type=Path,required=True)
ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
assert args.out.resolve().is_relative_to(Path('D:/gamelab_cache').resolve())
sys.path.insert(0,str(args.python_libs));import dnfile
pe=dnfile.dnPE(str(args.source),clr_lazy_load=True)
typedefs=pe.net.mdtables.TypeDef
selected=[]
for pos,t in enumerate(typedefs):
    if not re.search(args.match,str(t.TypeName),re.I):continue
    start=t.struct.FieldList_Index
    end=typedefs[pos+1].struct.FieldList_Index if pos+1<len(typedefs.rows) else len(pe.net.mdtables.Field.rows)+1
    selected.append((t,list(range(start,end))))
indices={i for t,fields in selected for i in fields}
constants={}
if pe.net.mdtables.Constant:
    for c in pe.net.mdtables.Constant:
        # HasConstant tag0=Field. Avoid Parent/FieldList properties: dnfile
        # resolves cross-table references by eagerly loading every CLR table.
        parent=c.struct.Parent_CodedIndex
        if parent&3 or parent>>2 not in indices:continue
        raw=c.Value.value
        constants[parent>>2]={'value':int.from_bytes(raw,'little',signed=c.Type in [4,6,8,10]),
            'element_type':c.Type,'raw':raw.hex()}
types=[]
for t,fields in selected:
    types.append({'namespace':str(t.TypeNamespace),'name':str(t.TypeName),
        'extends_coded_index':t.struct.Extends_CodedIndex,
        'fields':[{'name':str(pe.net.mdtables.Field[i-1].Name),**constants.get(i,{})} for i in fields]})
result={'source':str(args.source),'types':types,'limitation':'metadata only; source assembly build not independently bound to APK/table revision'}
args.out.parent.mkdir(exist_ok=True,parents=True)
args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'selected_types':len(types),'types':types[:4],'out':str(args.out)},ensure_ascii=False))
