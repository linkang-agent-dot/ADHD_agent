"""Skin06 coordinate masks and inverse maps. All source pixels come from GRFal images."""
from finish import *
from scipy.interpolate import LinearNDInterpolator
def patch(dst,src,box,pairs):
    x,y,r,b=box
    yy,xx=np.mgrid[y:b,x:r]
    hull=[(i,j,i,j) for i,j in [(x,y),(r-1,y),(x,b-1),(r-1,b-1)]]
    hull.extend((i,j,i,j) for i in range(x+5,r-1,8) for j in [y,b-1])
    hull.extend((i,j,i,j) for j in range(y+5,b-1,8) for i in [x,r-1])
    pts=np.array(pairs+hull,float)
    delta=LinearNDInterpolator(pts[:,:2],pts[:,2:]-pts[:,:2],fill_value=0)(xx,yy)
    q=cv2.remap(src,(xx+delta[:,:,0]).astype('float32'),(yy+delta[:,:,1]).astype('float32'),cv2.INTER_CUBIC)
    mask=np.max(abs(delta),2)>.012
    dst[y:b,x:r][mask]=q[mask]
def fit_atlas(i):
    n=['door','wall'][i]
    src=np.array(Image.open(W/(n+'_source.png')))
    dst=src.copy()
    if i==0:
        patch(dst,src,(14,751,302,999),[(x,y,s,t) for x,s in [(31,33),(46,46),(117,117),(154,154),(207,211),(229,232),(256,260),(274,284)] for y,t in [(780,775),(802,801),(831,831),(875,876),(919,919),(948,949),(969,976)]])
        # Silhouettes traced from the two upside-down Skin06 pennants.
        patch(dst,src,(630,388,805,509),[(642,398,644,400),(677,418,677,417),(713,399,714,408),(642,429,641,430),(712,427,713,431),(636,453,636,453),(715,453,715,453),(636,498,636,501),(677,498,677,488),(716,498,715,501),(722,399,722,410),(759,421,759,423),(798,398,797,411),(723,438,722,438),(759,452,759,452),(796,439,796,439),(723,500,723,501),(759,500,759,489),(798,500,797,502)])
        patch(dst,src,(917,423,1023,541),[(925,435,929,432),(1015,435,1015,432),(927,532,928,537),(971,513,971,512),(1014,532,1014,537)])
    else:
        for y,cy in [(112,113),(376,377),(638,639),(899,898)]:
            patch(dst,src,(14,y-99,238,y+99),[(x,y+h,u,cy+h) for x,u in [(35,24),(51,43),(75,71),(105,105),(139,137),(165,162),(217,216),(228,229)] for h in [-73,-41,0,41,73]])
        patch(dst,src,(923,296,1023,431),[(971,318,972,306),(925,419,925,421),(1011,419,1022,422),(971,385,971,385)])
        patch(dst,src,(649,204,814,347),[(654,330,654,335),(752,329,756,336),(704,225,703,219),(714,216,711,215),(804,214,805,215),(760,321,759,331),(704,294,704,294),(757,249,757,249)])
    Image.fromarray(dst).save(files[i])
    print(n,'pixels remapped',np.any(src!=dst,2).sum())
    compare(i)
for i in [0,1]:fit_atlas(i)
