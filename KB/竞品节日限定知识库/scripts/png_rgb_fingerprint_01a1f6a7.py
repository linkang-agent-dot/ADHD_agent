"""PNG RGB8/RGBA8 pixel fingerprint, independent of PNG compressor/container metadata."""
import hashlib,struct,zlib
def fingerprint(raw,crop=None):
 assert raw.startswith(b'\x89PNG\r\n\x1a\n');p=8;parts=[]
 while p<len(raw):
  n=struct.unpack_from('>I',raw,p)[0];kind=raw[p+4:p+8];data=raw[p+8:p+8+n];assert zlib.crc32(kind+data)&0xffffffff==struct.unpack_from('>I',raw,p+8+n)[0];p+=12+n
  if kind==b'IHDR':w,h,depth,color,_,_,interlace=struct.unpack('>IIBBBBB',data);assert depth==8 and color in [2,6] and interlace==0
  if kind==b'IDAT':parts.append(data)
  if kind==b'IEND':break
 stream=zlib.decompress(b''.join(parts));bpp=3 if color==2 else 4;stride=w*bpp;previous=bytearray(stride);offset=0;digest=hashlib.sha256()
 def paeth(a,b,c):
  v=a+b-c;pa,pb,pc=abs(v-a),abs(v-b),abs(v-c);return a if pa<=pb and pa<=pc else b if pb<=pc else c
 if crop is None:crop=[0,0,w,h]
 x0,y0,x1,y1=crop;assert 0<=x0<x1<=w and 0<=y0<y1<=h
 for y in range(h):
  mode=stream[offset];offset+=1;row=bytearray(stream[offset:offset+stride]);offset+=stride
  for i in range(stride):
   a=row[i-bpp] if i>=bpp else 0;b=previous[i];c=previous[i-bpp] if i>=bpp else 0
   if mode==1:row[i]=(row[i]+a)&255
   elif mode==2:row[i]=(row[i]+b)&255
   elif mode==3:row[i]=(row[i]+((a+b)//2))&255
   elif mode==4:row[i]=(row[i]+paeth(a,b,c))&255
   else:assert mode==0
  if y0<=y<y1:digest.update(row[x0*3:x1*3] if bpp==3 else bytes(v for j in range(x0*4,x1*4,4) for v in row[j:j+3]))
  previous=row
 return {'width':x1-x0,'height':y1-y0,'RGB_SHA256':digest.hexdigest()}
