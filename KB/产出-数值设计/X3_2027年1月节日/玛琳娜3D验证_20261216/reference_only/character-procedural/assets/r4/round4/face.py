"""Continuous cranial shell with different controls for brow, eye seat, malar pad and chin."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from geometry import gauss, ease, front_depth, unit
from sculpt import sculpt_ear
from sections import WIDTH, LEAD, REAR
from eyes import ocular, make_eye, opening

def pt(x,h,z):
    return np.stack(np.broadcast_arrays(x,1680.-np.asarray(h),z),axis=-1)

# A low-frequency shell through the wide orbital arc down to the cheek.
# No camera-dependent geometry. The local seat is inset separately below.
ALPHA=np.array([0,6.5,12.5,16,21,25,29,34.2,39,44.5,49.5,53.5,56.7,60.5,64,67.5,70.2])
PHI=np.arcsin(ALPHA/70.2)
ARC=np.array([
#   h     z0    ...                     z34.2                                            side
 [110,  93.1,92.7,91.2,89.6,87.1,84.7,82.1,78.5,75.2,71.1,66.9,62.5,58.7,53.6,47.7,38.3,11.0],
 [132,  95.4,94.7,92.6,90.6,87.5,84.6,81.8,78.5,75.6,72.1,68.2,64.0,60.1,54.9,48.6,39.0,13.0],
 [150,  96.4,95.3,92.9,90.7,87.1,84.4,81.9,78.9,76.2,72.5,68.4,64.2,60.2,55.0,48.6,39.6,15.0],
 [164,  95.4,94.3,91.2,88.0,83.8,81.0,78.8,76.3,73.5,70.4,66.2,62.8,59.6,55.6,49.4,39.7,17.0],
 [172,  97.1,95.0,90.8,87.4,83.4,80.7,78.5,76.1,73.9,70.5,66.5,63.0,59.8,55.6,49.0,39.8,20.0],
 [182, 101.0,97.3,92.4,88.3,84.1,81.5,79.2,77.0,74.8,71.6,67.5,63.6,60.5,56.3,49.9,40.8,23.0],
 [191, 107.7,102.,95.5,91.8,87.9,85.3,83.2,80.6,78.4,75.2,71.8,68.3,65.1,60.9,54.7,45.8,30.0],
 [201, 113.7,108.,100.,96.6,93.0,90.6,88.4,86.3,84.3,81.3,77.5,73.7,70.5,66.0,60.3,53.0,40.0],
 [211, 106.4,103.,99.0,96.8,94.2,92.4,90.6,88.7,86.7,84.1,81.0,78.1,75.0,71.2,66.5,60.0,49.2]])
ARC_CURVE=PchipInterpolator(ARC[:,0],ARC[:,1:])
SIDE_CURVE=PchipInterpolator([39,52,83,110,132,150,164,172,182,191,197,201,206,211,220,228,238,249,256.7],
                         [10,13,13,11,13,15,17,20,23,30,36,40,45,49.2,53.4,57.6,63.8,72,81.1])
PLANE=PchipInterpolator([202.,211.,217.,223.,227.,232.,238.,243.,250.,254.,256.7],
                         [97.,96.,95.,94.1,93.1,92.,91.1,90.1,88.5,87.5,81.1])

def section_samples(index):
    # Local sampling, no propagation of tiny lip loops to the temporal surface.
    if index==0:
        return [v for v in LEAD if 132<=v<=239]
    if index==len(ALPHA)-1:
        return [v for v in WIDTH if 132<=v<=239]
    if index==len(ALPHA)+3:
        return [132]+[v for v in REAR if 145<v<=239]
    if index>=len(ALPHA):
        return [132,159,181,191,197.1,201.5,208,221,232,239]
    if index==1:
        return [132,152,166,176,181,186,191,194.5,198.3,201.5,208,214,218.6,222.5,
                224,226.1,228.8,232,235,239]
    if index==2:
        return [132,152,159,166,172,181,191,198.3,208,214,221,226.1,232,239]
    if index>=14:
        return [132,152,166,176,185,191,201.5,208,218.6,224,232,239]
    if index>=12:
        return [132,150,157,162,166,169,173,181,188,193,201.5,211,218.6,224,232,239]
    x=ALPHA[index]
    u,b=opening(np.array([x]))
    a=float(u[0]); d=float(b[0])
    common=[132,150,a-4.,a,d,d+3.6,191,201.5,211,221,232,239]
    if index>3: common+=[(a+d)*.5]
    if index in (3,4): common+=[163,186,198.3,226.1]
    if index in (6,8,10):common+=[195.5,216.6,226.1,236.5]
    if index in (5,7,9,11):common+=[224]
    return sorted(set(common))

def skull(m,p):
    sec=np.asarray(p['sections'])
    controls=PchipInterpolator(sec[:,0],sec[:,1:])
    keys=p['surface']
    angles=list(PHI)+list(np.deg2rad([107.,127.,150.,180.]))
    from topology import layout
    h,a,idx,faces=layout(angles,section_samples)
    c=np.cos(a)
    w,rear,front=controls(h).T
    x=np.sin(a)*w
    side=SIDE_CURVE(h)
    # Split the front and under-plane at the widest point. Both meet with
    # a vertical tangent. The posterior lift is free of the leading profile.
    q=abs(x)
    central=PLANE(np.maximum(202.,h))
    lip=(front-central)*ease(h,202,215)*ease(h,256.,247)
    base=front-lip
    z=side+np.where(c<0,(side-rear)*c,(base-side)*c)
    z+=lip*gauss(q,0.,keys['lip_radius'])*ease(c,.18,.63)
    # Soft front chamfer and small adjustment of the submental fullness.
    z+=keys['chin_plane']*gauss(h,239.,9.)*np.sin(2*a)**2*ease(c,-.12,.32)
    z-=keys['submental']*gauss(h,240.,9.)*np.sin(2*a)**2*ease(c,.05,-.6)
    # Use normalized meridians through the brow and cheek. Limit the nose
    # contribution to inner meridians so it never propagates across the orbit.
    arc=ARC_CURVE(np.clip(h,110,211))
    arc=arc[np.arange(len(a)),np.minimum(idx,len(ALPHA)-1)]
    crown=(h==110.)&(c>0)
    arc[crown]=np.interp(np.arccos(c[crown]),PHI,ARC[0,1:])
    arc+=(front-ARC_CURVE(np.clip(h,110,211))[:,0])*gauss(q,0.,8.)
    arc+=keys['malar']*gauss(q,39.,13.)*gauss(h,194.,10.)
    # Reduce the overhang of the brow, smooth the approach to the malar pad
    # and roll into the orbital floor on a broader span than a punched socket.
    taper=np.interp(h,[83,110,132,150,157,163,174,181,191,201,211,224],
                     [0.,5.95,6.06,5.14,2.82,1.1,.15,1.,3.15,4.72,4.28,0.])
    arc-=taper*gauss(q,55.,15.)
    arc-=np.interp(h,[83,110,132,150,159,166,172,176,181],[0.,5.8,3.9,2.3,.7,-.6,-.45,-.1,0.])*gauss(q,12.,24.)
    arc+=keys['brow']*gauss(q,34.,17.)*gauss(h,144.,14.)
    arc+=keys['temple']*gauss(q,59.,8.)*gauss(h,169.,16.)
    blend=ease(h,83,110)*ease(h,224,211)*(c>1.e-6)
    z+=blend*(arc-z)
    # Seat under the cornea, the return and its physical cover. The orbital
    # floor has no radiometric or silhouette-derived near-bridge limit.
    top,bot=opening(q)
    need=ocular(q,h,p['eye'])-keys['bed_clearance']
    join=ease(q,8.,15.6)*ease(q,65.,56.)*ease(c,.13,.4)
    join*=ease(h,top-13.,top-2.8)*ease(h,bot+13.,bot+1.8)
    z-=np.maximum(0.,z-need)*join
    z-=2.95*gauss(q,64.,4.1)*gauss(h,165.,10.)*ease(c,.12,.42)
    z+=.53*gauss(q,57.,3.2)*gauss(h,169.,3.25)*ease(c,.12,.42)
    # Preserve all four exact support chains, including the measured tip.
    z[idx==0]=front[idx==0]-np.interp(h[idx==0],[83,110,132,150,159,166,172,176,181],
        [0.,5.8,3.9,2.0,.7,-.6,-.45,-.1,0.])
    z[idx==len(angles)-1]=rear[idx==len(angles)-1]
    x[idx==len(angles)-1]=0.
    # A rising bridge and a rounded medial rim, anchored to the observed
    # start of the nasal trace. Avoid a flat brow-to-nose chord.
    bridge_h=[110,132,145,152,159,166,172,176,181,186,191]
    for i,depths in enumerate([
        [87.3,92.3,95.35,96.75,97.61,98.14,98.59,99.12,100.34,103.19,107.92],
        [86.65,91.60,94.49,95.82,96.87,97.27,97.20,97.38,98.10,99.62,102.],
        [85.2,89.95,92.36,93.58,94.05,94.36,93.24,91.03,92.28,94.76,97.],
        [84.,88.,90.33,91.74,90.96,90.63,88.64,85.04,87.83,89.74,92.]]):
        here=(idx==i)&(h>=132)&(h<191)
        if not i:here&=h<181
        z[here]=PchipInterpolator(bridge_h,depths)(h[here])
    # Sweep the meridian toward the bridge at the inner canthus, so the
    # section rolls into the socket instead of folding abruptly at x=12.5.
    medial=(idx==2)&(h>=132)&(h<191)
    x[medial]-=np.sign(x[medial])*np.interp(h[medial],[132,152,159,166,172,181,191],
                                        [0,0,.13,.42,.88,1.33,0.])
    q=np.abs(x)
    z+=np.interp(q,[16,20,23.,27.,32.],[0,1.95,1.38,.51,0])*ease(h,129.,154.)*ease(h,173.,166.)*ease(z,62.,77.)
    z+=np.interp(q,[24.,32.,41.,47.,51.,55.],[0,.86,1.66,1.57,1.23,0.])*ease(h,141,156.)*ease(h,165.5,158.5)*ease(z,43.,59.)
    poles=pt([0,0],[39,256.7],[10,sec[-1,3]])
    v=np.vstack((pt(x,h,z),poles))
    uv=np.stack((.5+v[:,0]/166.,(1680.-v[:,1])/265.),1)
    obj=m.add('Face / continuous jaw and nose','face',v,faces,uv)
    x,y,z=obj.v.T
    h=1680.-y
    # Blended normals span both malar planes, with local nose and chin relief.
    normal=np.stack((x/82.,(y-1531.)/145.-.23*ease(h,229.,256.),(z-6.)/78.),1)
    mix=.38+.51*ease(z,14.,58.)*ease(h,111.,164.)
    mix-=.14*gauss(x,0.,7.)*gauss(h,202.,9.)
    mix*=1.-.77*ease(h,248.,256.7)
    obj.custom=(normal,mix[:,None])
    return obj

def portrait(m,p):
    obj=skull(m,p)
    for s,side in ((1,'L'),(-1,'R')):
        sculpt_ear(m,p['preserved'],s,side)
    m.set_group('expression','head',4)
    for s,side in ((-1,'R'),(1,'L')):
        make_eye(m,obj,p['eye'],s,side)
    xs=np.array([-13.3,-11.7,-9.,-5.,0,5.,9.,11.7,13.3])
    hs=226.55-.54*gauss(abs(xs),9.,4.7)+.09*gauss(xs,0,2)
    zs=front_depth(obj,xs,1680.-hs)+.35+.17*gauss(np.abs(xs),8.,3.)
    m.pipe('Mouth / lip line','mouth',pt(xs,hs,zs),[.10,.40,.43,.44,.465,.44,.43,.40,.10],n=3)
    xx=np.array([-.93,-.11,1.05]); hh=np.array([205.95,207.15,209.67])
    m.pipe('Nose / ink accent','mouth',pt(xx,hh,front_depth(obj,xx,1680.-hh)+.27),[.11,.55,.1],n=3)

