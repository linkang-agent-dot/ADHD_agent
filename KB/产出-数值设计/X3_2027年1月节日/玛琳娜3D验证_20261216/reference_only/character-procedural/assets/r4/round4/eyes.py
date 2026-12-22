"""Fitted corneal caps, swept lid sections, tapered return strokes and independent orbital bed."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from geometry import ease,front_depth

LIDS=np.array([
# |x|, upper and lower h. Small radial offset between temporal and frontal closing points.
 [15.95,175.62,176.05],[18.8,172.92,177.95],[22.,170.25,179.95],[25.5,166.93,181.63],
 [29.5,164.86,182.9],[34.2,163.33,182.9],[39.,161.7,182.52],[44.,161.15,181.73],
 [48.5,161.23,179.76],[51.8,162.05,176.9],[54.35,163.35,173.3],[55.85,164.82,171.6],
 [56.75,168.77,169.77]])
OPEN=PchipInterpolator(LIDS[:,0],LIDS[:,1:])
EYE={
    'cz':74.30,'slope':.407,'curve':.0022,'tilt':-.024,'vertical':.003,
    'medial':5.35,'lateral':6.58,'tip_turn':1.65,
    'iris_lift':.48,'iris_bulge':.17,'rx':10.12,'ry':10.9,'pupil_lower':1.16,
    'tail_L':47.95,'tail_R':50.5,'wing_height':163.7,'flare':1.0,'lid_setback':1.94,
    'arch':[0.,.55,1.68,.41,.33,.26,.15,0.,-.15,-.35,-.55,-.45,-.38]
}
def opening(x):
    a=OPEN(np.clip(x,LIDS[0,0],LIDS[-1,0]))
    return a[...,0],a[...,1]

def ocular(x,h,p):
    dx=x-34.2
    dy=h-171.3
    z=p['cz']-p['slope']*dx-p['curve']*dx*dx+p['tilt']*dy-p['vertical']*dy*dy
    z+=p['medial']*np.interp(x,[11.,15.95,18.8,22.,25.5],[1.3,.2,.58,.33,0.])
    z-=p['lateral']*np.maximum(0,(x-44.)/11.85)**1.52
    z+=p['tip_turn']*ease(x,55.85,56.75)
    top,bottom=opening(x)
    # The tear duct and the medial arc roll out over the orbital seat.
    travel=np.clip((bottom-top)*.52,.55,7.5)
    z+=np.interp(x,LIDS[:,0],p['arch'])*ease(h,top+travel,top)
    return z

def pt(x,h,z):
    return np.stack(np.broadcast_arrays(x,1680.-np.asarray(h),z),axis=-1)

def make_eye(m,shell,p,s,side):
    def pos(x,h,d=0.):
        # The tear duct curls over the orbital bed, independently of its depth.
        roll=np.interp(x,[15.95,18.8,20.83],[3.14,1.08,0.])
        return pt(s*x,h,ocular(x,h,p)+d+roll)
    def skin(x,h):
        return front_depth(shell,s*x,1680.-h)
    def lens(name,mat,x,h,d,pole,**opts):
        back=pt(s*27.,171.3,40.) if mat=='sclera' else pos(34.2,171.3,-pole)
        part=m.lens(side+' / '+name,mat,pos(x,h,d),back,**opts)
        q=abs(part.v[:,0])
        hint=np.column_stack((s*(p['slope']+2.*p['curve']*(q-34.2)),
                              (part.v[:,1]-1508.7)/58.,np.ones(len(q))))
        hint[-1]=[0.,0.,-1.]
        part.custom=(hint,.94)
    x,top,bottom=LIDS.T
    t=np.linspace(0.,1.,4)[:,None]
    sx=np.insert(x,3,23.38)
    sx[2]=20.83
    a,b=opening(sx)
    sh=a+(b-a)*t
    # Fold the medial white over the inner end of the lash in profile.
    # Its ridge is forward of the tear duct but clear of the iris rim.
    sh[:,3]=[169.23,170.34,176.48,b[3]]
    sh[0,4]=166.48
    sh[1,4]=169.53
    sh[0,5]=164.53
    sx=np.broadcast_to(sx,sh.shape).copy()
    sx[:,3]=[23.48,23.48,22.52,23.38]
    sx[:,4]=[25.5,24.18,24.47,25.5]
    sx[:,-2]=[56.15,56.13,56.10,55.85]
    sh[:,-2]=[164.4,166.68,169.32,171.6]
    # The nasal corner rolls back towards the nose, independently of the iris.
    bed=np.zeros_like(sh)
    bed[:,2]=np.array([85.02,84.36,82.41,80.6])-ocular(sx[:,2],sh[:,2],p)
    bed[:,3]=np.array([85.91,86.25,85.54,80.18])-ocular(sx[:,3],sh[:,3],p)
    bed[:,4]=np.array([80.67,78.22,77.76,77.25])-ocular(sx[:,4],sh[:,4],p)
    bed[0,5:7]=[.92,.53]
    bed[:,-3:]=np.array([[59.40,57.05,58.06],[59.74,57.73,58.22],
                          [60.07,58.29,58.28],[60.35,59.14,58.25]])-ocular(sx[:,-3:],sh[:,-3:],p)
    # Tuck the last fraction of the lower sclera into the temporal rim.
    # Keep the measured depth while lifting the edge under the lid.
    tuck=np.interp(sx[-1],[39.,44.,48.5,51.8,54.],[0.,.16,.16,.26,0.])
    tuck[3]+=.095   # reserve clearance at the medial return after int16 conversion
    depth=ocular(sx[-1],sh[-1],p)+bed[-1]
    sh[-1]-=tuck
    bed[-1]=depth-ocular(sx[-1],sh[-1],p)
    lens('curved sclera','sclera',sx,sh,bed,10.)
    u=np.array([-.996,-.92,-.737,-.478,-.23,0.,.23,.478,.737,.92,.996])
    rx,ry=p['rx'],p['ry']
    q=34.2+rx*u
    span=ry*np.sqrt(1-u*u)
    hi,lo=opening(q)
    upper=np.maximum(171.3-span,hi-.18)
    lower=np.minimum(171.3+span,lo-.14)
    mid=np.full_like(q,171.3)
    h=np.stack((upper,mid,mid+.49*(lower-mid),lower))
    vv=(h-mid)/ry
    vv[2]*=p['pupil_lower']
    uv=np.stack(np.broadcast_arrays(.5+.5*s*u,.5+.5*vv),axis=2)
    rig='leftEye' if s>0 else 'rightEye'
    lift=p['iris_lift']+p['iris_bulge']*(1-u*u)
    roll=np.outer([1.,.18,0.,0.],[0.,.32,.91,.87,.42,.18,.04,0.,0.,0.,0.])
    lens('iris and pupil','iris',q,h,lift+roll,10.,uv=uv,rig=rig)
    # Seat the limbal stroke just behind the iris edge to cover the return
    # in profile, including after the shared turntable quantization.
    m.pipe(side+' / limbal arc','mouth',pos(q,lower,lift-.05),
            [.09,.18,.26,.29,.315,.32,.31,.28,.25,.18,.09],n=3,rig=rig)
    # Measured dark crest and aperture are different edges. Sweep a triangular
    # section backwards into the orbital rim; taper at both canthi.
    xx=np.r_[x,[58.6,61.6,63.9]]
    crest=np.r_[[175.6,172.7,169.70,166.07,163.89,162.31,160.56,159.65,159.85,
                    160.58,161.42,161.95,162.33,163.,163.55],p['wing_height']]
    edge=np.r_[[175.94,173.67,171.26,169.09,167.82,166.38,164.59,163.51,163.46,
                 163.83,164.71,165.08,165.66,166.25,165.97],p['wing_height']+.18]
    if s<0:
        crest-=.31*ease(xx,18.,29.)+1.46*ease(xx,55.,64.)
        edge-=.22*ease(xx,18.,29.)+.09*ease(xx,50.,57.)+1.46*ease(xx,56.,64.)
    crest=edge-(edge-crest)*p['flare']
    end=p['tail_'+side]
    # The first three sections form a continuous bevel over the medial white.
    # A dipped middle section leaves a separate black fleck near 82 degrees.
    up=np.array([85.03,86.21,86.80,86.31,84.72,82.3,78.61,74.61,69.68,64.87,61.4,59.1,
                 57.62,55.6,(end+56.)/2,end])
    down=np.array([85.05,86.05,86.70,86.07,84.53,82.01,78.26,74.35,69.16,64.42,
                   59.97,57.96,57.05,55.32,(end+56.55)/2,end+.16])
    # Turn the high arc inward at the brow. The return is shallower at
    # the medial joint so it continues to cover the white in profile.
    setback=p['lid_setback']*ease(xx,25.6,33.)*ease(xx,54.,47.)
    up=np.maximum(up-setback,skin(xx,crest)+np.interp(xx,[16.,23.],[.08,.77]))
    down=np.maximum(down-setback,skin(xx,edge)+np.interp(xx,[16.,23.],[.09,.67]))
    center=crest+np.array([.25,.18,.13,.2,.25,.22,.15,.2,.25,.48,.6,.8,.9,.88,.65,.1])
    root=np.minimum(np.minimum(up,down)-.32,skin(xx,center)-.27)
    root[1:7]=[82.8,83.22,81.48,77.76,74.22,71.1]
    root[-1]=end-.42
    lash=np.stack((pt(s*xx,crest,up),pt(s*xx,edge,down),pt(s*xx,center,root)),axis=1)
    m.tube(side+' / upper lash','lash',lash)
    for j,(i,dx) in enumerate(((8,3.0),(10,3.13))):
        fx=xx[i]+np.array([-2.,-.2,dx])
        fh=crest[i]+np.array([1.72,.26,-2.25])
        fz=np.maximum(np.interp(fx,xx,up)+.06,skin(fx,fh)+.38)
        m.pipe(f'{side} / lash flick {j}','lash',pt(s*fx,fh,fz),[.33,.82,.09],n=3)
    # Outer return folds into the corner. The lower lid remains a thin stroke.
    q=x[2:10]
    h=bottom[2:10]-.04
    m.pipe(side+' / lower lash','lid',pos(q,h,[1.40,1.10,.32,.28,.26,.29,.30,.24]),
           [.07,.15,.18,.21,.27,.32,.39,.45],n=3)
    q=np.array([50.92,51.8,54.35,55.85,56.93,57.6,58.6])
    upper=np.array([177.6,176.50,172.91,170.9,169.18,166.28,165.59])
    lower=np.array([177.81,177.22,174.08,172.07,170.20,168.44,166.29])
    zz=np.array([63.76,62.87,60.61,59.5,58.63,57.51,56.40])
    # Carry the temporal return into the actual height of each wing.
    shift=np.array([0.,0.,0.,0.,.12,.52,.78]) if s<0 else np.zeros_like(q)
    upper-=shift
    lower-=shift
    u=pt(s*q,upper,zz+.07)
    v=pt(s*q,lower,zz-.35)
    turn=pt(s*q,[177.75,176.83,173.55,171.26,168.11,166.61,165.92]-shift,
                   [63.2,62.04,59.34,58.26,56.87,56.13,55.15])
    m.tube(side+' / outer lid','lid',np.stack([u,v,turn],axis=1))
    # Let the crease terminate under the first flick instead of resurfacing
    # for isolated pixels where the eyelid changes direction.
    q=np.array([14.8,19.,23.,27.5,33.,39.,43.,46.,48.4])
    h=np.array([171.,166.,163.,160.5,158.75,158.,157.65,157.89,159.1])
    d=np.array([-.07,.58,.73,.71,.68,.78,.57,.37,-.07])
    m.pipe(side+' / lid crease','lid',pt(s*q,h,skin(q,h)+d),
           [.06,.16,.24,.27,.26,.25,.22,.16,.07],n=3)
    q=np.array([10.4,14.,20.6,28.,36.,44.,51.,56.,61.])
    h=np.array([158.,155.9,153.65,151.8,150.,148.93,148.36,148.31,148.5])
    m.pipe(side+' / eyebrow','brow',pt(s*q,h,skin(q,h)+.64),[.11,.54,.83,.99,1.02,.89,.71,.42,.085],n=3)

