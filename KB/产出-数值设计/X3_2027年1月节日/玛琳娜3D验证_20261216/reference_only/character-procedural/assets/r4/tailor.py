"""Refit selected pieces of the animation derivative in bind space, millimetres."""
import numpy as np
from geometry import ease, normals, unit
from export_vrm import accessor
from raster import tangents_for

def crown():
    # Reuse the 11x7 double-sided lining. Sweep the meridians from nape, over
    # the parting and down to the hidden hairline. Each row is centre/temple.
    stations = [
        (1442,-11, 14,1442,-2), (1480,-47,68,1480,-5),
        (1533,-69,85,1533,0), (1570,-71,87,1567,14),
        (1605,-56,82,1585,19), (1636,-34,78,1594,26),
        (1655,-6,77,1597,38), (1659,31,76,1593,49),
        (1647,68,74,1580,59), (1625,94,70,1571,65),
        (1588,112,64,1560,72)]
    a=np.linspace(-np.pi/2,np.pi/2,7)
    shell=[]
    for y,z,w,ey,ez in stations:
        shell.append(np.stack([w*np.sin(a)-2,ey+(y-ey)*np.cos(a),ez+(z-ez)*np.cos(a)],axis=1))
    shell=np.array(shell)
    direction=unit(np.cross(np.gradient(shell,axis=1),np.gradient(shell,axis=0)))
    return np.vstack((shell.reshape(-1,3),(shell-direction*2.6).reshape(-1,3)))

# Stations run from centre back round to the exposed front edge. The upper
# rows dip under the arms before rising towards the zip. All facings use
# this same cut, so their attachment points stay together when bending.
def jacket_pattern():
    half=np.array([
      [(0,939,-232),(93,928,-240),(181,905,-244),(259,889,-212),(283,865,-195),(275,859,-158),(249,835,-134),(224,809,-106)],
      [(0,977,-236),(91,963,-232),(179,943,-236),(240,921,-202),(268,902,-178),(264,890,-126),(238,864,-113),(222,855,-98)],
      [(0,1010,-210),(90,1001,-204),(168,983,-192),(206,956,-157),(234,950,-123),(234,942,-55),(226,948,5),(218,946,39)],
      [(0,1050,-186),(76,1045,-183),(137,1041,-159),(181,1047,-118),(194,1042,-61),(192,1042,10),(181,1036,64),(164,1036,88)],
      [(0,1112,-154),(76,1115,-148),(121,1114,-125),(152,1106,-92),(171,1109,-39),(167,1103,20),(155,1108,65),(138,1113,87)],
      [(0,1185,-144),(71,1180,-134),(116,1170,-111),(149,1161,-82),(169,1153,-40),(169,1152,25),(155,1164,68),(136,1184,91)],
      [(0,1221,-171),(80,1217,-162),(123,1203,-138),(146,1192,-85),(155,1172,-41),(153,1170,27),(147,1188,73),(133,1212,102)],
      [(0,1248,-184),(84,1253,-172),(133,1246,-140),(150,1225,-94),(155,1190,-40),(154,1190,31),(149,1211,83),(137,1238,111)],
      [(0,1317,-152),(83,1324,-149),(138,1335,-128),(151,1270,-100),(157,1200,-50),(151,1197,42),(157,1258,99),(133,1267,112)]
    ],float)
    return np.concatenate([half[:, :0:-1]*[-1,1,1],half],axis=1)

def jacket(name,v):
    shell=jacket_pattern()
    side=1 if name.startswith('L') else -1
    def align(path):
        rings=v.reshape(len(path),-1,3)
        rings+=np.array(path)[:,None,:]-rings.mean(axis=1,keepdims=True)
    if name in ('Jacket / open drape','Jacket / dropped collar','Jacket / ribbed hem'):
        rows={'Jacket / open drape':shell[1:-1],'Jacket / dropped collar':shell[-2:],
              'Jacket / ribbed hem':shell[:2]}[name].copy()
        if len(rows)>2:
            rows[0]+=.05*(shell[0]-rows[0])
            rows[-1]+=.08*(shell[-1]-rows[-1])
        inward=unit(rows*[1,0,1]+[0,0,30])*(-6)
        inward[:,[0,-1]]=[0,0,-6]
        if len(rows)==2:rows-=inward*.34
        v[:]=np.concatenate((rows,rows+inward)).reshape(-1,3)
    elif 'rear piping' in name:
        align(shell[-1,3:12]+[0,1,-3])
    elif 'zipper pull' in name:
        align([shell[0,-1]+[0,1,1],shell[0,-1]+[0,-23,-5]])
    elif 'zipper' in name:
        align(shell[:,7+side*7]+[0,0,3])
    elif 'side welt' in name:
        align((shell[2:5,7+side*4]+shell[2:5,7+side*3])*.5+[side*2,0,-2])
    elif 'lapel' in name:
        front=np.array([[133,1267,119],[187,1259,104],[133,1212,110],
                        [196,1210,92],[136,1184,99],[163,1127,78]])*[side,1,1]
        if 'piping' in name:align(front[[0,3,5]]+[0,0,1])
        else:v[:]=np.vstack((front,front-[0,0,6]))
    else:raise ValueError(name)

def fit(name,group,v):
    x,y,z=v.T
    if name=='Bob / underlayer':
        v[:]=crown()
    elif name in ('R / long lock','R / split tip'):
        tip=ease(y,1446,1352)
        z+=66*tip
        x-=14*tip
        y+=22*tip
    elif group=='arms':
        f=ease(abs(x),159,233)
        y+=f*(22-.55*(y-1312))
        z*=1-.43*f
    elif group=='sleeves':
        # Keep the upper puff out of the ribcage as the arms come down.
        if 'arm strap' in name or 'arm adjuster' in name:
            y[:]=1326+(y-1318)*.78
            z*=.88
            if 'arm strap' in name:
                # The forward half rides over the biceps. Tuck the back under the fold.
                z[[0,1,7,8,9,15]]+=[7,5,8,3,2,5]
                y[[5,13]]+=5
                y[[6,14]]=[1272,1276]
                z[[6,14]]=[7,7]
                y[[7,15]]-=8
            else:z+=6
        elif 'ruched' in name:
            f=ease(abs(x),211,244)*ease(abs(x),357,292)
            inner=ease(1320-y,-10,70)
            y+=f*(20+32*inner)+ease(abs(x),330,217)*(12+inner*25)
            z*=1-.12*f
            y[:10]=1330+(y[:10]-1330)*1.07
            y[6:10]-=19
            x[:10]+=np.sign(x[:10])*10
            x[-2]+=np.sign(x[-2])*10
            z[:10]*=1.04
            y[-2]=1281
            y[[6,7,8,9]]=[1294,1280,1280,1294]
            y[[0,4]]=[1353,1352]
    elif group=='jacket':
        jacket(name,v)
    elif group=='skirt':
        if name=='Skirt / red stitch':
            z+=20
            z[6:8]-=6
        elif name=='Skirt / long side tie':
            x-=44*ease(y,1012,911)
            z-=30
            v[[0,1,10,11]]+=[18,1,22]
        elif name=='Belt / diagonal':
            x-=24
            z+=11
            v[10:12]+=[15,0,-17]
            v[18:20]+=[24,0,6]
        elif name=='Skirt / ticket pocket':
            z+=21
            z[[2,3,8,9]]-=16
            v[-2]=v[:6].mean(0)
            v[-1]=v[6:12].mean(0)
        elif name=='Skirt / pull tab':
            z[6:8]-=6
        elif name=='Pull tab / stud':
            z-=3
        elif name in ('Skirt / asymmetric wrap','Skirt / crossover'):
            x*=1+.025*ease(y,1033,958)
            z+=(z-21)*.04*ease(y,1033,958)
            if name=='Skirt / crossover':
                z+=2.5
        elif name=='Skirt / knife pleats':
            z-=9*ease(y,958,1033)*ease(z,30,116)
        elif name=='Belt / waist':
            z+=9*ease(z,80,126)
        elif name=='Belt / buckle':
            z+=10
        elif name in ('Belt / keeper','Belt / button'):
            z+=9
        elif 'shorts' in name:
            x*=.95
        else:return False
    else:return False
    return True

def refit(doc,data,skin):

    changed=set()
    for prim in doc['meshes'][0]['primitives']:
        for rec in prim['extras']['pieces']:
            a=rec['startVertex']
            att={k:accessor(doc,data,i)[a:a+rec['vertices']] for k,i in prim['attributes'].items()}

            v=att['POSITION'].astype(float)*1000
            if fit(rec['name'],rec['group'],v):
                att['POSITION'][:]=v/1000
                changed.add(rec['name'])
    skin()

    for prim in doc['meshes'][0]['primitives']:
        pos,nrm,tan,uv=[accessor(doc,data,prim['attributes'][s])
                        for s in ('POSITION','NORMAL','TANGENT','TEXCOORD_0')]
        faces=accessor(doc,data,prim['indices']).reshape(-1,3)
        for piece in prim['extras']['pieces']:
            start=piece['startVertex']
            sl=slice(start,start+piece['vertices'])
            v=pos[sl].astype(float)*1000
            if piece['name'] not in changed:continue
            first=piece['startFace']
            f=faces[first:first+piece['faces']].astype(int)-start
            a,b,c=v[f].transpose(1,0,2)
            assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1e-5
            assert np.sum(np.cross(a,b)*c)>0,piece['name']
            pos[sl]=v/1000
            n=normals(v,f)
            nrm[sl]=n
            tan[sl]=tangents_for(v,n,uv[sl],f)
        acc=doc['accessors'][prim['attributes']['POSITION']]
        acc.update(min=pos.min(0).tolist(),max=pos.max(0).tolist())

