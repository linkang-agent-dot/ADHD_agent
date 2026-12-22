"""Procedural UV atlas painter. All color inputs are authored or sampled from the nine swatches."""
from collections import OrderedDict
from functools import lru_cache
import numpy as np
from geometry import gauss
from support import rgb

# Rectangles have independent gutters. Atlas rows for small accessories are generated below.
RECTS={
    "face":(0,0,384,396),"iris":(384,0,608,224),"sclera":(608,0,816,224),"cap":(816,0,1024,224),
    "skin":(0,396,192,896),"jacket":(192,396,384,896),
    "hair":(384,224,608,692),"garnet":(608,224,816,692),"under":(816,224,1024,692),
    "pleats":(384,692,544,896),"wrap":(544,692,704,896),"shoe":(704,692,864,896),
    "top":(864,692,1024,896)
}

def materials(pal):
    mats=OrderedDict()
    def mat(name,base,ink,width,rough=.7,metal=0,shade=(.71,.67,.69),rim=.05,clay="#C4C9D1",flat=0):
        base=pal.get(base,base)
        mats[name]=dict(name=name,color=base,outline=ink,width_mm=width,roughness=rough,metallic=metal,
                        shade=list(shade),rim=rim,clay=clay,flat=flat)
    skin=("#6A373B",.83,.8,0,(.9,.69,.68),.046)
    mat("face","skin",*skin,clay="#CCD0D9")
    mat("skin","skin","#743C37",1.04,.79,0,(.91,.68,.66),.052,clay="#C3C8D1")
    mat("ear","#F3B6AE","#80443C",.19,.83,shade=(.88,.6,.58))
    mat("sclera","#FFF9F9","#542C37",0.,.29,0,(.9,.82,.86),.01,clay="#D9DCE6",flat=.7)
    mat("iris","iris","#62202A",0.,.22,0,(.95,.86,.88),0,clay="#C8CED8",flat=.97)
    mat("lash","#24101A","#1A0C18",.08,.59,clay="#191C28",flat=.86)
    mat("brow","#401C22","#291118",.11,.72,clay="#353642",flat=.55)
    mat("lid","#99595C","#56272B",0.,.7,clay="#626370",flat=.68)
    mat("mouth","#7C383E","#5A1F21",0.,.7,clay="#6C6771",flat=.58)
    mat("hair","hair","#692029",.32,.39,.06,(.67,.43,.56),.117,clay="#4E5565")
    mat("garnet","hairShadow","#601B25",.31,.42,.05,(.66,.42,.5),.093,clay="#454B5C")
    mat("under","#8D2829","#531924",.44,.49,.04,(.62,.44,.48),.08,clay="#383F50")
    mat("cap","beret","#13162D",.97,.77,.01,(.45,.45,.55),.067,clay="#292F43")
    mat("capEdge","#22273E","#161326",.66,.42,.03,clay="#191E2E")
    mat("jacket","leather","#17161D",1.35,.27,.13,(.43,.44,.49),.128,clay="#636B7B")
    mat("lining","#211F24","#14151D",.72,.67,.05,(.62,.61,.64),.045,clay="#525969")
    mat("rib","#393937","#17161B",.88,.55,.04,(.49,.53,.53),.055,clay="#6F7580")
    mat("belt","#42403F","#201E21",.68,.39,.12,(.49,.53,.58),.09,clay="#5C6370")
    mat("silver","#B8B9AE","#403D41",.47,.26,.79,(.53,.56,.61),.13,clay="#A5ABB6")
    mat("gunmetal","#747778","#262630",.59,.27,.68,(.5,.53,.54),.11,clay="#858F9E")
    mat("navy","#2C355E","#161B36",1.,.58,.04,(.47,.51,.71),.06,clay="#565C6E")
    mat("pleats","pleats","#18192E",1.04,.59,.05,(.47,.48,.66),.061,clay="#636B80")
    mat("wrap","#F4F2EF","#524843",.89,.73,.02,(.68,.66,.72),.045,clay="#C6CBD2")
    mat("top","porcelain","#49393E",.62,.67,.02,(.7,.68,.72),.045,clay="#BFC4D0")
    mat("red","scarlet","#571724",.68,.42,.09,(.64,.44,.45),.095,clay="#888E9D")
    mat("lace","#A4382A","#5D1D1F",.36,.44,.01,(.68,.45,.47),.062,clay="#777D89")
    mat("shoe","#F8F6F4","#524B52",.9,.49,.03,(.73,.73,.8),.07,clay="#D5D7DE")
    mat("sole","#DFDDDF","#53525B",.76,.78,.01,(.72,.71,.8),.041,clay="#CED0DA")
    mat("white","porcelain","#483E41",.64,.61,.03,(.73,.7,.74),.05,clay="#C0C5D0")
    mat("fold","#72736D","#232122",.16,.24,.1,(.55,.57,.59),.06,clay="#9198A3")
    i=0
    for name,v in mats.items():
        if name not in RECTS:
            x=116*(i%8)
            y=896+64*(i//8)
            if y>=1024:
                # Save a pair of spare columns for last accessories.
                x,y=928,896+64*(i-16)
            v["rect"]=[x,y,x+(116 if x!=928 else 96),y+64]
            i+=1
        else:
            v["rect"]=list(RECTS[name])
    assert i<=18
    return mats

def atlas_uv(uv,rect):
    a,b,c,d=rect
    return (np.array([a+4.5,b+4.5])+uv*np.array([c-a-9,d-b-9]))/1024

def tint(base,c,amount):
    t=np.clip(amount,0,1)[...,None]
    return base*(1-t)+np.asarray(rgb(c))*t

def edge(z,low,high):
    a=np.clip((z-low)/(high-low),0,1)
    return a*a*(3-2*a)

def atlas(mats,refine=True):
    color=np.full((1024,1024,3),238,np.uint8)
    orm=np.full_like(color,(255,190,0))
    normal=np.full_like(color,(128,128,255))
    for name,m in mats.items():
        x0,y0,x1,y1=m["rect"]
        y,x=np.mgrid[y0:y1,x0:x1]
        u=np.clip((x-x0-4)/(x1-x0-9),0,1)
        v=np.clip((y-y0-4)/(y1-y0-9),0,1)
        t=2*u-1
        c=np.zeros_like(u)[...,None]+np.array(rgb(m["color"]))
        height=np.zeros_like(u)
        occ=np.ones_like(u)
        rough=np.full_like(u,m["roughness"])
        metal=np.full_like(u,m["metallic"])
        if name=="face":
            X=t*83
            H=v*265
            # Twin cheeks, warm lid tint, bridge light, reflected light below the mouth.
            c=tint(c,"#FCADB2",.38*gauss(abs(X),44,18)*gauss(H,189,12))
            c=tint(c,"#F49C94",.41*gauss(abs(X),33,21)*gauss(H,163,7))
            c=tint(c,"#FAD0C5",.58*gauss(X,0,5)*gauss(H,201,5))
            c=tint(c,"#FFF8F2",.75*gauss(X,2,1.4)*gauss(H,198,1.3))
            c=tint(c,"#EBA49D",.4*gauss(X,0,7)*gauss(H,227.5,1.4))
            occ-=.07*gauss(abs(X),36,24)*gauss(H,151,13)
        elif name=="skin":
            c=tint(c,"#F2ADA1",.32*abs(t)**2+.09*gauss(v,.55,.09))
            c=tint(c,"#FFF9EB",gauss(t,0,.5)*.12)
            if refine:
                # The lower chart is reserved for the legs. Soft knee blush and a hem shadow.
                h=150.+(1.-v)/.55*796
                c=tint(c,"#EEA094",.27*gauss(h,568+7*t,29)*gauss(t,0,.72))
                c=tint(c,"#FFF8EF",.48*gauss(h,578,15)*gauss(t,-.15,.38))
                c=tint(c,"#C98079",.24*edge(h,795-17*t,868-17*t))
                c=tint(c,"#FFDED6",.34*gauss(h,347,52)*gauss(t,.6,.24))
        elif name=="iris":
            q=2*v-1
            d=np.sqrt(t*t+q*q)
            a=np.arctan2(q,t)
            c=tint(c,"#9F232A",.84*edge(v,.72,.31))
            c=tint(c,"#561B2B",edge(v,.42,.12)*.87)
            c=tint(c,"#FF9B74",gauss(q,.59,.17)*gauss(t,0,.54)*.68)
            c=tint(c,"#FEAB72",(.5+.5*np.cos(31*a))*.11*gauss(d,.65,.24))
            c=tint(c,"#4D1422",edge(d,.79,1.01)*.97)
            c=tint(c,"#571523",edge(np.hypot(t/.286,(q+.025)/.41),1.01,.81))
            c=tint(c,"#8F2033",gauss(t,0,.15)*gauss(q,.12,.2))
            for dx,dy,r in [(-.32,-.27,.135),(.38,.37,.054),(-.45,.44,.035)]:
                c=tint(c,"#FFFDFC",edge(np.hypot(t-dx,q-dy),r,r*.77))
            height=3*(1-d*d)
        elif name=="sclera":
            c=tint(c,"#C49AA2",.5*edge(v,.33,0)+.26*abs(t)**3)
        elif name in ("hair","garnet","under"):
            # Discontinuous specular ribbons with a neighboring dark streak, locked to UVs.
            f={"hair":1,"garnet":.71,"under":.39}[name]
            c=tint(c,"#D1493F",f*gauss(v,.43,.26)*(.33+.26*gauss(t,-.3,.46)))
            c=tint(c,"#76202C",.68*edge(v,.64,1.1))
            c=tint(c,"#591623",.119*abs(t)**5+.081*gauss(t,.72,.029))
            dy=v-(.414+.015*np.cos(u*6)+.021*t)
            gate=(1-(abs(t-.07)/.91)**2)*(.53+.3*np.sin(16*u)+.09*np.sin(51*u)+.09*np.sin(109*u))
            mark=edge(abs(dy),.051*gate+.002,.046*gate-.002)*edge(gate,.1,.2)
            c=tint(c,"#FFA799",f*mark*.53)
            c=tint(c,"#F27F80",.5*f*gauss(v,.27+.029*t,.012)*edge(np.sin(19*u),.35,.61))
            c=tint(c,"#FF8C73",.25*f*gauss(t,-.56,.029)*gauss(v,.54,.15))
            c=tint(c,"#772228",.13*gauss(t,.39,.04)*gauss(v,.53,.15))
            height=.07*np.sin(23*u)+.81*(1-t*t)
            rough-=.14*mark*f
            occ-=.058*abs(t)**6
        elif name=="cap":
            c=tint(c,"#282D51",.38*edge(v,.45,1)+.22*abs(t)**3)
            c=tint(c,"#7583B4",.18*gauss(u,.62,.16)*gauss(v,.28,.23))
            height=.037*np.sin(x*2.6)*np.cos(y*2.1)
        elif name=="jacket":
            # Long, tapered broken reflections and narrow leather creases.
            c=tint(c,"#18191C",.28*gauss(t,.5,.48)+.08*v)
            z=u+.14*np.sin(9*v+5*u)+.025*np.sin(28*v+u*7)
            light=gauss(z,.34,.028)+.51*gauss(z,.67,.063)+.46*gauss(z,.75,.012)
            c=tint(c,"#8E918B",light*(.22 if refine else .53)*(.54+.44*np.cos(v*23+1.2)))
            c=tint(c,"#131619",.42*gauss(z,.405,.024))
            if refine:
                # Tight reflected slivers over the lapels and wide V folds across the back.
                edge_u=.5-abs(u-.5)
                w=v+.57*abs(u-.5)+.04*np.sin(t*12)
                slash=gauss(edge_u,.062+.036*np.sin(16*v+.35),.008)*(.5+.45*np.sin(24*v))
                chevron=edge(.43-abs(u-.5),0,.11)*gauss(w,.42,.019)
                slash+=gauss(edge_u,.088+.042*np.sin(28*v),.016)*gauss(v,.66,.12)
                # Broken, angular glints instead of a continuous satin wave.
                cut=edge(.31*np.sin(17*u+19*v)+.4*np.cos(27*v-10*u)+np.sin(67*u-9*v),-.15,.17)
                c=tint(c,"#A1A49D",(.73*slash+.81*chevron)*(.22+.78*cut))
                c=tint(c,"#121417",.48*gauss(w,.466,.025)+.37*gauss(w,.8,.05))
                c=tint(c,"#A1A59E",(.69*gauss(w,.23,.021)*gauss(t,0,.3)+.47*gauss(w,.81,.013))*cut)
                for v0,slope,width in ((.218,.49,.092),(.52,.39,.17),(.75,.72,.12)):
                    a=v-v0+slope*abs(u-.51)
                    crease=a+.009*np.sin(43*u+3*v0)
                    gate=gauss(abs(u-.5),.12+v0*.052,width)*(.61+.39*np.sin(u*35+v0*49))
                    sliver=edge(abs(crease),.017*gate+.001,.008*gate-.001)*edge(abs(t),.83,.18)
                    c=tint(c,"#0C0E13",.48*gauss(a-.024,0,.017))
                    c=tint(c,"#A3A49B",.75*sliver*gate)
                    height+=.03*gate
            height=2.1*np.sin(15*z)*np.sin(v*6.1)+.09*np.sin(x*.34+y*.27)
            if refine:
                height*=.32
            rough+=.044*np.cos(11*u+4*v)
            occ-=.12*gauss(z,.405,.024)
        elif name in ("wrap","top","pleats"):
            fold=np.cos(8*np.pi*u+v*.53)
            c=tint(c,"#12152D" if name=="pleats" else "#BCBAC3",.16*(fold+1)*(.7+.3*v))
            height=.66*fold
            if name=='pleats' and refine:
                foldphase=np.mod(6*np.arcsin(np.clip(t,-1,1))/np.pi+.02*v,1.)
                c=tint(c,'#12172E',.55*edge(foldphase,.57,.99)*edge(v,.15,.86))
                c=tint(c,'#596BB0',.26*gauss(foldphase,.12,.071)*edge(v,.19,.82))
            if name=="wrap":
                c=tint(c,"#A7A8AA",edge(abs(v-.83),.014,.008))
                c=tint(c,"#AD3D3A",edge(abs(v-.88),.015,.011))
            if name=="top":
                c=tint(c,"#7E838C",edge(abs(v-.92),.01,.002))
                if refine:
                    c=tint(c,"#2C355C",edge(abs(t),.70+.09*v,.727+.09*v))
                    c=tint(c,"#383539",edge(abs(t),.021,.01))
        elif name=="shoe" and refine:
            # The longitudinal chart maps back to toe. A forked red heel tab wraps both sides.
            q=.5-v
            seam=gauss(u,.66-.16*q,.012)+.46*gauss(u,.73-.12*q,.009)
            c=tint(c,"#A9ACBC",.61*seam+.2*gauss(v,.86,.1))
            c=tint(c,"#A3A5AF",.29*gauss(v,.89,.014))
            c=tint(c,"#B4BAC5",.46*edge(v,.21,.20))
            c=tint(c,"#FFFFFF",.99*edge(v,.18,.175))
            stripe=(v>.32+.52*u)&(v<.53+.55*u)&(u<.39)
            tail=(abs(u-.12-.39*(v-.44))<.046)&(v>.4)&(v<.98)
            c=tint(c,"#C13934",(stripe|tail).astype(float))
            c=tint(c,"#93272B",edge(u,.128,.018)*edge(v,.34,.26))
            # Stitches and paired loops on either side of the real raised laces.
            c=tint(c,"#D9D9DD",.72*gauss(u,.874,.019))
            # Topstitched, angled side panel. The chart is mirrored over the shoe's center.
            qx=u+.18*(v-.7)-.515
            qy=v-.18*(u-.5)-.68
            seam_box=np.maximum(abs(qx)/.122,abs(qy)/.147)
            c=tint(c,"#B2B7BF",.72*edge(abs(seam_box-1),.13,.046))
            c=tint(c,"#DADDE2",.6*edge(abs(seam_box-.70),.16,.06))
            for j in (.235,.402,.575):
                d=np.hypot((u-.919)*1.48,v-j)
                c=tint(c,"#8F2F2F",edge(d,.047,.027))
                c=tint(c,"#B74435",gauss(u,.965,.044)*gauss(v-j-.14*(u-.9),0,.021))
            height=-.85*seam+.6*gauss(u,.9,.1)
        elif name=="shoe":
            seam=gauss(abs(t),.54,.018)
            c=tint(c,"#A9ACB4",.62*seam+.16*gauss(v,.9,.15))
            height=-.7*seam
            for i in range(4):
                for s in (-1,1):
                    cord=gauss(v,.23+.14*i+s*.102*t,.012)*edge(abs(t),.47,.39)
                    c=tint(c,"#A3372E",cord)
                    height+=.75*cord
        elif name in ("rib","sole"):
            band=8*u if name=="rib" else 4*v
            height=.27*np.sin(band*2*np.pi)
            c=tint(c,"#1F2935" if name=="rib" else "#75798B",.24*edge(np.sin(band*2*np.pi),.71,.98))
        elif name=="belt":
            c=tint(c,"#A99A88",.23*edge(abs(v-.5),.39,.43))
            height=.5*gauss(v,.5,.32)
        elif name=="lace":
            height=.098*np.sin(46*v+15*u)
        gy,gx=np.gradient(height)
        deriv=np.stack((-gx,gy,np.ones_like(gx)),axis=2)
        deriv/=np.linalg.norm(deriv,axis=2,keepdims=True)
        dst=np.s_[y0:y1,x0:x1]
        color[dst]=np.clip(np.rint(c),0,255)
        orm[dst]=np.clip(np.rint(255*np.stack((occ,rough,metal),axis=2)),0,255)
        normal[dst]=np.rint(127.5+127.5*deriv)
    return color,orm,normal
