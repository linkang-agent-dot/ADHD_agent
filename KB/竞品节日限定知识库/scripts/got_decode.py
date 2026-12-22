"""Decode GoT static protobufs using this APK's Cpp2IL ProtoMember schema.

Unknown fields remain tagged raw data. Missing fields are not filled with guesses.
Does not execute game code or make any requests.
"""
import argparse
import json
import re
import struct
import zipfile
from pathlib import Path

BASE = Path('D:/gamelab_cache/game_of_thrones/probe_20261116')
SCHEMA = BASE / 'cpp2il_schema/DiffableCs'

def varint(data, pos):
    value = shift = 0
    while True:
        b = data[pos]; pos += 1
        value |= (b & 127) << shift
        if not b & 128:
            return value, pos
        shift += 7
        if shift > 70:
            raise ValueError('invalid varint')

def wire(data):
    pos = 0; result = []
    while pos < len(data):
        tag, pos = varint(data, pos); field, kind = tag >> 3, tag & 7
        if not field:
            raise ValueError('zero field')
        if kind == 0:
            value, pos = varint(data, pos)
        elif kind in (1, 5):
            size = 8 if kind == 1 else 4
            value = data[pos:pos+size]; pos += size
            if len(value) != size:
                raise ValueError('truncated fixed')
        elif kind == 2:
            size, pos = varint(data, pos)
            value = data[pos:pos+size]; pos += size
            if len(value) != size:
                raise ValueError('truncated length')
        else:
            raise ValueError('unsupported wire type ' + str(kind))
        result.append((field, kind, value))
    return result

def schemas():
    result = {}
    # Restrict to game models, not 90k system/platform declarations.
    for path in (SCHEMA/'Jupiter.Data.Models/GameShared').rglob('*.cs'):
        text = path.read_text(encoding='utf-8-sig')
        members = {}
        for match in re.finditer(r'\[ProtoMember\((\d+)[^\n]*\)\]((?:\s*\[[^\n]*\])*)\s*public\s+(?:override\s+)?([^\n]+?)\s+(\w+)\s*\n\s*\{', text):
            members[int(match[1])] = {'name':match[4], 'type':match[3], 'attributes':match[2].strip()}
        surrogate = re.search(r'\[ProtoContract\([^\n]*Surrogate = typeof\((\w+)\)',text)
        result[path.stem] = {'path':str(path), 'members':members,
            'surrogate':surrogate[1] if surrogate else None}
    # DataID is serialized through the separately annotated surrogate.
    result['DataID'] = {'path':str(SCHEMA/'Turbine.Game.Data/Turbine/GameData/Proto/DataID.cs'),
        'members':{1:{'name':'ID','type':'long','attributes':''},2:{'name':'Name','type':'string','attributes':''}}}
    return result

SCHEMAS = schemas()

def raw(kind, value):
    if kind == 0:
        return value
    if kind in (1,5):
        return {'wire':kind,'hex':value.hex()}
    try:
        text = value.decode('utf-8')
        if all(c.isprintable() or c in '\n\t\r' for c in text):
            return {'wire':kind,'text':text}
    except UnicodeDecodeError:
        pass
    return {'wire':kind,'hex':value.hex()}

def value_of(kind, value, typ):
    if typ.startswith('List<'):
        typ = typ[5:-1]
    surrogate = SCHEMAS.get(typ,{}).get('surrogate')
    if surrogate and surrogate != typ:
        typ = surrogate
    if typ.startswith('Nullable<'):
        typ = {'Int64':'long','Int32':'int','Double':'double','Single':'float'}.get(typ[9:-1],typ[9:-1])
    if typ == 'string' and kind == 2:
        return value.decode('utf-8')
    if typ in ('double','float') and kind in (1,5):
        return struct.unpack('<d' if kind == 1 else '<f',value)[0]
    if kind == 0:
        if typ == 'bool': return bool(value)
        if typ in ('int','long') and value >= 2**63: return value - 2**64
        return value
    if kind in (1,5) and typ in ('long','ulong','int','uint'):
        return int.from_bytes(value,'little',signed=typ in ('long','int'))
    if kind == 2 and typ in SCHEMAS:
        return decode(value,typ)
    return raw(kind,value)

def decode(data, typ):
    result = {}; members = SCHEMAS.get(typ,{}).get('members',{})
    for field, kind, value in wire(data):
        info = members.get(field)
        key = info['name'] if info else 'unknown_' + str(field)
        item = value_of(kind,value,info['type']) if info else raw(kind,value)
        if info and info['type'].startswith('List<'):
            result.setdefault(key,[]).append(item)
        elif key in result:
            result[key] = {'repeated_values':[result[key],item]}
        else:
            result[key] = item
    return result

def table(data, typ):
    if typ == 'Progression':
        return progression_table(data)
    result = []
    for field, kind, value in wire(data):
        if field != 1 or kind != 2:
            raise ValueError('unexpected table envelope')
        row = {}
        for f,k,v in wire(value):
            if f == 1 and k == 2: row['DID'] = decode(v,'DataID')
            elif f == 2 and k == 2: row['Object'] = decode(v,typ)
            else: row['unknown_'+str(f)] = raw(k,v)
        result.append(row)
    return result

def progression_table(data):
    """Non-surrogate dictionary form declared by StaticDataObjectTable<T>.

    StaticDataObject tag1000 -> Progression tags1001..1005 -> List<T> tag2.
    Keep list positions; do not assign business threshold/index semantics.
    """
    result = []
    value_types = {1001:'long',1002:'double',1003:'string',1004:'int',1005:'float'}
    for field,kind,value in wire(data):
        if field == 1000:
            continue  # table subtype marker, not a data row
        if field != 1 or kind != 2:
            raise ValueError('unexpected progression table field')
        row = {}
        for f,k,v in wire(value):
            if f == 1 and k == 0:
                row['dictionary_key'] = v if v < 2**63 else v-2**64
            elif f == 2 and k == 2:
                for pf,pk,pv in wire(v):
                    if pf == 1 and pk == 2:
                        row['DID'] = decode(pv,'DataID')
                    elif pf == 1000 and pk == 2:
                        for sf,sk,sv in wire(pv):
                            if sf not in value_types or sk != 2:
                                raise ValueError('unknown progression subtype')
                            typ = value_types[sf]; entries = []
                            for ef,ek,ev in wire(sv):
                                if ef != 2:
                                    raise ValueError('unknown progression entry')
                                entries.append(value_of(ek,ev,typ))
                            row['Object'] = {'EntryType':typ,'Entries':entries}
                    else:
                        row['unknown_'+str(pf)] = raw(pk,pv)
            else:
                raise ValueError('unexpected progression dictionary field')
        result.append(row)
    return result

def main():
    ap = argparse.ArgumentParser(__doc__)
    ap.add_argument('table', help='Exact nested ZIP entry')
    ap.add_argument('type', help='Cpp2IL model type, e.g. COGData')
    args = ap.parse_args()
    with zipfile.ZipFile(BASE/'Resources.zip') as z:
        data = z.read(args.table)
    out = BASE/'decoded'; out.mkdir(exist_ok=True)
    rows = table(data,args.type)
    path = out/(Path(args.table).stem+'.json')
    path.write_text(json.dumps({'source':args.table,'model':args.type,'schema':SCHEMAS.get(args.type),'rows':rows},ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'output':str(path),'rows':len(rows),'model':args.type,'fields':SCHEMAS.get(args.type,{}).get('members',{})},ensure_ascii=False))

if __name__ == '__main__':
    main()
