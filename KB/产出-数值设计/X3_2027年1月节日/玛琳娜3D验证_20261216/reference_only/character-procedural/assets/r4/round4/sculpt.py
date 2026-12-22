"""Ear cartilage, hair rails and tilted beret, adapted from Round 3B."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from geometry import ease, gauss, tube_faces, unit

def sculpt_ear(m,p,s,side):
    """Rolled outer helix, recessed conchal bowl and a tapered, branching inner rim."""
    h,z=np.array([(158.9,-8.),(159.3,-12.4),(162.2,-16.5),(167.8,-19.1),
                  (175.4,-20.1),(182.6,-19.),(189.,-15.1),(195.5,-9.7),
                  (202.,-4.),(206.1,1.6),(206.3,6.6),(203.3,10.6),(198.2,12.9),
                  (190.1,14.2),(179.5,11.8),(169.9,5.6),(162.2,-2.)]).T
    if s<0:
        # The right pinna sits under the cheek curtain.
        keep=[0,2,4,5,7,9,10,12,13,14,16]
        h,z=h[keep],z[keep]
    def loop(scale,rise):
        zz=-1.+(z+1.)*scale
        hh=182.+(h-182.)*scale
        x=72.6-.65*zz-.205*(hh-182.)+rise
        return np.column_stack((s*x,1680.-hh,zz+p["ear_depth"]+.4*rise))
    ear=m.tube(side+" helix","skin",np.stack([loop(.71,-10.),loop(1.,-.8),loop(.84,2.6),loop(.55,-2.)]))
    ear.uv[:,1]*=.38
    z,h,w=np.array([(-13.,177.,.32),(-11.,172.,1.9),(-7.,170.2,2.45),(-2.5,171.8,2.28),
                    (.3,175.,1.72),(-2.1,177.4,1.82),(-4.4,181.,3.5),(-3.9,185.6,5.2),
                    (-.1,189.2,4.6),(4.3,191.9,3.),(7.25,194.8,.21)]).T
    if s<0:
        z,h,w=z[::2],h[::2],w[::2]
    else:
        # Keep the roll clear through the tight inner antihelix bend.
        w[3:5]=[1.86,1.43]
    x=72.6-.65*z-.205*(h-182.)+.63
    m.sweep(side+" ear / inner fold","ear",np.column_stack((s*x,1680.-h,z+p["ear_depth"],w,.47+.22*w)),
            (s,.2,.51),n=3,blade=True)

# Horizontal sections are in the local head frame. The posterior bob uses
# adjacent polar intervals on one envelope. The face-framing locks use pairs
# of smooth edge rails to keep the ends directed away from the ears and lids.
_CAP=np.array([
    # drop, center, width, back, end of the arc at the ear.
    (15,-13,8,-6,11),(20,-13,17,-15,12),(34,-11,42,-38,2),(54,-7,62,-59,-3),
    (83,-4,81,-77,-3),(113,-2,88,-88,-4),(147,-2,87,-86,-5),
    (173,-2,80,-79,-8),(200,-2,69,-64,-10),(220,-1,51,-49,-12),
    (238,-1,15,-29,-20)],float)

_BACK=np.array([
    # h, transverse center, width, occipital radius, right and left angular bounds
    (19,-13,25,26,-96,93),(24,-12,39,40,-96,94),(34,-9,60,57,-95,97),
    (49,-6,78,79,-93,100),(69,-4,92,87,-92,101),(94,-3,101,96,-90,99),
    (120,-2,107,103,-90,94),(147,-2,108,102,-91,84),(171,-2,103,96,-92,75),
    (193,-2,94,82,-91,68),(211,-3,82,68,-89,68),(226,-1,75,62,-97,72),
    (241,1,62,57,-98,79),(253,3,52,52,-93,90),(267,1,56,58,-96,98)],float)
_BACK_ARC=PchipInterpolator(_BACK[:,0],_BACK[:,1:])

_ROOT={
    "Bob / rear wisp":(79,42,-87),
    "L / tucked wave":(21,3,27),
    "L / swept fringe":(21,1,35),
    "L / slim temple curl":(51,26,99),
    "L / brow wisp":(60,18.5,108),
    "L / parting filament":(91,29,121),
    "L / side flare":(32,61,14),
    "L / flyaway":(60,89,-14),
    "R / long lock":(140,-83,20),
    "R / split tip":(195,-70,7),
    "R / cheek curtain":(19,-24,18),
    "R / jaw feather":(216,-56,33.8),
    "R / swept cheek":(19,-18,26),
    "R / outer wave":(19,-35,14),
    "R / curling filament":(55,-87,43),
    "Bangs / central":(20,-7,37),
    "Bangs / lifted":(23,-22,52),
    "Bangs / brow point":(26,-17.4,61.5),
    "Bangs / fine part":(42,9.5,83),
    "Bangs / long wing":(23,-29,32.5),
    "Bangs / temple blade":(31,-35.8,64.8),
    "R / outward kick":(51,-60.5,90),
    "R / loose thread":(40,-36,85),
}

def radial_normals(rings,ridge,direction=None):
    """Smooth along the length; comb highlights across the fibre, not along the triangle diagonal."""
    mid=np.mean(rings,axis=1)
    axis=unit(np.gradient(mid,axis=0))
    if direction is None:
        direction=unit(np.column_stack((mid[:,0],np.zeros(len(mid)),mid[:,2])))
    n=unit(direction-axis*np.sum(axis*direction,axis=1,keepdims=True))
    # As locks turn across the temple their longitudinal tangent is oblique
    # to the growth surface. Blend toward the underlying smooth skull field.
    field=unit(np.column_stack((mid[:,0],.62*(mid[:,1]-1544.),mid[:,2])))
    n=unit(.32*n+.68*field)
    t=unit(rings[:,-1]-rings[:,0])
    guide=unit(n[:,None,:]+ridge[None,:,None]*t[:,None,:])
    return np.vstack([guide.reshape(-1,3),-axis[0],axis[-1]])

def ribbon(m,name,mat,h,edge0,edge1,sag,phase=0.,n=4,normal=None):
    # Two convex arc samples + the chord form a closed volume with no duplicated seam.
    # Both rails remain on the same h-plane. Narrow blades use a single crest.
    if n==4:
        u=np.array([0.,.345,.655,1.])
    else:
        u=np.linspace(0.,1.,n)
    a=edge1-edge0
    d=unit(np.column_stack([-a[:,1],a[:,0]]))
    sign=np.sign(np.sum(d*(edge0+edge1),axis=1))
    if name=="R / jaw feather":
        sign.fill(-1.)
    d=d*sign[:,None]
    y=np.broadcast_to(1680.-h[:,None],(len(h),len(u)))
    sweep=u*(1.-u)*4
    rings=edge0[:,None]+a[:,None]*u[None,:,None]+d[:,None]*sag[:,None,None]*sweep[None,:,None]
    rings=np.stack((rings[:,:,0],y,rings[:,:,1]),axis=-1)
    if name=="L / swept fringe":
        # The deep temple arc has a curved reverse face. A straight chord
        # across this section would enter both the wave and the cheek.
        inner=.5*(rings[:,:1]+rings[:,-1:])
        bow=sag*(.19+.50*ease(h,46,94))
        inner[:,0,0]+=bow*d[:,0]
        inner[:,0,2]+=bow*d[:,1]
        rings=np.concatenate([rings,inner],axis=1)
        u=np.r_[u,.5]
        n+=1
    if name=="Bangs / central":
        # Fold the underside back to the hairline so the part reads as one
        # mass in profile. The forked tips peel away independently of the brow.
        inner=.5*(rings[:,:1]+rings[:,-1:])
        inner[:,0,2]-=1.4+10.*ease(h,73,112)*ease(h,175,137)+9.*gauss(h,32.,9.)
        rings=np.concatenate([rings,inner],axis=1)
        u=np.r_[u,.5]
        n+=1
    uv=np.stack(np.broadcast_arrays(.012+.976*u,h[:,None]/278+phase),axis=-1)
    if name.startswith('Bob / petal'):
        root=rings[0].mean(0)
        root[1]+=1.4
        root[[0,2]]=root[[0,2]]*.80+np.array([-2.6,0.])
    else:
        y0,x0,z0=_ROOT[name]
        root=np.array([x0,1680-y0,z0])
    tip=rings[-1].mean(0)
    layers=rings[:-1]
    uvs=uv[:-1]
    vertices=np.vstack([layers.reshape(-1,3),root,tip])
    coords=np.vstack([uvs.reshape(-1,2),[.5,(1680-root[1])/278+phase],[.5,uv[-1,0,1]]])
    faces=tube_faces(len(layers),n)
    curl=.16 if n==3 else .22
    if normal is None:
        guide=np.column_stack([d[:,0],np.zeros(len(d)),d[:,1]])
        radial=unit(np.column_stack((rings[:,:,0].mean(1),np.zeros(len(h)),rings[:,:,2].mean(1))))
        normal=unit(.33*guide+.67*radial)
    guide=radial_normals(layers,curl*(2*u-1),normal[:-1])
    guide[-2]=unit(guide[:n].mean(0)+[0,.36,0])
    guide[-1]=unit(guide[-2-n:-2].mean(0)+[0,-.23,0])
    if name.startswith("Bob / petal") and name[-2:] not in ("00","10"):
        # Three vertices per row. Edges 2 -> 0 are on the underside.
        assert n==3
        k=np.flatnonzero((h>=70.) & (h<190.))
        f=2*n*k+2*(n-1)
        # Insert a vertex on the inside diagonal and draw it toward the cap.
        # Four triangles then share a recessed support under every broad panel.
        ids=np.arange(len(vertices),len(vertices)+len(k))
        a,b,c=faces[f].T
        w=faces[f+1,1]
        wall=.5*(vertices[b]+vertices[c])
        wall[:,(0,2)]-=.5*(d[k]+d[k+1])*np.minimum(3.25,sag[k]*.86)[:,None]
        faces=faces.copy()
        faces[f,2]=ids
        faces[f+1,2]=ids
        faces=np.vstack((faces,np.stack((a,ids,c),1),np.stack((w,c,ids),1)))
        vertices=np.vstack((vertices,wall))
        coords=np.vstack((coords,.5*(coords[b]+coords[c])))
        guide=np.vstack((guide,.5*(guide[b]+guide[c])))
    o=m.add(name,mat,vertices,faces,coords)
    o.custom=(guide,.94)
    return o

def bob(m):
    # A hollow, closed occipital lining. Leave an open channel for the skull
    # between its two ends, including when looking through the parting.
    h,x,rx,back,front=_CAP.T
    a=np.linspace(-.5*np.pi,.5*np.pi,7)
    depth=front[:,None]+(back-front)[:,None]*np.cos(a)
    r=np.stack(np.broadcast_arrays(x[:,None]+rx[:,None]*np.sin(a),1680.-h[:,None],depth),axis=-1)
    uv=np.stack(np.broadcast_arrays(.5+.48*np.sin(a),h[:,None]/278),axis=-1)
    d=np.stack((-np.sin(a),0*a,np.cos(a)),axis=-1)
    lining=m.sheet("Bob / underlayer","under",r,d[None]*np.minimum(3.,.13*rx)[:,None,None],uv)
    # All ribbons share stations while broad. Near the nape the two rails
    # converge at different rates into small kicked tips.
    tips=(239,247,267,258,256,258,256,263,251,268,249)
    # The crown fans out at the occiput, then turns inward above the nape.
    # Use one monotone change of angle for all the edges at a station.
    divisions=np.array([0.,.079,.171,.282,.34,.441,.575,.657,.76,.826,.938,1.])
    kicks=(6.,4.,-2.,2.,2.,-1.,-3.5,-3.,-4.,2.,16.)
    for i,tip in enumerate(tips):
        heights=[19.,31.,49.,72.,95.,118.,133.,150.,169.,189.,208.]
        extra=[107.,159.] if i in (4,5,6) else []
        h=np.array(sorted(heights+extra)+[v for v in (224.,238.,251.) if v<tip-11]+[tip-7.,tip])
        x0,rx,rz,lo,hi=_BACK_ARC(h).T
        u=(divisions[i]+divisions[i+1])*.5
        half=(divisions[i+1]-divisions[i])*.5
        turn=3.1*np.sin((h-43.)/53.+u*2.)+2.35*np.sin((h-114.)/42.+u*7.)
        turn+=.9*np.sin(i*1.6)*ease(h,188,244.)
        a=lo+u*(hi-lo)+turn
        taper=1.-.976*ease(h,tip-20.-(i%3)*3.,tip)
        spread=-5.*gauss(h,110.,47.)+2.4*gauss(h,204.,35.)
        a+=spread*np.sin(2.*np.pi*u)
        # Leave a hairline channel down each petal. Adjacent meridians follow
        # the same angular warp so the strokes cannot cross on the crown.
        def rail(t):
            q=u+t*.991*half*taper
            bend=3.1*np.sin((h-43.)/53.+q*2.)+2.35*np.sin((h-114.)/42.+q*7.)
            bend+=.7*np.sin(q*17.6)*ease(h,188,244.)+spread*np.sin(2.*np.pi*q)
            b=np.deg2rad(lo+q*(hi-lo)+bend)
            kick=ease(h,tip-16.,tip)**2
            xv=x0+rx*np.sin(b)+kick*kicks[i]
            zv=-rz*np.cos(b)-kick*(2.+2.5*np.cos(i*3.1))
            if i==0:
                zv+=ease(h,178.,206.)*ease(h,234.,211.)*(t<0)*.9
            if i==10:
                xv+=6.6*gauss(h,238.,10.)
            if 2<=i<=4:
                xv+=4.8*gauss(h,251.,10.)
            if 4<=i<=7:
                zv-=gauss(h,246.,15.)*(5.2+7.*(i==5))
            return np.column_stack([xv,zv])
        sag=(1.55+2.6*gauss(h,131,74)+.5*np.cos(i*1.73))*np.sqrt(taper)
        guide=np.column_stack([np.sin(np.deg2rad(a)),np.zeros(len(h)),-np.cos(np.deg2rad(a))])
        ribbon(m,f"Bob / petal {i:02d}","garnet" if i in (1,4,8) else "hair",
               h,rail(-1),rail(1),sag,.056*np.sin(1.12*i)+.04,3,guide)

def dressed_hair(m,p):
    m.set_group("hair","head",2)
    bob(m)
    def lock(name,knots,mat="hair",n=4,phase=0.,extra=()):
        # (drop, X and Z at the two edges, section depth). Width-positive
        # interpolation of the two rails preserves the path into a fine tip.
        points=np.array(knots,float)
        if extra:
            h=np.sort(np.r_[points[:,0],extra])
            path=PchipInterpolator(points[:,0],points[:,1:])(h)
        else:
            h=points[:,0]
            path=points[:,1:]
        a,b,sag=path[:,:2],path[:,2:4],path[:,4]
        if name.startswith("Bangs /"):
            h+=p["fringe"]*.28*ease(h,102,171)
        if name=="Bangs / temple blade":
            dx=p["bang_edge"]*ease(h,96.,151.)
            a[:,0]+=dx
            b[:,0]+=dx
        if name=="Bangs / fine part":
            dx=p["parting"]*ease(h,106.,156.)
            a[:,0]+=dx
            b[:,0]+=dx
        if name=="Bangs / lifted":
            # The crown retains the inherited fit. Below it a separate
            # taper turns edge-on as the near eye comes into view.
            take=h<114.
            dx=p["brow_cover"]*gauss(h,161.,23.)
            dz=p["brow_depth"]*.24*gauss(h,149.,29.)
            a[take,0]+=dx[take]
            b[take,0]+=dx[take]
            a[take,1]+=dz[take]
            b[take,1]+=dz[take]
            h[~take]=np.asarray(knots,float)[~take,0]
        if name=="R / cheek curtain":
            a[:,1]+=p["curtain"]*.52*gauss(h,163.,21)
        if name=="R / swept cheek":
            a[:,1]+=.42*p["temple_arc"]*gauss(h,148.,18)+.39*p["cheek_arc"]*gauss(h,185.,17)
        if name=="L / slim temple curl":
            a[:,0]+=p["temple_side"]*gauss(h,164.,26.)
            b[:,0]+=p["temple_side"]*gauss(h,164.,26.)
            dz=.25*p["temple"]*ease(h,120.,166.)
            a[:,1]+=dz
            b[:,1]+=dz
        if name in ("R / long lock","R / split tip"):
            dz=.22*p["lock_z"]*ease(h,190.,257.)+.22*p["lock_bend"]*gauss(h,239.,26.)
            a[:,1]+=dz
            b[:,1]+=dz
        return ribbon(m,name,mat,h,a,b,sag,phase,n)
    # The part is asymmetric. On the left the swept crown rolls behind the
    # helix, with one narrow, independent curl running down the temple.
    lock("L / tucked wave",[
        (30, 11,41, 41,15,4),(42, 18,57, 59,21,8),(58, 26,77, 75,25,10),
        (77, 34,92, 88,26,11),(97, 48,83, 96,26,10),(115, 65,63, 96,21,9),
        (133, 76,43, 96,7,8),(142, 79,32, 95,-4,7),(152, 80,22, 92,-12,6),
        (159, 82,7.5, 91,-17,5),(166, 89,-21, 89.24,-21.45,.3)],phase=-.024)
    lock("L / swept fringe",[
        (26, 1,51, 20,41,3),(34, 2,63, 34,51,4),(46, 3,80, 47,67,6),(63, 5,97, 62,77,10),
        (82, 8,106, 74,80,10),(97, 35,96, 84,73,11),(111, 56,78, 91,63,10),
        (122, 64,68, 95,51,8),(133, 69,58, 96,39,8),(145, 74,47, 94,24,7),
        (153, 75,39, 91,15,6),(160, 75,30, 83,11,4),(170, 74,22, 76,10,3),
        (181, 70,12, 70.35,11.76,.21)],phase=-.042)
    lock("L / slim temple curl",[
        (91, 48,108, 55,106,3),(108, 71,94, 78,90,4),(125, 84,75, 90,71,4),
        (140, 87,59, 93,55,3.4),(152, 85,47, 91,43,2.4),(158, 81,43, 86,39,2.1),(166, 75,39, 79,35,1.82),
        (173, 73,37.2, 76,33.2,1.64),(180, 71,38, 74,34,1.48),(187, 69,40, 71.2,36.5,1.1),(194, 67,42, 68.8,39,1.),(201, 64,45, 65.4,43,.74),
        (208, 59,49, 59.32,48.65,.21)],"under",3)
    lock("L / brow wisp",[
        (75,16,118,38,116,3.6),(95,16,114,55,112,5.8),(117,26,108,73,100,7.),
        (133,39,103,80,96,6.),(145,51,101,78,96,5.),(151,58,100,75,96,4.),
        (157,62,99,71,96,2.9),(164,64,98,68,96,1.8),
        (171,65,96,65.3,95.7,.2)],"hair",4)
    lock("L / parting filament",[
        (111,46,116,49,115,1.2),(128,56,110,60,109,1.6),
        (141,61,106,65,105,1.55),(153,63,104,66,103,1.23),
        (162,64,102,66,101,1.1),(174,64,99,64.4,98.7,.21)],"under",3)
    lock("L / side flare",[
        (55, 79,17, 87,-4,5),(75, 94,23, 102,-12,8),(101, 105,37, 111,-25,8),
        (125, 112,28, 111,-36,7),(148, 113,0, 108,-47,6),(170, 107,-23, 98,-57,8),
        (187, 96,-36, 90,-65,6),(203, 85,-60, 81,-71,3),(214, 74,-77, 73.6,-77.4,.22)],
        phase=.012,extra=(91,137,159,))
    lock("L / flyaway",[
        (97, 112,-32, 111,-39,2),(114, 115,-39, 114,-48,3.8),(137, 116,-49, 114,-60,4),
        (159, 114,-60, 110,-70,4.3),(178, 112,-67, 107,-76,4.2),(194, 107,-72, 103,-79,3.5),
        (207, 101,-74, 96,-79,3.1),(215,96,-75,93,-79,2.),(222, 90,-74.5, 89.65,-75,.21)],"garnet",3)
    lock("Bob / rear wisp",[
        (96,36,-96,45,-93,2.),(112,33,-101,44,-97,3.1),
        (128,32,-104,43,-102,3.25),(146,30,-105,40,-103,3.05),
        (162,28,-104,37,-101,3.7),(177,26,-101,34,-96,3.8),
        (191,24,-97,31,-94,3.2),(202,21,-91,27,-89,2.5),
        (211,18,-84,22,-83,1.84),(216,16,-80.5,16.3,-80.24,.2)],"garnet",3)
    # The long lock emerges below the side mass, then bends back towards the jaw.
    lock("R / long lock",[
        (158,-78,24,-84,8,4),(181,-74,30,-82,10,5),(204,-66,33,-79,10,6),
        (223,-56,36,-76,13,6.5),(239,-50,37,-69,16,5.5),(254,-49,38,-66,20,5),
        (268,-53,35,-66,24,4),(282,-60,31,-68,25,3),(294,-65,29,-71,22,2.6),
        (304,-69,26,-74,20,2.2),(313,-74,22,-77,17,1.5),(321,-78,16,-78.4,15.7,.26)],"garnet")
    lock("R / split tip",[
        (215,-59,18,-68,8,3.8),(236,-50,24,-60,14,3.4),(255,-48,29,-59,19,3.2),
        (272,-53,28,-62,22,2.6),(287,-61,24.5,-69,21,2.5),(300,-71,20,-76,16,1.9),
        (309,-80.1,12.5,-80.4,12.2,.22)],"under",3)
    lock("R / cheek curtain",[
        (30,-19,45,-55,10,6),(42,-32,61,-69,11,8),(61,-43,73,-85,12,10),
        (82,-51,79,-94,11,9),(105,-56,76,-100,9,10),(127,-65,65,-100,10,8),
        (146,-72,54,-100,12,6),(164,-75,41,-96,9.6,6),(180,-74,39,-92,10,6),
        (196,-68,41,-91,11.5,9),(212,-59,46,-80,23,8),(224,-52,53,-67,40,6),
        (233,-46,59,-46.33,58.64,.28)],phase=.032)
    lock("R / swept cheek",[
        (27,-22,45,-40,32,3.4),(34,-24,55,-52,35,5),(46,-29,71,-67,45,7),(65,-36,87,-82,51,9),
        (88,-44,94,-97,50,10),(109,-47,87,-101,48,9),(127,-52,80,-103,43,8),
        (143,-62,70,-103,36,8),(155,-69,59,-99,32,7),(166,-73,45,-94,29,6),
        (178,-72,46,-90,32,6),(186,-70,48,-83,41.5,4),(190,-69,49,-81,44.5,3.6),(201,-63,55,-69,53,1.6),
        (208,-59,63,-59.4,62.76,.23)],phase=-.027)
    lock("R / jaw feather",[
        (222,-55,35,-52,33,1.3),(230,-51,36,-48,33,1.6),
        (236,-49,37,-46,34,1.5),(241,-48,43.5,-45,37,1.6),
        (245,-47,49,-44,38,1.85),(248,-46,53,-43,46,1.3),
        (250,-44,55,-43.7,54.8,.24)],"garnet",3)
    lock("R / outer wave",[
        (25,-55,28,-61,8,3.25),(32,-62,33,-71.6,2,5),(41,-75,36,-82,-4,6),(58,-89,41,-96,-9,9),(80,-101,39,-107,-12,9),
        (102,-105,37,-110,-14,8),(126,-109,33,-114,-14,8),(149,-111,32,-116,-15,7),
        (170,-109,28,-113,-16,7),(185,-104,24,-105,-15,6),(196,-97,23,-99,-10,5),
        (205,-90,20,-94,3,4),(215,-85,20,-87,6,3.4),(226,-82,18,-85,9,2.6),
        (236,-80,15,-82,12,1.5),(246,-77,13,-78,10,1.3),(260,-71,10,-71.26,9.7,.2)])
    lock("R / curling filament",[
        (83,-99,47,-104,42,3.5),(105,-107,53,-111,46,3.5),(128,-113,45,-118,37,4.1),
        (152,-117,37,-122,31,3.2),(175,-115,25,-122,20,3.),(195,-110,23,-119,19,3.6),
        (210,-106,18,-113,15,2.7),(223,-101,15,-106,13,2.6),(235,-93,14,-93.3,13.63,.23)],"garnet",3)
    # Longitudinal specular marks use local coordinates, so a turn never
    # projects a painted silhouette onto the character.
    lock("Bangs / central",[
        (28,-16,60,7,61,6),(38,-19,80,9,78,8.25),(55,-21,99,9,98,9.3),
        (75,-24,110,11,109,9.15),(97,-23,110,13,112,11),(119,-22,112,9,115,9),
        (139,-16,109,6,113,8),(152,-15,106,1,110,7),(164,-14,103,-4,106,5),
        (175,-15,101,-9,102,2),(184,-16.8,100,-16.5,100.11,.28)],phase=.016)
    lock("Bangs / lifted",[
        (33,-40,64,-21,72,5.8),(45,-51.6,78,-22,89,8.65),(62,-57,93,-25,102,10.4),(85,-62,99,-26,110,9),
        (106,-64,93,-26,112,9),(118,-56,89,-29.,105.,6.),(138,-44.,93,-26.,101.5,4.4),
        (157,-42.65,101.7,-30.7,95.4,2.63),(169,-42.65,102.,-37.85,90.6,1.28),
        (184.8,-45.65,94,-45.46,93.66,.16)],"garnet",3,phase=-.018)
    lock("Bangs / brow point",[
        (43,-23,95,-14,95,2.),(54,-35,106,-14.4,106,3.1),
        (66,-38.7,113,-15,113,4),(85,-41,121,-14,121,6),(106,-42,125,-13,125,6),
        (126,-27,125,-16,126,6),(143,-30,120,-19,121,5),(157,-34,114,-19.1,113,4),
        (166,-30.9,109,-17.6,109,3),(175,-26.1,104,-20.2,104,1.8),(182,-22.7,97,-22.41,97,.23)],"garnet")
    lock("Bangs / fine part",[
        (58,11,102,15,102,1.8),(72,9,112,15,114,3.1),(93,8,121,15,123.25,3.5),(116,7,126,14,127,3.5),
        (139,4,125,10,123,2.5),(154,1,120,6,118,2.25),(167,-3,114,0,113,1.55),
        (177,-8,107.95,-6,107.,1.),(189,-16.5,103.3,-16.1,103.1,.18)],"under",3,extra=(105,127))
    lock("Bangs / long wing",[
        (29,-43,44,-40,62,3.25),(44,-64,66,-51.8,80,4.2),(53,-74,70,-57,87,5),(63,-85,69,-60.5,91.,6),(83,-95,68,-65.25,96.,7),(104,-99,63,-67.25,95,7),
        (115,-102,63,-65,88,6),(125,-103,60,-69,83.5,5),(142,-103,55,-76,73,4),(155,-103,47,-80,63,3),
        (167,-100,37,-86,45,2.6),(179,-96,35,-86,44.5,2.5),(185,-92,33,-87,40,1.75),
        (192,-85.4,35,-85,35.1,.24)],
        phase=.027)
    lock("Bangs / temple blade",[
        (51,-56,98,-51,100,1.65),(64,-65,105,-58,110,2.4),(86,-69,104,-57,116,3.2),
        (112,-71,96,-52,114,4.),(131,-72,92,-47,111,4.1),
        (146,-73,91,-49,106,4.2),(156,-73,90,-52,103,4.),
        (165,-71,92,-57,101,3.4),(174,-68,99,-60,102,2.8),
        (181,-64,101,-61,103,1.64),(187,-61.5,100,-61.1,100.3,.28)],"hair",3)
    lock("R / outward kick",[
        (64,-73,96,-82,89,2.2),(78,-79,97,-94,86,3.8),(98,-89,89,-104,75,4.2),(118,-99,74,-111,59,4.1),
        (137,-105,62,-115,49,4.),(152,-109,49,-118,40,3.2),(165,-116,45,-129,37,3.3),
        (177,-131,34,-140,28,2.6),(186,-141,29,-150,24,1.6),(194,-160,23,-160.4,22.68,.25)],"garnet",3)
    lock("R / loose thread",[
        (49,-47,101,-50,99,1.4),(60,-68,113,-72,110,1.7),(75,-92,117,-101,114,2.),
        (94,-117,113,-126,110,2.6),(111,-132,106,-139,103,1.8),(129,-143,94,-148,92,1.6),
        (145,-148,86,-152,85,1.),(155,-150,82,-153,81.5,.8),(161,-151,77,-151.45,76.82,.19)],"garnet",3,extra=(84,102,120,))
    # Uniform, positive scale preserves separations even after fitting.
    for o in m.parts:
        if o.group=="hair":
            # Apply one monotonic warp to the entire crown so individual
            # sweeps narrow together at the roots and fan out at eye height.
            x,y,z=o.v.T
            h=1680.-y
            x-=np.sign(x)*ease(np.abs(x),76,118)*(8.8*gauss(h,71,49)+4.2*gauss(h,138,25))
            x*=1.-.136*gauss(h,42.,19.)
            if o.name=="R / loose thread":
                x-=gauss(h,106.,55.)*7.
            if o.name=="L / flyaway":
                x+=gauss(h,158.,47.)*4.
            z-=ease(z,60.,120.)*(7.4*gauss(h,71,38)+9.8*gauss(h,34,12))
            delta=gauss(h,136.,19.5)*ease(h,169.,149.)*ease(z,15.,78.)*ease(x,31.,61.)*2.5
            if o.name=="L / tucked wave":
                # Interpolate the setback across the section. Warping the
                # crest independently could invert a broad convex cross-section.
                df=delta[:-2].reshape(-1,4)
                df[:]=df[:,:1]+(df[:,3:]-df[:,:1])*[0.,.345,.655,1.]
            z-=delta
            z-=ease(-z,30.,88.)*(5.4*gauss(h,189.,23.)-.8*gauss(h,128.,27.))
            z-=ease(-z,58.,101.)*gauss(h,104.,36.)*p["bob_back"]
            z-=ease(-z,27.,62.)*gauss(h,232.,31.)*p["bob_nape"]
            z+=ease(z,95.,122.)*gauss(h,132.,32.)*(p["bang_puff"]-3.35*gauss(h,104,27)+3.25*gauss(h,165.,15.))
            # Gather the temporal roots under the sloping brim without
            # flattening the individual blades against one another.
            if o.name=="L / swept fringe":
                y-=(5.+.18*x)*ease(h,97,50)
            elif o.name=="L / tucked wave":
                y-=4.2*ease(h,88,45)
            elif o.name in ("L / brow wisp","L / slim temple curl"):
                y-=8.*ease(h,102,56)
            x+=5.7*ease(-x,19,53)*gauss(h,32.,11.)
            o.v[:,0]*=p["bob_width"]
            o.v[:,2]*=p["bob_depth"]
            if o.name=="Bangs / temple blade":
                # Roll a single temporal blade about its long axis, keeping the
                # frontal rails. Its deep edge used to hide the right pupil.
                z+=.922*ease(h,122.,162.)*(75.+(-x-34.2)*.71-z)
                z+=np.interp(h,[155.,165.,174.,181.,187.],[0.,-.86,0.,1.36,3.9])
            # Leave room for the helix instead of running a hidden sheet
            # through the cartilage. Keep the outer bob and crown untouched.
            if o.name=="Bob / underlayer":
                z-=13.*ease(h,113.,147.)*ease(h,220.,200.)*ease(z,-35.,-15.)
            elif o.name=="L / tucked wave":
                y+=6.*ease(h,142.,165.)
            elif o.name=="R / split tip":
                y-=8.*ease(h,218.,195.)
            hints,t=o.custom if o.custom is not None else (None,None)
            if hints is not None:
                o.custom=(hints/[p["bob_width"],1.,p["bob_depth"]],t)


# Width, depth, thickness, pitch, shear, crown rake, z shift, edge roll, x shift and tilt.
CAP_PATTERN=(1.02743,1.02281,.84776,7.10563,-.25152,-.07103,-19.40309,-11.41756,8.42396,3.23552)
def place_cap(crown,piping,p,pattern):
    width,depth,thick,pitch,shear,rake,dz,roll,dx,tilt=CAP_PATTERN if pattern is None else pattern
    a=np.deg2rad(p["cap_tilt"]+tilt)
    b=np.deg2rad(pitch)
    ct,st,cb,sb=np.cos(a),np.sin(a),np.cos(b),np.sin(b)
    for obj in (crown,piping):
        x,y,z=obj.v.copy().T
        X=x*width
        Z=z*depth*p["cap_depth"]
        Y=y*thick+roll*((x/81)**2+(z/92)**2)
        zz=Z*cb-Y*sb
        yy=Y*cb+Z*sb
        obj.v[:]=np.stack((ct*X+st*yy+53+p["cap_x"]+dx+shear*zz,
                           -st*X+ct*yy,zz+dz+rake*X),axis=1)
    lift=1680.-max(obj.v[:,1].max() for obj in (crown,piping))
    for obj in (crown,piping):
        obj.v[:,1]+=lift
        x,y,z=obj.v.T
        h=1680.-y
        # Fold the wool inward at the front of the crown and bring the rear
        # brim up against the occiput. The welt follows the same surface.
        z-=3.*ease(z,5.,44.)*gauss(h,17.,15.)
        z+=4.8*ease(-z,60.,96.)*ease(h,67.,82.)
        z-=2.3*ease(-z,65.,90.)*gauss(h,62.,7.)

def compact_caps(m):
    """Replace two planar convex center fans by perimeter fans, preserving all ring edges."""
    for o in m.parts:
        last=len(o.v)-1
        n=int(np.sum(o.f==last))
        if n<3 or len(o.f)<2*n or (last-1)%n:
            continue
        if not np.all((o.f[-n:]==last).any(axis=1)):
            continue
        if not np.all((o.f[-2*n:-n]==last-1).any(axis=1)):
            continue
        ends=o.v[:-2].reshape(-1,n,3)[[0,-1]]
        if np.max(np.abs(ends.mean(axis=1)-o.v[-2:]))>1.e-5:
            continue
        e=np.roll(ends,-1,axis=1)-ends
        area=np.cross(e,np.roll(e,-1,axis=1))
        normal=unit(area.mean(axis=1))
        # Do not flatten warped, non-convex pleats or gathered cuffs.
        if np.min(np.sum(normal[:,None]*area,axis=-1))<=1.e-5:
            continue
        if np.max(abs(np.sum(normal[:,None]*e,axis=-1)))>1.e-5:
            continue
        caps=[]
        for j,base in enumerate((0,last-1-n)):
            a=np.arange(1,n-1,dtype=np.int32)
            face=base+np.stack((a*0,a,a+1),axis=1)
            mi=-2*n if not j else -n
            first=o.f[mi].tolist()
            if (first.index(base)+1)%3!=first.index(base+1):
                face=face[:,::-1]
            caps.append(face)
        o.f=np.vstack([o.f[:-2*n]]+caps)
        o.v=o.v[:-2]
        o.uv=o.uv[:-2]
        if o.custom is not None:
            target,t=o.custom
            o.custom=target[:-2],t[:-2] if isinstance(t,np.ndarray) else t
