"""Extract standard UnityFS blocks without parsing SerializedFile metadata.

Useful when UnityFS compression is plain but the internal object metadata is protected.
Format reference: UnityPy files/BundleFile.py read_fs, helpers/CompressionHelper.py.
This only decompresses bytes; does not execute game scripts or claim object identities.
"""
import argparse
import io
import json
import lzma
import struct
import sys
from pathlib import Path

def cstr(stream):
    out = bytearray()
    while True:
        value = stream.read(1)
        if value == b'\0': return out.decode('utf-8')
        if not value: raise ValueError('unterminated string')
        out.extend(value)

def unpack(stream, fmt):
    size = struct.calcsize(fmt)
    data = stream.read(size)
    assert len(data) == size
    return struct.unpack(fmt,data)

def decompress(data, size, flags):
    assert size <= 512*1024*1024, 'Oversized block'
    mode = flags & 63
    if mode == 0: result = data
    elif mode in (2,3):
        import lz4.block
        result = lz4.block.decompress(data,uncompressed_size=size)
    elif mode == 1:
        # UnityFS uses raw LZMA properties plus payload, not a complete .xz file.
        prop = data[0]; lc = prop % 9; prop //= 9; lp = prop % 5; pb = prop // 5
        dictionary = int.from_bytes(data[1:5],'little')
        result = lzma.decompress(data[5:],format=lzma.FORMAT_RAW,
            filters=[{'id':lzma.FILTER_LZMA1,'dict_size':dictionary,'lc':lc,'lp':lp,'pb':pb}])
    else: raise ValueError('Unsupported compression '+str(mode))
    assert len(result) == size
    return result

def extract(source, output):
    data = source.read_bytes(); stream = io.BytesIO(data)
    signature = cstr(stream); assert signature == 'UnityFS'
    version, = unpack(stream,'>I')
    player = cstr(stream); engine = cstr(stream)
    full_size, compressed, uncompressed, flags = unpack(stream,'>QIII')
    assert full_size == len(data)
    # Scope deliberately excludes legacy UnityCN encryption-flag variants.
    engine_numbers = tuple(int(x) for x in engine.split('.')[:2])
    assert engine_numbers >= (2021,3), 'Only inspected modern UnityFS layout supported'
    if version >= 7: stream.seek((stream.tell()+15)//16*16)
    start = stream.tell()
    if flags & 128:
        stream.seek(len(data)-compressed)
        info_data = stream.read(compressed); stream.seek(start)
    else: info_data = stream.read(compressed)
    info = io.BytesIO(decompress(info_data,uncompressed,flags))
    info.read(16)
    count, = unpack(info,'>I')
    assert count < 100000
    blocks = [unpack(info,'>IIH') for _ in range(count)]
    nfiles, = unpack(info,'>I'); assert nfiles < 100000
    entries = []
    for _ in range(nfiles):
        offset,size,entry_flags = unpack(info,'>QQI')
        entries.append({'name':cstr(info),'offset':offset,'bytes':size,'flags':entry_flags})
    if flags & 512: stream.seek((stream.tell()+15)//16*16)
    output_data = bytearray()
    for usize,csize,bflags in blocks:
        output_data.extend(decompress(stream.read(csize),usize,bflags))
        assert len(output_data) <= 512*1024*1024
    output.mkdir(parents=True,exist_ok=True)
    for row in entries:
        # Bundle directory names may contain separators; encode one safe basename.
        target = output/(row['name'].replace('/','__').replace('\\','__'))
        assert target.resolve().is_relative_to(output.resolve())
        assert row['offset']+row['bytes'] <= len(output_data)
        payload = output_data[row['offset']:row['offset']+row['bytes']]
        if target.exists(): assert target.read_bytes() == payload
        else: target.write_bytes(payload)
        row['output'] = str(target)
    result = {'source':str(source),'signature':signature,'format':version,'engine':engine,
        'flags':flags,'blocks':len(blocks),'uncompressed_bytes':len(output_data),'entries':entries,
        'limitation':'decompression only; internal metadata and script encryption not bypassed'}
    (output/'ufs_index.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    return result

def main():
    ap = argparse.ArgumentParser(__doc__)
    ap.add_argument('source',type=Path)
    ap.add_argument('--out-dir',type=Path,required=True)
    ap.add_argument('--python-libs',type=Path)
    args = ap.parse_args()
    if args.python_libs: sys.path.insert(0,str(args.python_libs))
    assert args.out_dir.resolve().is_relative_to(Path('D:/gamelab_cache').resolve())
    print(json.dumps(extract(args.source,args.out_dir),ensure_ascii=False))

if __name__ == '__main__': main()
