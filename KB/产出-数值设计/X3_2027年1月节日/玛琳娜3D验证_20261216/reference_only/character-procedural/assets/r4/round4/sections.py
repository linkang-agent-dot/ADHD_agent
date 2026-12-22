"""Design controls and local section fitting in mm. Positive h points down from the hat."""
import numpy as np
from scipy.interpolate import PchipInterpolator

# h, lateral support radius, trailing edge z, leading edge z.
# Keep the hidden cranium; refine at the eye, alar tip, lip seam, mandibular
# change in curvature, submental plane and tip, rather than scaling a head.
PATTERN=np.array([
 [39,12,-11,34],[52,42,-35,60],[83,70,-61,86.8],[110,76,-71,93.1],
 [132,75.5,-70,95.4],[145,74.4,-68,96.5],[152,73.5,-66,96.2],
 [159,72.3,-63,95.4],[166,71,-59.5,95.5],[172,70.2,-56,97.1],[176,69.4,-54,98.6],
 [181,68.3,-49,100.4],[186,66.9,-43,103.3],[191,65,-34,108.0],
 [194.5,63.7,-26,111.6],[197.1,62.3,-17,114.0],[198.3,61.7,-9,114.6],
 [199.5,61,-2,114.3],[201.5,59.8,4.3,113.5],[204,58.7,7.8,111.8],
 [206.5,57.5,9.5,110.0],[208,56.5,10.4,108.9],[211,55,11.7,106.4],
 [214,53.4,13.3,104.6],[216.6,52,14.6,103.4],[218.6,51,15.6,103.5],
 [221,49.8,17.1,103.1],[222.5,48.3,18.2,102.3],[224,46.8,19.4,100.5],
 [225.35,45.6,20.4,98.7],[226.1,44.9,21.1,97.9],[227,43.7,21.9,98.2],
 [228.8,41.6,23.6,98.5],[230.4,39.9,25.2,98.0],[232,37.8,26.8,97.0],
 [234,35,29.4,95.3],[236.5,31.6,32.9,93.5],[239,28.4,37.1,92.3],
 [243,22.5,44.6,91.0],[247.8,14.7,54.4,89.8],[251.8,8.1,63.5,88.5],
 [254,4.5,70.7,87.5],[255.4,2.1,75.1,86.1],[256.3,.95,79.1,84.2],
 [256.7,0,81.1,81.1]],float)

# Actual samples of the lateral, submental and sagittal meridians.
WIDTH=[39,52,83,110,132,152,166,172,181,191,198.3,201.5,208,214,218.6,221,224,227,232,236.5,239,243,247.8,251.8,254,255.4,256.3,256.7]
REAR=[39,83,110,145,159,172,181,191,197.1,199.5,201.5,204,206.5,211,214,218.6,221,224,228.8,232,234,236.5,239,243,247.8,251.8,254,255.4,256.3,256.7]
LEAD=list(PATTERN[:,0])

def interp_matrix(w,h):
    return np.column_stack([np.interp(h,w,v) for v in np.eye(len(w))])

def adjust(knots,prior,h,d,free,penalty,bend):
    """Regularized least squares on physical piecewise-linear supports.
    Keep designed changes of curvature (nasal apex, lips) via a second
    difference prior on the *change*. This controls subpixel JPEG jitter.
    """
    knots=np.asarray(knots)
    r=interp_matrix(knots,h)
    I=np.eye(len(knots))
    system=np.vstack((r,penalty*I,bend*np.diff(I,2,axis=0)))
    residual=np.r_[d-r@prior,np.zeros(2*len(knots)-2)]
    delta=np.zeros_like(prior)
    delta[free]=np.linalg.lstsq(system[:,free],residual,rcond=None)[0]
    solution=prior+delta
    return solution,dict(samples=len(h),free_knots=int(np.sum(free)),prior_gain=penalty,
              d2_gain=bend,before_mae=float(abs(d-r@prior).mean()),after_mae=float(abs(d-r@solution).mean()),
              max_control_change=float(abs(delta).max()),knots_mm=knots.tolist(),
              initial_mm=prior.tolist(),solved_mm=solution.tolist())

def fit_sections(obs):
    out=PATTERN.copy()
    log={}
    def solve(index,name,knots,h,z,lo,hi,penalty,bend):
        w=np.array(knots)
        initial=np.interp(w,PATTERN[:,0],PATTERN[:,index])
        ctrl,log[name]=adjust(w,initial,np.array(h),np.array(z),(w>=lo)&(w<=hi),penalty,bend)
        select=(out[:,0]>=lo)&(out[:,0]<=hi)
        out[select,index]=PchipInterpolator(w,ctrl)(out[select,0])
    rows=[r for r in obs['widths'] if r['confidence']=='high']
    solve(1,'frontal_half_width',WIDTH,[r['h_mm'] for r in rows],[.5*r['width_mm'] for r in rows],
         208,254,.60,.86)
    # Invert the visible lower line in z(h). Only the ear-side drawing
    # resolves the mandibular turn. Aim just below L where R diverges slightly.
    rows=[r for r in obs['jaw']['L'] if 832<=r['x']<=926]
    hh=np.array([r['h_mm'] for r in rows])
    z=np.array([r['z_mm'] for r in rows])
    hh+=np.interp(z,[10,32,42,54,63,73],[0,0,.18,.32,.24,0])
    solve(2,'mandible',REAR,hh,z,206.5,255.4,.88,1.1)
    rows=[r for r in obs['profile'] if r['h_mm']>=181]
    h=np.array([r['h_mm'] for r in rows])
    w=np.interp(h,[181,198,218,225,230],[.37,.44,.35,.41,.53])
    d=np.array([r['L'] for r in rows])*w+(1-w)*np.array([r['R'] for r in rows])
    solve(3,'nasal_lip_and_chin',LEAD,h,d,181,255.4,.84,1.1)
    return out.tolist(),log

