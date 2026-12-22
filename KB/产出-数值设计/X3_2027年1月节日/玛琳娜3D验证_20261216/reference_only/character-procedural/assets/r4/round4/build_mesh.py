"""Construct the single full-body round 4 mesh. All lengths in mm, all rigs unchanged."""
from collections import Counter
import numpy as np
from support import HERE,HEAD_Z_MM,read_json
from geometry import Model
from face import portrait
from eyes import EYE
from sections import fit_sections
from sculpt import dressed_hair,compact_caps,place_cap
from wardrobe import dress

SURFACE=dict(lip_radius=9.,chin_plane=1.7,submental=.4,bed_clearance=1.11,
             malar=.3,brow=0.,temple=-1.25)

def controls(obs):
    values,log=fit_sections(obs)
    return dict(preserved=read_json(HERE/'pattern.json'),surface=SURFACE.copy(),eye=EYE.copy(),
                sections=values),log

def beret(m,p):
    m.set_group("beret","head",3)
    crown=m.loft("Beret / crown","cap",[
        (-18,0,-1,64,74),(-11,1,0,75,87),(-4,3,0,81,92),(5,3,1,81,92),
        (16,3,0,72,86),(26,3,-3,53,67),(30,4,-4,33,42),(31,2,-3,11,14)],n=20)
    piping=m.loft("Beret / leather piping","capEdge",[
        (-20,0,-1,65,76),(-16,0,-1,69,80),(-12,0,-1,68,79)],n=18)
    place_cap(crown,piping,p,None)

def build(params=None,refine=True,head_only=False):
    if not refine:
        raise ValueError('Only the final portrait is produced in this directory')
    if params is None:
        from landmarks import observations
        params=controls(observations())[0]
    p=params['preserved']
    m=Model()
    portrait(m,params)
    dressed_hair(m,p)
    beret(m,p)
    for obj in m.parts:
        obj.v[:,2]+=HEAD_Z_MM
    if not head_only:
        dress(m,p,True)
    compact_caps(m)
    return m

def breakdown(m):
    counts=Counter()
    for obj in m.parts:
        counts[obj.group]+=len(obj.f)
    return dict(counts)

def check(m):
    totals=breakdown(m)
    print("Triangles",sum(totals.values()),"pieces",len(m.parts),totals)
    smallest=float("inf")
    for o in m.parts:
        a,b,c=o.v[o.f].transpose(1,0,2)
        areas=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5e-6
        smallest=min(smallest,areas.min())
        if areas.min()<=1e-10:
            raise ValueError((o.name,areas.min()))
        if np.min(np.linalg.norm(o.vertex_normals(),axis=-1))<.99:
            raise ValueError(o.name+" normals")
    print("Smallest triangle",smallest,"m²")
    return totals
