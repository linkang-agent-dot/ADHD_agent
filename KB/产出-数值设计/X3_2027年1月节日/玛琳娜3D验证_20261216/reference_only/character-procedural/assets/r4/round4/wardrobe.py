"""Couture, footwear and hands. All sections are in model millimetres."""
import numpy as np
from geometry import unit, ease, gauss, spline
from support import HEAD_Z_MM

def band(m,name,mat,a,b,width,depth=(0,0,-2),**kw):
    """Backed, square-edged ribbon. Width may be specified per section."""
    d=unit(np.cross(np.array(depth),np.array(b)-a))
    return m.sheet(name,mat,[[a-width*d/2,a+width*d/2],[b-width*d/2,b+width*d/2]],depth,**kw)

def ribbon(m,name,mat,points,halfwidth,side=(1,0,0),depth=(0,0,-2),**kw):
    points=np.array(points,float)
    delta=np.broadcast_to(side,points.shape)*np.broadcast_to(halfwidth,(len(points),))[:,None]
    return m.sheet(name,mat,np.stack((points-delta,points+delta),axis=1),depth,**kw)

def trunk(m,p,refine):
    m.set_group("torso","axial",5)
    size=p["torso"]
    core=m.loft("Torso / shoulder to hip","skin",[
        (934,0,21,145,96),(984,0,23,145,101),(1045,0,27,129,98),
        (1090,0,29,111,93),(1122,0,28,106,91),(1180,0,21,114,99),
        (1236,0,14,120,108),(1289,0,9,123,105),(1330,0,6,139,91),
        (1363,0,4,136,72),(1385,0,3,116,48),(1395,0,3,52,38)],n=8 if refine else 14)
    core.v[:,0]*=1+(size-1)*(1-ease(core.v[:,1],1220,1360))
    if refine:
        x,y,z=core.v.T
        z+=15*gauss(y,1118,53)*ease(z,20,99)
        x*=1-.092*gauss(y,1134,65)
        z-=9.*gauss(y,1148,55)*ease(np.abs(x),8.,60.)
        x*=1-.09*ease(y,1075,1006)
        z+=6.7*ease(z,48,113)*gauss(y,1071,32)
        z-=12*ease(y,1070,1020)
    neck=m.loft("Neck / clavicle base","skin",[
        (1367,0,4,81,58),(1396,0,5,47,44),(1421,0,6+HEAD_Z_MM*.41,39,40),(1469,0,4+HEAD_Z_MM,38,42)],n=12)
    m.set_group("crop","axial",4)
    # V at center front, raised halter wings, scooped back.
    # Preserve the full front panel pattern. The covered back only needs a few seams.
    a=(np.r_[0:6,7,10,13,15:20] if refine else np.arange(20))*np.pi/10
    def sports(theta,layer):
        sn,cs=np.sin(theta),np.cos(theta)
        xx=np.abs(sn)
        fp=np.clip(cs,0,1)
        upper=1219+120*np.exp(-((xx-.59)/.34)**2)*ease(cs,.03,.78)+13*np.maximum(cs,0)
        y=upper if layer==5 else [1130,1166,1199,1244,1271][layer]
        if layer==4:
            y=1212+(upper-1212)*.76
        if layer==3:
            y=1205+(upper-1205)*.4
        r=[110,116,124,128,129,125][layer]
        center=[25,25,23,21,19,10][layer]
        radius=[100,105,115,127,126,112][layer]
        relief=[0,0,9,31,37,4][layer]*gauss(xx,.45,.255)
        x=sn*r*size
        z=center+radius*cs+relief*fp
        if refine:
            z+=fp*[15,9,-1,4,5,0][layer]
            x*=1.-[.092,.072,.055,.015,.014,.021][layer]
            z-=10*gauss(xx,0.,.28)*ease(np.asarray(y)+z*0,1210,1260)
        z*=1+(p["bust"]-1)*ease(z,55,150)*ease(np.asarray(y)+z*0,1120,1220)
        return np.stack((x,y+sn*0,z),axis=-1)
    mesh=np.stack([sports(a,i) for i in range(6)])
    if refine:
        # A continuous UV shell replaces overlapping panels that conflicted near the folds.
        inside=mesh[-1].copy()
        inside[:,[0,2]]*=.77
        inside[:,1]-=32
        torso_shell=np.concatenate((mesh,inside[None]))
        uv=np.stack(np.meshgrid(.5+.49*np.sin(a),[1.,.83,.70,.48,.23,0.,0.]),axis=2)
        m.tube("Halter / ivory and navy","top",torso_shell,uv)
    else:
        m.tube("Halter / midnight side panels","navy",mesh)
    # Twin ivory overlay panels, offset out along the shell.
    for s in (-1,1):
        n="L" if s==1 else "R"
        theta=np.array([.012,.314159,.628318,.925])
        g=np.stack([sports(s*theta,i) for i in range(6)])
        g[:,:,0]+=s*np.sin(theta)*3.4
        g[:,:,2]+=4.3*np.cos(theta)
        uv=np.stack(np.meshgrid([.01,.32,.65,.99],np.linspace(1,0,6)),axis=2)
        if not refine:
            m.sheet(n+" / ivory halter","top",g,(-s*.9,0,-2.6),uv)
        # Straps go over the shoulder and cross behind the neck.
        end=g[-1,2]
        path=[end+[0,0,2],[s*65,1354,103],[s*47,1380,61],[s*35,1394,12],
              [s*49,1390,-30],[s*35,1368,-66],[-s*8,1337,-88],[-s*59,1286,-90],[-s*99,1207,-60]]
        if refine:
            end=mesh[-1,2*s]
            path=[end+[0,-1.5,1],[s*64,1357,91],[s*49,1384,63],[s*46,1403,8],
                  [s*62,1388,-41],[s*44,1373,-69],[-s*1,1348,-87],[-s*57,1294,-96],[-s*99,1207,-60]]
        m.sweep(n+" / cross-back", "belt",np.column_stack((path,[9,8,7,7,8,8,7,7,9],[4,4,4,3,3,3,3,4,4])),
                guide=[(0,0,1),(0,.6,.8),(0,.81,.4),(0,1,0),(0,.6,-.5),
                       (0,.4,-.8),(0,0,-1),(0,0,-1),(0,0,-1)],n=4)
        trim=g[-1,:3]+[0,.56,1.5]
        if refine:
            trim=mesh[-1,[0,s,2*s]]+[s*1.5,.8,4]
            trim[1,2]+=3.1
            # Ivory shoulder binding sits behind the crossed harness.
            m.sweep(n+" / shoulder binding","white",np.array([
                [s*86,1332,100,4,2.5],[s*90,1380,57,4,2.1],
                [s*89,1391,3,4,2.1],[s*87,1377,-51,4,2.1],[s*86,1321,-89,4,2.1]]),
                guide=[(0,0,1),(0,.6,.8),(0,1,0),(0,.6,-.8),(0,0,-1)],n=3)
        m.pipe(n+" / halter trim","belt",trim,[3.,3.,4.4],n=4)
        band(m,n+" / chest harness","belt",[0,1355,107],end+[0,-7,4],8)
        if refine:
            anchor=mesh[2,2*s]+[0,-3,7]
            m.block(n+" / halter slide","gunmetal",anchor,(13,27,12),0,.54*s,4)
        else:
            band(m,n+" / suspender","belt",[s*64,1196,140],[s*85,1140,88],12)
    if refine:
        edge=np.stack((np.sin(a),a*0,np.cos(a)),axis=1)
        rings=np.array([mesh[1]*.49+mesh[2]*.51,mesh[2],mesh[2]*.93+mesh[3]*.07])
        rings+=edge*5.6
        m.tube("Halter / underbust","belt",rings)
        m.block("Halter / clasp","gunmetal",rings[1,0]+[0,-2,2],(44,21,10),0,n=6)
    else:
        m.loft("Halter / underbust","belt",[
            (1181,0,25,132*size,124),(1200,0,25,132*size,124),(1207,0,25,130*size,122)],n=14)
        m.block("Halter / clasp","gunmetal",(0,1195,152),(44,21,10),0,n=6)
    m.block("Cross-back / rivet","silver",(0,1348 if refine else 1341,-90),(14,12,8),0,n=6)
    collar=[(1399,0,7,48.8,46.1),(1413,0,11,45.,45.7)] if refine else [(1400,0,5,45,45),(1412,0,5,44,44)]
    m.loft("Collar / choker","lining",collar,n=12)
    m.pipe("Collar / leash","belt",[[0,1404,55 if refine else 48],[0,1380,76],[0,1355,107]],4.2,n=4)
    m.block("Collar / ring","silver",(0,1354,109),(17,16,9),0,n=6)
    m.pipe("Waist / navel","ear",[[0,1091,136],[0,1084,136.8]] if refine else [[0,1091,123],[0,1084,124]],1.35,n=3,sem=5)


def coat(m,p,refine):
    m.set_group("jacket","jacket",4)
    # Open horseshoe sections. The hem rises across the small of the back.
    # height at center / side / opening, width, back depth, front depth, opening half width.
    rows=[
        (941,862,807,306,-205,-95,233),(973,893,852,308,-218,-78,228),
        (1009,951,950,315,-236, 4,203),(1050,1045,1036,278,-205,56,158),
        (1112,1112,1113,251,-157,73,130),(1178,1196,1183,253,-152,85,112),
        (1256,1262,1255,286,-181,98,125),(1302,1319,1311,285,-144,104,180),
        (1326,1381,1370,234,-108,75,210)]
    if refine:
        rows[0]=(939,862,809,310,-232,-108,233)
        rows[1]=(977,904,855,309,-236,-93,226)
        rows[2]=(1010,948,946,312,-205,4,210)
        rows[3]=(1050,1045,1036,278,-190,56,158)
        rows[4]=(1112,1112,1113,252,-140,69,143)
        rows[5]=(1185,1189,1184,255,-153,75,136)
        rows[6]=(1221,1246,1244,282,-171,95,153)
        rows[7]=(1248,1311,1302,285,-185,107,218)
        rows[8]=(1314,1396,1378,220,-145,67,218)
    shell=[]; offsets=[]
    for i,(yh,ys,yf,rx,back,front,opening) in enumerate(rows):
        x=np.array([0,.34,.65,.88,.997,.964,.84,opening/rx])
        v=np.array([0,.08,.2,.39,.63,.81,.95,1])
        z=back+(front-back)*np.array([0,.025,.11,.29,.55,.82,.976,1])
        y=np.interp(v,[0,.63,1],[yh,ys,yf])
        # Rolled edges and alternating gathering at side seams.
        y+=np.array([0,4,3,-3,2,-6,5,0])*(-1)**i
        z+=np.array([0,-4,6,-4,-10,-3,4,0])*(-1)**i
        if refine:
            z+=np.array([9,4,-6,8,3,10,-2,0])*np.sin(i*2.84)
            if i<3:
                y[1:4]+=[-6,-9,-16]
            if i>=6:
                y[1:4]+=[-1,8,12]
            if i==0:
                z+=np.array([3,4,-12,-30,-51,-52,-32,3])
                y[1:7]+=[4,4,4,4,8,2]
                x[4:7]-=[.013,.055,.023]
            if i==1:
                z+=np.array([4,2,-2,-12,-22,-18,-9,-6])
            if i==7:
                z[1:4]+=[4,23,48]
                z[5]-=17
                y[1:4]+=[2,8,5]
            if i==8:
                # The collar rolls forward over the deltoid, then opens out above the strap.
                # The back edge is low at centre and rises towards the sleeve head.
                z[:]=[-146,-138,-110,-72,-32,2,44,68]
                y[:]=[1317,1327,1351,1362,1391,1397,1390,1371]
                x[:]=[0,.35,.64,.823,.907,.97,1.047,.991]
        x*=rx
        if i>=7:
            x[6]=max(x[6],opening+8)
        if refine and i==7:
            x[6]=245
            z[6]=96
        x=np.r_[-x[:0:-1],x]*p["coat"]
        y=np.r_[y[:0:-1],y]
        z=np.r_[z[:0:-1],z]*p["drape"]
        row=np.column_stack((x,y,z))
        off=-unit(np.column_stack((x,y*0,z+43)))*9.5
        off[[0,-1],2]=-8
        shell.append(row)
        offsets.append(off)
    shell=np.array(shell)
    offsets=np.array(offsets)
    uv=np.stack(np.meshgrid(np.linspace(0,1,15),np.linspace(1,0,len(rows))),axis=2)
    if refine:
        # Join three closed pieces at the welt seams instead of hiding an entire extra layer
        # under the collar and waistband. A little turned allowance closes the joins.
        center=shell[1:-1].copy()
        center[0]+=.05*(shell[0]-shell[1])
        center[-1]+=.05*(shell[-1]-shell[-2])
        m.sheet("Jacket / open drape","jacket",center,offsets[1:-1],uv[1:-1])
    else:
        m.sheet("Jacket / open drape","jacket",shell,offsets,uv)
    # Hem and facing are real sections so the outline continues around the front opening.
    m.sheet("Jacket / ribbed hem","rib",shell[:2]-offsets[:2]*.34,offsets[:2]*.66)
    m.sheet("Jacket / dropped collar","jacket" if refine else "lining",
            shell[-2:]-offsets[-2:]*.38,offsets[-2:]*.8 if refine else offsets[-2:]*.58,
            uv[-2:] if refine else None)
    if refine:
        cuffline=shell[-1,3:12].copy()
        cuffline[:,2]-=5
        cuffline[:,1]+=2
        m.pipe("Jacket / rear piping","rib",cuffline,4.6,guide=(0,.85,-.44),n=4)
    for s in (-1,1):
        side="L" if s==1 else "R"
        j=0 if s<0 else -1
        margin=shell[:,j].copy()
        margin[:,2]+=2
        m.pipe(side+" / zipper","gunmetal",margin,2.5,guide=(s,0,.45),n=3)
        a=margin[-1]
        b=margin[-3]
        c=np.array([s*280*p["coat"],1261,98])
        d=np.array([s*220*p["coat"],1140,39])
        tip=[s*242*p["coat"],1347,117]
        if refine:
            c=np.array([s*281*p["coat"],1269,96])
            d=np.array([s*221*p["coat"],1133,63])
            tip=[s*252*p["coat"],1343,106]
        m.sheet(side+" / notched lapel","jacket",[[a+[0,0,12],tip],
                [b+[0,0,10],c],[margin[-4]+[0,0,12],d]],(0,0,-8))
        m.pipe(side+" / lapel piping","fold",[a+[0,0,13],c+[0,0,3],d+[0,0,2]],1.8,n=3)
        points=[(s*298*p["coat"],952,-155),(s*265*p["coat"],997,-168)]
        if refine:
            # Anchor the welt along a sloped panel seam on the actual drape.
            i=7+3*s
            a,b=shell[2,[i,i+s]]
            c,d=shell[3,[i,i+s]]
            u=.53
            points=[(1-u)*a+u*b,(u*b+(1-u)*c) if s>0 else ((1-u)*a+u*d),
                    (1-u)*c+u*d]
            points=np.array(points)+[s*1.8,0,-2.6]
        m.pipe(side+" / side welt","belt",points,7.,guide=(s,0,-.3),n=4)
    pull=[shell[0,-1,0]+4,786,-96]
    if refine:
        pull=[shell[0,-1,0]+1,786,-111]
    m.pipe("L / zipper pull","silver",[shell[0,-1]+[0,1,1],pull],4.5 if refine else 3.6,n=4)

def arms(m,p,refine):
    for s,side in ((1,"L"),(-1,"R")):
        m.set_group("arms","arm",5)
        # Continuous upper arm enters the oversized sleeve behind its rolled opening.
        arm=[(73,1329,3,48,55),(117,1332,4,57,61),(147,1330,4,54,57),
             (192,1316,2,50,52),(236,1312,-3,47,51),(272,1315,-3,45,47)]
        if refine:
            arm=arm[:-1]
        m.loft(side+" / deltoid","skin",[(s*a,*b) for a,*b in arm],n=8 if refine else 10,axis="x")
        m.set_group("sleeves","arm",4)
        # Sleeve folds gather along a continuous tapered tube. Every ridge changes along X.
        pattern=np.array([
            (213,1319,-2,58,63),(231,1304,-2,84,78),(253,1295,-4,84,95),
            (276,1292,-14,70,88),(306,1304,-12,54,71),(325,1310,-9,65,82),
            (356,1315,-10,54,67),(379,1317,-6,65,76),(405,1320,-6,56,65),
            (441,1321,0,62,74),(474,1320,0,56,68),(513,1322,0,67,74),
            (537,1319,0,53,58),(562,1322,2,37,40)],float)
        if refine:
            # The lining starts on the outside of the strap, with a little slack at the
            # elbow and a compressed roll above the cuff. Fold crests alternate along X.
            pattern=np.array([
                (214,1316,0,55,60),(236,1305,-4,83,81),(255,1296,-6,81,92),
                (274,1306,-11,70,86),(307,1314,-13,62,74),(327,1311,-9,62,76),
                (354,1317,-8,54,69),(371,1320,-5,63,74),(403,1320,-5,53,63),
                (441,1313,0,59,71),(476,1321,0,55,69),(510,1329,0,60,72),
                (537,1321,0,53,60),(562,1324,2,37,42)],float)
            if s<0:
                pattern[3:7,1]+=[1,-3,1,-7]
                pattern[8:12,1]+=[1,-1,-1,-2]
                pattern[7,3]-=5
            pattern[0:4,0]+=[3,5,3,2]
            pattern[0:3,3]-=[4,3,2]
        pattern[:,0]*=s
        pattern[:,3:]*=p["sleeve"]
        def rumple(r,a):
            i=np.arange(len(r))[:,None]
            d=(np.cos(i*2.7+a*3)+.55*np.cos(i*.93+a*2))*ease(i,0,2)*ease(i,14,11)
            r[:,:,0]+=s*d*7
            r[:,:,1]+=5.8*d
            r[:,:,2]+=4.3*d
            return r
        obj=m.loft(side+" / ruched sleeve","jacket",pattern,n=10,axis="x",warp=rumple)
        cuff=[(548,34),(555,39),(582,36),(590,31)]
        if refine:
            cuff=[(548,36),(555,42),(581,39),(591,34)]
        m.loft(side+" / cuff","rib",[(s*x,1321,3,r,r+4) for x,r in cuff],n=8 if refine else 9,axis="x")
        strap=m.loft(side+" / arm strap","belt",[(s*x,1318 if refine else 1321,3,54,58) for x in (175,193)],n=8 if refine else 10,axis="x")
        adjust=m.block(side+" / arm adjuster","silver",(s*186,1324,60),(19,16,6),0,n=4)
        if refine:
            for piece in (strap,adjust):
                piece.v[:,0]+=s*(piece.v[:,1]-1318)*.29
        m.block(side+" / cuff snap","gunmetal",(s*572,1336,40),(16,19,6),0,n=4)
        if s==1:
            m.loft("L / sleeve cinch","belt",[(386,1318,-4,65,77),(410,1318,-4,64,76)],n=10,axis="x")
            loose=m.sweep("L / loose strap","belt",[(397,1371,-9,10,4),(398,1406,-7,9,4),
                    (405,1423,-5,8,4),(411,1426,-7,4,2)],n=4)
            if refine:
                loose.v[:,0]+=9.
            m.block("L / cinch buckle","gunmetal",(399,1320,74),(31,24,10),0,n=6)
        # A fingerless glove with individually articulated fingers.
        m.set_group("hands",("left" if s==1 else "right")+"Hand",4)
        glove=[(577,1321,4,24,32),(597,1321,4,24,37),(619,1321,5,21,44),
               (645,1323,3,21,43),(655,1325,4,15,39)]
        if refine:
            glove=[(577,1322,4,25,32),(597,1324,4,31,37),(619,1323,5,31,44),
                   (645,1325,3,32,43),(655,1328,4,27,39)]
        m.loft(side+" / glove","lining",[(s*x,*a) for x,*a in glove],n=6 if refine else 8,axis="x")
        prefix="left" if s>0 else "right"
        for digit,z,tip in (("Thumb",35,664),("Index",24,719),("Middle",6,730),("Ring",-13,717),("Little",-30,697)):
            if digit=="Thumb":
                names=("Metacarpal","Proximal","Distal")
                finger=[(614,1313,31,12,12),(635,1299,48,12.5,12),
                        (652,1291,57,9,9),(664,1286,62,4.4,5.7)]
            else:
                names=("Proximal","Intermediate","Distal")
                finger=[(644+(tip-644)*t,1322+10*t+(.14*z if t>.7 else 0),z*(1+.36*t)+4,b,b*.93)
                        for t,b in ((0,9),(.46,8.8),(.82,7.3),(1.,4.))]
            if digit!="Thumb" and refine:
                spread={"Index":13,"Middle":6,"Ring":1.5,"Little":-6}[digit]
                finger=[(x,y+spread*(.48+.52*i/3)+6.5-4*i/3,z+(i/3)*.24*(z-4),b,c)
                        for i,(x,y,z,b,c) in enumerate(finger)]
            elif refine:
                finger=[(614,1311,31,12,12),(635,1301,48,12.5,12),
                        (652,1294,57,9,9),(670,1289,62,5,6)]
            chain=(prefix+"Hand",)+tuple(prefix+digit+v for v in names)
            m.loft(side+" / "+digit,"skin",[(s*x,*other) for x,*other in finger],n=5,axis="x",rig=chain,sem=5)


def skirt(m,p,refine):
    m.set_group("skirt","hips",4)
    # Asymmetric pleats. The folded edge falls lower on the character's right.
    size=p["skirt"]
    a=np.arange(36)*np.pi/18
    def contour(a,t,fold):
        sn,cs=np.sin(a),np.cos(a)
        gather=fold*np.cos(a*12.+t*.16)
        x=(143+55*t+gather*t)*sn*size
        y=1044-t*(187-23*sn+5*np.cos(3*a)-.35*gather)
        z=21+(119+28*t+gather*t)*cs
        return np.stack((x,y,z),axis=-1)
    layers=np.array([contour(a,t,8) for t in ((0,.48,1) if refine else (0,.29,.72,1))])
    m.tube("Skirt / knife pleats","pleats",layers)
    # Overlapping ivory wrap, side stripe and ticket pocket.
    ang=np.linspace(-2.97,.43,12)
    g=np.array([contour(ang,t,0) for t in (.02,.53,.926)])
    normal=np.stack([np.sin(ang),ang*0,np.cos(ang)],axis=1)
    g+=normal*13.
    g[:,:,1]+=np.linspace(7,-4,len(ang))
    m.sheet("Skirt / asymmetric wrap","wrap",g,-4*normal)
    flap=g[:,8:12].copy()
    flap+=np.array([0,-2,5])
    m.sheet("Skirt / crossover","white",flap,(0,0,-3))
    pocket=m.block("Skirt / ticket pocket","white",(-78*size,951,159 if refine else 175),(51,95,12),0,-.38 if refine else 0,6)
    if refine:
        pocket.v[:,0]+=.16*(pocket.v[:,1]-951.)
        pocket.v[:,2]+=.088*(951.-pocket.v[:,1])
    # Wide angled belt and sash, with an independent keeper and buckle.
    def angle_belt(rings,a):
        rings[:,:,1]+=12*np.cos(a*2+2.3)+6*np.sin(a)
        return rings
    belt=m.loft("Belt / waist","belt",[(1028,0,23,155*size if refine else 153*size,143 if refine else 137),(1067,0,23,145*size,130)],n=18,warp=angle_belt)
    if refine:
        belt.v[-2,1]+=6.5
        belt.v[:18,1]-=4.5
    m.block("Belt / buckle","gunmetal",(21,1043,160),(48,34,11),0,n=6)
    m.block("Belt / keeper","silver",(-82,1042,136),(11,44,9),0,-.4,4)
    m.block("Belt / button","silver",(-91,1022,137),(14,13,8),0,-.4,4)
    ribbon(m,"Belt / diagonal","belt",[(-87,1025,142),(-125,1016,122),(-161,1000,72),
              (-175,977,9),(-156,963,-61)],8.3,(0,1,0),(4,0,-2))
    ribbon(m,"Skirt / scarlet cord","red",[(32,1022,162),(82,1011,149),(133,995,112),
            (170,986,47),(175,990,-4)],5,(0,1,0),(-4,0,-3))
    ribbon(m,"Skirt / pull tab","red",[(122,1003,128),(134,965,137),(141,930,138)],5.5)
    m.block("Pull tab / stud","silver",(139,934,142),(7,9,5),0,n=4)
    stitch=[(0,914,180),(1,872,188),(1,810,183)]
    if refine:
        stitch=[(0,877,185),(1,840,190),(2,803,181)]
    ribbon(m,"Skirt / red stitch","red",stitch,4.7 if refine else 2.9,depth=(0,0,-5 if refine else -2))
    tie=[(-155,982,-49),(-165,843,-56),(-164,697,-68),(-171,617,-76),(-181,598,-80)]
    if refine:
        tie=[(-155,982,-49),(-164,843,-59),(-166,697,-66),(-170,631,-69),(-180,602,-77)]
    ribbon(m,"Skirt / long side tie","navy",tie,[15,14,14,13,1],
           (.96,0,.74) if refine else (.81,0,.79),(3,0,-3))
    if refine:
        for panel in m.parts:
            if panel.group=="skirt":
                x,y,z=panel.v.T
                z-=14*ease(z,10,162)
                if panel.name in ('Skirt / crossover','Skirt / asymmetric wrap'):
                    z-=7.*ease(y,982,1031)*ease(z,30,140)
                if panel.name in ('Skirt / knife pleats','Skirt / crossover','Skirt / asymmetric wrap'):
                    # Weight the front pleats down between the knees, kick out along
                    # the side seam and pull the wrap taut across the hip.
                    hem=ease(y,1028,861)
                    y+=hem*(24*ease(-x,143,210)-35*ease(z,60,159)*gauss(x,-24,123)
                            -14*ease(-z,60,125)*gauss(x,0,112))
                    if panel.name!='Skirt / knife pleats':
                        y+=hem*(14-6*ease(x,20,80))
                        x+=.11*(y-1030.)*ease(x,-156,32)
                        z+=5*hem*ease(z,60,154)
                    z+=hem*4.8*ease(z,53,145)
                    x*=1.-.029*hem
    for s,side in ((1,"L"),(-1,"R")):
        m.loft(side+" / shorts","lining",[(871,s*85,10,82,91),(962,s*84,3,64,81)] if refine else [(871,s*85,26,84,98),(962,s*84,20,84,105)],n=8 if refine else 10)

def legs(m,p,refine):
    for s,side in ((1,"L"),(-1,"R")):
        m.set_group("legs","leg",5)
        # Lateral silhouette and side silhouette are independently controlled along the leg.
        leg=np.array([
            (150,70,0,23,28),(205,70,-2,24,31),(276,74,-5,28,36),(344,79,-8,37,45),
            (419,82,-9,45,48),(471,81,-4,45,50),(519,77,8,41,48),
            (565,69,24,43,51),(598,69,26,44,51),(646,75,27,48,57),
            (715,81,28,57,67),(797,87,28,69,79),(872,88,26,77,94),(946,83,23,74,94)],float)
        leg[:,1]*=s
        leg[:,2]+=p["knee_z"]*gauss(leg[:,0],562,135)
        leg[:,3:]*=p["leg"]
        if refine:
            leg[-1,1]-=s*7
            leg[-1,2:5]=[5,64,76]
            leg[-2,2]-=11
            leg[-2,3]-=5
            leg[-2,4]-=8
            leg[:,3]*=np.cos(np.pi/10)
        limb=m.loft(side+" / leg","skin",leg,n=8 if refine else 10,shape=.94 if refine else 1.)
        if refine:
            limb.uv[:,1]=.45+.55*limb.uv[:,1]
        if s==1:
            thigh=leg.copy()
        m.set_group("socks","leg",4)
        if refine:
            f=p["leg"]
            m.loft(side+" / ankle sock","navy",[(118,s*70,-2,30,38),(181,s*70,-1,25*f+3,32*f+2),
                                                 (207,s*70,-2,24*f+3,31*f+2.5)],n=8)
        else:
            m.loft(side+" / ankle sock","navy",[(118,s*70,-2,30,35),(181,s*70,-1,27,32),
                                                 (207,s*70,-3,26,32)],n=9)
    m.set_group("thigh_pouch","leftUpperLeg",4)
    if refine:
        a=np.arange(8)*np.pi/4
        for tag,mat,base,dz,height in (("webbing","belt",802.,0.,18.),("diagonal","lining",774.,27.,14.)):
            rings=[]
            for y in [base,base+height]:
                h=y+dz*np.sin(a)
                x,z,rx,rz=[np.interp(h,thigh[:,0],v) for v in thigh[:,1:].T]
                rings.append(np.column_stack([x+(rx+4.)*np.sin(a),h,z+(rz+4.)*np.cos(a)]))
            m.tube("Thigh / "+tag,mat,rings)
    else:
        m.loft("Thigh / webbing","belt",[(803,87,28,76,85),(822,87,28,78,86)],n=12)
        m.loft("Thigh / diagonal","lining",[(763,85,29,72,81),(777,85,29,73,82)],n=12,
               warp=lambda r,a:r+np.stack((np.zeros_like(a),29+32*np.sin(a),a*0),axis=1)[None])
    if refine:
        pouch=m.block("Thigh / pouch","belt",(151,786,19),(42,99,65),.12,.16,n=8)
        flap=m.block("Thigh / pouch flap","lining",(169,809,15),(13,46,64),0,.16,6)
        stud=m.block("Thigh / fastener","gunmetal",(176,799,16),(7,7,9),0,.16,4)
        for panel in (pouch,flap,stud):
            panel.v[:,0]+=.119*(panel.v[:,1]-803)
    else:
        m.block("Thigh / pouch","belt",(158,777,19),(47,99,66),.12,.16,n=8)
        m.block("Thigh / pouch flap","lining",(179,802,15),(13,46,64),0,.16,6)
        m.block("Thigh / fastener","gunmetal",(186,790,16),(7,7,9),0,.16,4)

def shoes(m,p,refine):
    for s,side in ((1,"L"),(-1,"R")):
        m.set_group("shoes","shoe",4)
        cx=70*s
        sx=p["boot"]
        # Broad rounded toe box narrows to a high collar around the ankle.
        sole=[(0,cx,61,51*sx,121),(10,cx,62,55*sx,127),(36,cx,62,55*sx,126)]
        upper=[
            (33,cx,62,54*sx,124),(63,cx,58,53*sx,119),(77,cx,44,49*sx,102),
            (98,cx,21,44*sx,78),(135,cx,7,40*sx,61),(168,cx,-3,39*sx,47)]
        if refine:
            sole=[(0,cx,61,34*sx,96),(18,cx,62,54*sx,128),(36,cx,62,56*sx,131)]
            upper=[(33,cx,62,55*sx,129),(65,cx,60,55*sx,123),(79,cx,49,51*sx,107),
                   (98,cx,24,45*sx,78),(135,cx,7,40*sx,61),(178,cx,0,39*sx,47)]
        m.loft(side+" / platform sole","sole",sole,n=12,shape=.73)
        high=m.loft(side+" / high top","shoe",upper,n=12,shape=.78)
        heel=np.linspace(-1.78,1.79,7)+np.pi
        panel=[]
        for y,rz,rx,zc in ((56,122,54,58),(112,74,47,16)):
            sn,cs=np.sin(heel),np.cos(heel)
            panel.append(np.stack((cx+sx*rx*np.sign(sn)*abs(sn)**.78,
                    y+18*np.cos(heel*2),zc+rz*np.sign(cs)*abs(cs)**.78),axis=1))
        pts=np.array(panel)
        off=-np.stack((np.sin(heel),heel*0,np.cos(heel)),axis=1)*4
        if refine:
            # Longitudinal UVs keep the heel design off the vamp. Both shoe sides share their main seam.
            u=.5+.49*np.cos(np.arange(12)*np.pi/6)
            high.uv[:-2,0]=np.tile(u,6)
        else:
            m.sheet(side+" / red heel insert","red",pts,off)
        m.block(side+" / heel tab","red",(cx,147,-52),(16,53,9),0,n=4)
        # Raised red laces follow the instep. Painted stitches remain at smaller LOD.
        for j,(y,z) in enumerate(((89,122),(112,92),(135,74)) if refine else ((92,125),(113,92),(132,76))):
            for d in (-1,1):
                pts=[(cx-22,y-d*6,z+d*10-8),(cx,y+1,z+4),(cx+22,y+d*6,z-d*10-8)]
                if refine:
                    # Interpolate on the shoe's ridge so no cord floats at the toe.
                    pts=[]
                    ring=high.v[:-2].reshape(6,12,3)
                    for u in (-1.,0.,1.):
                        height=y+d*u*9
                        center=np.interp(height,ring[:,0,1],ring[:,0,2])
                        flank=np.interp(height,ring[:,1,1],ring[:,1,2])
                        pts.append((cx+u*21,height,center+4-(center-flank)*.85*abs(u)+d*(1-abs(u))*1.65))
                m.pipe(f"{side} / lace {j}.{d}","lace",pts,2.65,n=3,guide=(0,.7,.9))
        m.pipe(side+" / tongue loop","red",[(cx,139,64),(cx,169,41)],5.1,n=4)

def dress(m,p,refine):
    trunk(m,p,refine)
    coat(m,p,refine)
    arms(m,p,refine)
    skirt(m,p,refine)
    legs(m,p,refine)
    shoes(m,p,refine)
    if refine:
        for part in m.parts:
            if part.mat=='skin' and part.group not in ('legs','skull'):
                part.uv[:,1]*=.41
