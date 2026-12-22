"""Small RGB8 PNG diagnostic: flag a frame dominated by the engine magenta error color."""
import struct,zlib
def inspect(raw):
    assert raw.startswith(b'\x89PNG\r\n\x1a\n');p=8;parts=[];width=height=0
    while p<len(raw):
        n=struct.unpack_from('>I',raw,p)[0];kind=raw[p+4:p+8];data=raw[p+8:p+8+n];assert zlib.crc32(kind+data)&0xffffffff==struct.unpack_from('>I',raw,p+8+n)[0];p+=12+n
        if kind==b'IHDR':width,height,depth,color,_,_,interlace=struct.unpack('>IIBBBBB',data);assert depth==8 and color==2 and interlace==0
        if kind==b'IDAT':parts.append(data)
        if kind==b'IEND':break
    stream=zlib.decompress(b''.join(parts));stride=width*3;previous=bytearray(stride);offset=0;magenta=foreground=0;corner=None
    def paeth(a,b,c):
        v=a+b-c;pa,pb,pc=abs(v-a),abs(v-b),abs(v-c)
        return a if pa<=pb and pa<=pc else b if pb<=pc else c
    for y in range(height):
        mode=stream[offset];offset+=1;row=bytearray(stream[offset:offset+stride]);offset+=stride
        for i in range(stride):
            a=row[i-3] if i>=3 else 0;b=previous[i];c=previous[i-3] if i>=3 else 0
            if mode==1:row[i]=(row[i]+a)&255
            elif mode==2:row[i]=(row[i]+b)&255
            elif mode==3:row[i]=(row[i]+((a+b)//2))&255
            elif mode==4:row[i]=(row[i]+paeth(a,b,c))&255
            else:assert mode==0
        if corner is None:corner=tuple(row[:3])
        for i in range(0,stride,3):
            rgb=tuple(row[i:i+3]);magenta+=rgb==(255,0,255);foreground+=sum(abs(rgb[j]-corner[j]) for j in range(3))>15
        previous=row
    ratio=magenta/max(1,foreground)
    return {'width':width,'height':height,'exact_error_magenta_pixels':magenta,'foreground_pixels':foreground,'error_magenta_foreground_ratio':ratio,
            'flag_engine_error_magenta':magenta/(width*height)>.03 and ratio>.75,'scope':'diagnostic flag; final acceptance still requires visual review'}
