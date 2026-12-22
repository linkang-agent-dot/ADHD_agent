from gr import W,raw
from check import files,compare,Image,np,cv2,Path
import sys
keys=['door','wall','floor','paper','slab','roll','house','pack','bg','invite']
def fit(n):
 i=keys.index(n)
 im=Image.open(raw('cut'+n if i in [4,5,6,7,9] else n))
 if i in [4,5,6,7,9]:
    assert 'A' in im.getbands()
    size=(368,260) if n=='pack' else (256,256)
    dest=Image.new('RGBA',size)
    a=im.getchannel('A').point(lambda t:255 if t>15 else 0)
    im=im.convert('RGBA').crop(a.getbbox())
    im.thumbnail((size[0]-10,size[1]-10),Image.Resampling.LANCZOS)
    dest.alpha_composite(im,((size[0]-im.width)//2,(size[1]-im.height)//2))
 elif n=='bg':
    dest=im.convert('RGB').resize((540,960),Image.Resampling.LANCZOS)
 else:
    dest=im.convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS)
    if i<2:dest.save(W/(n+'_source.png'))
    else:
        b=np.asarray(dest).astype(float)
        for axis in [0,1]:
            b=b.swapaxes(0,axis)
            width=14 if n=='floor' else 18
            edge=(b[:width]+b[:-width-1:-1])*.5
            w=(.5+.5*np.cos(np.linspace(0,np.pi,width)))[:,None,None]
            for band in [b[:width],b[:-width-1:-1]]:band[:]=band*(1-w)+edge*w
            b=b.swapaxes(0,axis)
        dest=Image.fromarray(np.rint(b).astype('uint8'))
 dest.save(files[i])
 if i<2:compare(i)
if __name__=='__main__':
 for n in sys.argv[1:]:fit(n)
