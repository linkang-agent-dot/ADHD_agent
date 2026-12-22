import bpy,sys,os,math,json
from pathlib import Path
from mathutils import Vector as V,Euler
from math import pi,sin,cos,sqrt
R=Path(__file__).resolve().parents[1];D=R/'成品';W=R/'过程'; BF=R.parent/'黑五黑金门头_20261019'
sys.path.insert(0,str(BF/'脚本'))
import render_door as rd
os.environ.update(DOOR_EMIS='1.0',DOOR_SUN='3.0',DOOR_AMB='1.0')
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
tiles='tile silver gold snow glow door blue sky jewel flag fir red rock band ice wood'.split()
TAU=2*pi
def mid(points):return sum([V(p) for p in points],V())/len(points)
class Geometry:
 def __init__(self,part):
    self.part=part;self.v=[];self.f=[];self.uv=[];self.cache={}
 def face(self,pts,t,normal,uv=None):
    pts=list(map(V,pts))
    if uv is None:uv=[(0,0),(1,0),(1,1),(0,1)][:len(pts)]
    if (pts[1]-pts[0]).cross(pts[2]-pts[0]).dot(V(normal))<0:pts.reverse();uv=list(reversed(uv))
    k=tiles.index(t);ids=[]
    for p in pts:
        a=tuple(round(q,6) for q in p)
        if a not in self.cache:self.cache[a]=len(self.v);self.v.append(a)
        ids.append(self.cache[a])
    if len(set(ids))<len(ids):raise ValueError(str(pts))
    self.f.append(ids)
    self.uv.extend([((k%4*256+5+u*246)/1024,1-(k//4*256+5+(1-v)*246)/1024) for u,v in uv])
 def finish(self):
    name='Furniture_'+self.part+'_Skin16';m=bpy.data.meshes.new(name);m.from_pydata(self.v,[],self.f);m.update()
    layer=m.uv_layers.new(name='UVMap')
    for i,uv in enumerate(self.uv):layer.data[i].uv=uv
    m.calc_loop_triangles()
    print('MODEL',name,len(m.loop_triangles),flush=True)
    o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o)
    mat='Furniture_'+('Door' if self.part=='Door' else 'Wall_Column')+'_Skin16'
    if not bpy.data.materials.get(mat):
        ma=rd.make_mat(mat,str(D/(mat+'.png')),False);ma.node_tree.nodes.get('Image Texture').image.pack()
    m.materials.append(bpy.data.materials[mat])
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    # Bake Blender's existing loop triangles into the export copy to keep Geometry and Model names equal.
    tri=[tuple(f.vertices) for f in m.loop_triangles]
    uv=[tuple(layer.data[j].uv) for f in m.loop_triangles for j in f.loops]
    m.name=name+'_editable'
    ready=bpy.data.meshes.new(name);ready.from_pydata(self.v,[],tri);ready.update()
    uv_layer=ready.uv_layers.new(name='UVMap')
    for j,coord in enumerate(uv):uv_layer.data[j].uv=coord
    ready.materials.append(m.materials[0]);o.data=ready
    bpy.context.view_layer.update()
    bpy.ops.export_scene.fbx(filepath=str(D/(name+'.fbx')),use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',use_mesh_modifiers=True,use_triangles=False,add_leaf_bones=False,bake_anim=False,path_mode='STRIP')
    o.data=m;bpy.data.meshes.remove(ready);m.name=name
    return o
def box(x,y,z,a,b,c,t,front=None):
 X=a/2;Y=b/2;Z=c/2
 for d in [-1,1]:
    g.face([(x-d*X,y+d*Y,z-Z),(x+d*X,y+d*Y,z-Z),(x+d*X,y+d*Y,z+Z),(x-d*X,y+d*Y,z+Z)],front or t,(0,d,0))
    g.face([(x+d*X,y-Y,z-Z),(x+d*X,y+Y,z-Z),(x+d*X,y+Y,z+Z),(x+d*X,y-Y,z+Z)],t,(d,0,0))
    g.face([(x-X,y-Y,z+d*Z),(x+X,y-Y,z+d*Z),(x+X,y+Y,z+d*Z),(x-X,y+Y,z+d*Z)],t,(0,0,d))
def lathe(x,y,rings,ts,n=12,cap=True,repeat=1):
 def p(q,i):return V((x+q[0]*sin(TAU*i/n),y+q[0]*cos(TAU*i/n),q[1]))
 for j,(a,b) in enumerate(zip(rings,rings[1:])):
    for i in range(n):
        u=i% (n//repeat)/(n//repeat);v=u+1/(n//repeat)
        no=((b[1]-a[1])*sin(TAU*(i+.5)/n),(b[1]-a[1])*cos(TAU*(i+.5)/n),a[0]-b[0])
        g.face([p(a,i),p(a,i+1),p(b,i+1),p(b,i)],ts[j] if isinstance(ts,list) else ts,no,[(u,j/(len(rings)-1)),(v,j/(len(rings)-1)),(v,(j+1)/(len(rings)-1)),(u,(j+1)/(len(rings)-1))] if ts=='sky' else [(u,0),(v,0),(v,1),(u,1)])
 if cap:
    for j in [0,-1]:
        q=rings[j];g.face([p(q,i) for i in range(n)],ts[j] if isinstance(ts,list) else ts,(0,0,-1 if j==0 else 1),[(.5+.49*sin(TAU*i/n),.5+.49*cos(TAU*i/n)) for i in range(n)])
def rod(a,b,r,t,n=5,r2=None,caps=False):
 a,b=V(a),V(b);w=(b-a).normalized();u=w.orthogonal().normalized();v=w.cross(u)
 def p(i):return u*cos(TAU*i/n)+v*sin(TAU*i/n)
 for i in range(n):
    aa,bb=p(i),p(i+1)
    if r2==0:g.face([a+r*aa,a+r*bb,b],t,aa+bb,[(0,0),(1,0),(.5,1)])
    else:g.face([a+r*aa,a+r*bb,b+(r2 or r)*bb,b+(r2 or r)*aa],t,aa+bb)
 if caps:
    for c,d,h in [(a,r,-w),(b,r2 or r,w)]:g.face([c+p(i)*d for i in range(n)],t,h,[(.5+.48*sin(i*TAU/n),.5+.48*cos(i*TAU/n)) for i in range(n)])
def ring(x,y,z,r,R,t,n=20,arc=TAU):
 def p(i,a):return (x+a*cos(arc*i/n),y,z+a*sin(arc*i/n))
 for i in range(n):g.face([p(i,r),p(i+1,r),p(i+1,R),p(i,R)],t,(0,1,0),[(.5+.486*(q/R)*cos(arc*j/n),.5+.486*(q/R)*sin(arc*j/n)) for j,q in [(i,r),(i+1,r),(i+1,R),(i,R)]])
def disc(x,y,z,r,t,n=20):
 g.face([(x+r*cos(i*TAU/n),y,z+r*sin(i*TAU/n)) for i in range(n)],t,(0,1,0),[(.5-.5*cos(i*TAU/n),.5+.5*sin(i*TAU/n)) for i in range(n)])
def star(x,y,z,r,t='gold',n=8):
 def p(i):
    a=i*pi/n;rad=r*(.35 if i%2 else 1 if i%4==0 else .73)
    return (x+rad*sin(a),y,z+rad*cos(a))
 for side in (-1,1):
    for i in range(2*n):g.face([p(i),p(i+1),(x,y+side*r*.32,z)],t,(0,side,0),[(0,0),(.98,.2),(.4,.95)])
def beam(path,r,t,n=4):
 for a,b in zip(path,path[1:]):rod(a,b,r,t,n)
def strip(A,B,t,normal,jump=1):
 n=len(A)-1
 for i in range(n):
    u=(i%jump)/jump;v=u+1/jump
    g.face([A[i],A[i+1],B[i+1],B[i]],t,normal,[(u,0),(v,0),(v,1),(u,1)])

def bay(x):
 def path(r,z):return [(x+r*sin(-1.18+i*2.36/8),-.087+r*cos(-1.18+i*2.36/8),z) for i in range(9)]
 for z,h,r,m in [(.13,.29,.988,'blue'),(.42,.065,1.01,'silver'),(.485,1.025,.976,'glow'),(1.51,.07,1.016,'gold'),(1.58,.1,.99,'blue'),(1.68,.055,1.03,'snow')]:
    strip(path(r,z),path(r,z+h),m,(0,1,0),4 if m in ('glow','blue') else 1)
    strip(path(r,z+h),path(.86,z+h+.015),m,(0,0,1))
    strip(path(.86,z),path(r,z),m,(0,0,-1))
 for z in [.82,1.17]:strip(path(.991,z-.018),path(.991,z+.018),'wood',(0,1,0))
 for i,(a,b) in enumerate(zip(path(.981,.475),path(.981,1.53))):rod(a,b,.029 if i not in (0,8) else .06,'gold' if i%2==0 else 'wood',5)
 for z in [.13,1.705]:
    pts=path(1.02,z)
    g.face(pts,'snow' if z>1 else 'rock',(0,0,1),[(i/8,sin(i*pi/8)) for i in range(9)])
 for side in (-1,1):
    box(x+side*.923,.332,1.03,.09,.11,1.38,'silver')
    star(x+side*.47,.812,.285,.115,'ice',4)
def entrance():
 # One continuous soffit from the back trim around the ellipse to the approach.
 r=.82;rise=.285;spring=2.077;N=16
 def pt(i,y,d=0):
    a=pi*i/N
    return ((r+d)*cos(a),y,spring+(rise+d)*sin(a))
 for side in (-1,1):
    for a,b,mat in [(0,.026,'gold'),(.026,.117,'blue'),(.117,.153,'silver')]:
        x=side*(r+(a+b)/2)
        box(x,.104,(spring+.04)/2,b-a,.894,spring-.04,mat,'ice' if mat=='blue' else mat)
    for z in (.207,1.997):box(side*.897,.109,z,.194,.931,.139,'silver','band')
    for y in [.552,-.344]:
        for a,b,t in [(0,.026,'gold'),(.026,.117,'blue'),(.117,.153,'silver')]:
            if side<0:continue
            for i in range(N):g.face([pt(i,y,a),pt(i+1,y,a),pt(i+1,y,b),pt(i,y,b)],t,(0,y,0),[(i%4/4,.1),(i%4/4+.25,.1),(i%4/4+.25,.86),(i%4/4,.86)])
    # Inward-facing jamb panel. Front/back trim joins the arched reveals.
    x=side*(r-.002)
    g.face([(x,-.344,.04),(x,.552,.04),(x,.552,spring),(x,-.344,spring)],'blue',(-side,0,0))
    for z in (.215,1.995):box(side*.817,.1,z,.035,.888,.069,'gold')
 for i in range(N):
    a=pi*(i+.5)/N
    for d,t,sign in [(0,'blue',-1),(.153,'silver',1)]:
        g.face([pt(i,-.344,d),pt(i+1,-.344,d),pt(i+1,.552,d),pt(i,.552,d)],t,(sign*rise*cos(a),0,sign*r*sin(a)))
    for y in [-.203,.203]:
        x1,_,z1=pt(i,y,.134);x2,_,z2=pt(i+1,y,.134)
        g.face([(x1,y,z1),(x2,y,z2),(x2,y,2.578-.313*x2*x2),(x1,y,2.578-.313*x1*x1)],'blue',(0,y,0))
 for side in [-1,1]:
    box(side*1.003,0,2.154,.115,.415,.32,'blue')
 star(0,.567,2.456,.082,'ice',4)
def roof():
 xs=[-3.01,-2.92,-2.79,-2.57,-2.26,-1.89,-1.48,-1.05,-.55,0,.55,1.05,1.48,1.89,2.26,2.57,2.79,2.92,3.01]
 def h(x):return 2.21+.414*max(0,1-(x/1.25)**2)+.95*(abs(x)/3.01)**8
 def P(i,y,d):return (xs[i],y,h(xs[i])+d)
 def line(y,d):return [P(i,y,d) for i in range(len(xs))]
 for s in [1,-1]:
    front=line(.734*s,.1);top=[(x,0,3.01+.32*(abs(x)/3)**7) for x in xs]
    strip(front,top,'tile',(0,s,1),3)
    strip(line(.74*s,-.056),front,'blue',(0,s,0),3)
    strip(line(.745*s,-.056),line(.745*s,-.023),'silver',(0,s,0))
    strip(line(.741*s,-.055),[(x,.2*s,h(x)-.055) for x in xs],'blue',(0,0,-1),3)
    for k in (slice(0,8),slice(11,None)):
        strip([(x,.201*s,1.997) for x in xs[k]],line(.201*s,.01)[k],'blue',(0,s,0),3)
    for i in range(18):
        a,b=front[i],front[i+1]
        for k,q in [(0,.5),(.5,1)]:
            j=i*2+int(k*2)
            def sn(t,j):return V(a).lerp(V(b),t)+V((0,.028*s,.024+.027*sin(j*2.23)))
            u,v=sn(k,j),sn(q,j+1)
            g.face([u,v,v+V((0,-s*.133,.054+.071*(1-(abs(v.x)/3)**5)+.031*cos(j+1))),u+V((0,-s*.133,.054+.071*(1-(abs(u.x)/3)**5)+.031*cos(j)))],'snow',(0,s,1))
            g.face([u,v,v-V((0,0,.057+.027*sin(j+1))),u-V((0,0,.057+.027*sin(j)))],'snow',(0,s,0))
            if s==1 and j%3!=0 and abs(u.x)>.86:rod(u,u-V((0,0,.108+.1*(.5+.5*sin(j*5)))),.033,'ice',4,0)
    for x in [-3.01,3.01]:
        g.face([(x,0,3.33),(x,.734*s,3.26),(x,.734*s,3.106),(x,0,3.106)],'silver',(x,0,0))
 for s in [-1,1]:
    x=s*3.01
    seq=[(x,.745,3.176),(s*3.046,.745,3.313),(s*3,.745,3.421),(s*2.90,.745,3.442),(s*2.853,.745,3.376),(s*2.907,.745,3.335)]
    beam(seq,.039,'silver',6)
    box(2.956*s,0,2.524,.106,.405,1.06,'blue')
    for i in range(3):
        a=s*(1.02+i*.686);z=h(a)-.043
        box(a,.711,z-.24,.22,.035,.39,'blue','flag')
        g.face([(a-.11,.73,z-.435),(a+.11,.73,z-.435),(a,.73,z-.57)],'blue',(0,1,0),[(0,1),(1,1),(.5,0)])
        for b in [-1,1]:rod((a+b*.11,.735,z-.435),(a,.735,z-.57),.009,'gold',4)
        c=a+s*.34;v=h(c)-.055
        rod((c,.71,v),(c,.71,v-.094),.012,'gold',4)
        lathe(c,.71,[(.092,v-.25),(.055,v-.191),(.04,v-.094)],['gold','silver'],7,False)
        rod((c,.71,v-.235),(c,.71,v-.284),.026,'gold',5,0)
def dome():
 start=len(g.v)
 lathe(0,0,[(1.052,2.91),(1.052,3.13),(1.127,3.14),(1.127,3.224),(1.034,3.25)],['glow','blue','silver','snow'],24,False,6)
 angles=[0,.36,.73,1.083,1.38,1.524]
 def d(a):return (1.045*cos(a),3.222+.813*sin(a))
 lathe(0,0,[d(a) for a in angles],'sky',24,False,6)
 for i in range(8):
    a=TAU*i/8
    beam([(r*sin(a),r*cos(a),z) for r,z in map(d,angles)],.018,'silver',4)
    rod((1.055*sin(a),1.055*cos(a),2.942),(1.055*sin(a),1.055*cos(a),3.19),.035,'blue',5)
 for a in angles[1:3]:
    r,z=d(a);lathe(0,0,[(r+.027,z-.015),(r-.001,z+.015)],'silver',24,False)
 lathe(0,0,[(.14,4.015),(.092,4.083),(.032,4.12)],'gold',10,False)
 star(0,0,4.282,.247)
 for i in range(start,len(g.v)):
    x,y,z=g.v[i];g.v[i]=(x,y*.792-.145,z)
def helm():
 start=len(g.v);z=2.659;y=1.005
 rod((0,.51,z),(0,.999,z),.407,'blue',20)
 for i in range(8):
    a=TAU*i/8;u=V((sin(a),0,cos(a)));c=V((0,y,z))
    rod(c+.21*u,c+.663*u,.036,'silver',6)
    rod(c+.576*u,c+.673*u,.067,'gold',5,.086)
    rod(c+.673*u,c+.788*u,.086,'ice',5,0)
 ring(0,y+.025,z,.405,.55,'silver',24)
 for r in [.402,.55]:
    A=[(r*cos(i*TAU/24),y+.025,z+r*sin(i*TAU/24)) for i in range(25)]
    for i in range(24):
        a,b=A[i:i+2];g.face([a,b,V(b)-V((0,.101,0)),V(a)-V((0,.101,0))],'gold',V(mid([a,b]))-V((0,y,z)))
 disc(0,y+.048,z,.35,'jewel',24)
 for i in range(8):
    a=(i+.5)*TAU/8;x=.48*cos(a);h=z+.48*sin(a)
    rod((x,1.029,h),(x,1.079,h),.036,'ice',4,0)

 for i in range(start,len(g.v)):
    x,y,h=g.v[i];g.v[i]=(.797*x,y,3.018+.797*(h-z))
def festive(s):
 x=1.191*s;y=.901
 lathe(x,y,[(.15,.11),(.17,.296)],'wood',8)
 for j in range(4):
    r=.318-.049*j;z=.24+j*.195
    lathe(x,y,[(r*.73,z-.03),(r,z),(r*.67,z+.141),(r*.61,z+.15),(.018,z+.362)],['fir','fir','snow','fir'],8,False,2)
    for i in range(3):
        a=i*1.37+j*.31
        X=x+r*.87*cos(a);Y=y+r*.87*sin(a);h=z+.067
        rod((X,Y,h-.048),(X,Y,h),.009,'red' if (i+j)%2 else 'gold',5,.052)
        rod((X,Y,h),(X,Y,h+.048),.052,'red' if (i+j)%2 else 'gold',5,0)
 star(x,y,1.201,.119,'gold',5)
 for j,(dx,Y,w,h) in enumerate([(-.21,1.059,.22,.209),(.062,1.12,.194,.155),(.319,.872,.241,.242)]):
    X=x+dx*s;z=.116+h/2
    box(X,Y,z,w,w,h,'red' if j!=1 else 'blue')
    box(X,Y,z+h*.388,w+.017,w+.017,h*.223,'red' if j!=1 else 'blue')
    box(X,Y,z,.043,w+.023,h+.008,'gold');box(X,Y,z,w+.023,.041,h+.01,'gold')
    for sign in (-1,1):rod((X,Y,z+h/2),(X+sign*.063,Y,z+h/2+.04),.014,'gold',4,.03,False)
def main():
 box(0,.338,.02,.8*2,1.78,.04,'wood','gold')
 for sign in [-1,1]:
    box(sign*2.005,-.035,1.061,2.07,.52,1.89,'blue')
    box(sign*1.92,.338,.059,2.24,1.78,.118,'rock','blue')
    box(sign*1.94,.25,.302,1.94,.1,.368,'band')
    box(sign*1.94,.237,1.946,1.94,.1,.336,'blue')
 for s in [-1,1]:
    box(2.843*s,.278,1.107,.148,.21,1.96,'blue','band')
    for h in [.3,1.81,2.064]:box(2.843*s,.278,h,.213,.246,.082,'silver')
    bay(s*1.844)
    festive(s)
 entrance();roof();dome();helm()
def wall():
 # exact butt ends at -3.04 and 3.06
 for z,h,depth,t in [(.143,.286,.444,'blue'),(.314,.056,.47,'silver'),(.995,1.306,.351,'rock'),(1.688,.08,.449,'silver'),(1.807,.158,.457,'band'),(1.943,.114,.5,'snow')]:
    box(.01,0,z,6.1,depth,h,t)
 for i in range(-2,3):
    x=.01+i*1.196
    box(x,0,1.011,1.083,.367,1.14,'blue','glow' if i%2==0 else 'door')
    for a in [-1,1]:
        box(x+a*.544,0,1.011,.046,.393,1.207,'silver')
        box(x,0,1.011+a*.571,1.068,.394,.036,'silver')
    box(x,0,.407,1.149,.452,.064,'blue')
 for i in range(4):box(.01+1.196*(i-1.5),0,1,.058,.416,1.31,'blue')
def column():
 box(0,0,1.10,1.04,.343,1.86,'blue')
 for z,h,w,t in [(.095,.19,1.04,'rock'),(.242,.104,1,'silver'),(.366,.144,.94,'band'),(.477,.078,.88,'silver'),(1.136,1.24,.797,'wood'),(1.791,.07,.858,'gold'),(1.883,.114,.94,'band'),(1.981,.082,1.024,'silver'),(2.087,.13,1.04,'blue'),(2.206,.108,1.04,'snow')]:
    box(0,0,z,w,w,h,t)
 for a in [-1,1]:
    for b in [-1,1]:
        rod((a*.38,b*.38,.506),(a*.38,b*.38,1.781),.048,'silver',6)
    box(0,a*.419,1.169,.626,.055,.676,'silver','door')
    box(a*.419,0,1.169,.055,.626,.676,'silver','door')
    for z in [.668,1.61]:box(0,a*.411,z,.662,.06,.044,'silver')
def render(path,yaw=28,pitch=28,tav=False):
 s=bpy.context.scene
 objs=[o for o in s.objects if o.type=='MESH' and not o.hide_render]
 bpy.context.view_layer.update()
 pts=[o.matrix_world@V(c) for o in objs for c in o.bound_box]
 lo=V([min(v[i] for v in pts) for i in range(3)]);hi=V([max(v[i] for v in pts) for i in range(3)])
 c=(lo+hi)/2;size=(hi-lo).length
 camd=bpy.data.cameras.new('Studio');camd.type='ORTHO';camd.ortho_scale=size*(1.05 if tav else 1.1 if pitch else .887)
 cam=bpy.data.objects.new('Camera',camd);s.collection.objects.link(cam)
 a,b=math.radians(yaw),math.radians(pitch);d=V((-sin(a)*cos(b),-cos(a)*cos(b),-sin(b)))
 cam.location=c-d*size*3;cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler();camd.clip_end=size*10
 s.camera=cam
 if not s.world:
    s.world=bpy.data.worlds.new('world')
 s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[1].default_value=1
 if 'SunMain' not in s.objects:
    l=bpy.data.lights.new('SunMain','SUN');l.energy=3
    sun=bpy.data.objects.new('SunMain',l);s.collection.objects.link(sun);sun.rotation_euler=Euler((pi/4,0,pi/6))
 s.render.engine='BLENDER_EEVEE_NEXT';s.eevee.taa_render_samples=20
 s.render.resolution_percentage=100
 s.render.film_transparent=True;s.render.resolution_x=3456 if tav else 1280;s.render.resolution_y=800 if tav else 1280
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.view_settings.view_transform='Standard'
 s.render.filepath=str(W/(path+'.png'));bpy.ops.render.render(write_still=True)
def old(k):
 path=R/'参考_Skin06' if k=='06' else BF/('源_Skin'+k)
 f=next(path.glob('Furniture_Door*.fbx'))
 bpy.ops.import_scene.fbx(filepath=str(f))
 tex=next(file for file in path.glob('Furniture_Door*') if file.suffix.lower() in ('.png','.tga'))
 ma=rd.make_mat('original',str(tex),True)
 for o in bpy.context.scene.objects:
    if o.type=='MESH':o.data.materials.clear();o.data.materials.append(ma)
 render('Skin'+k)
if 'old' in args:
 for k in ['06','10','13']:
    bpy.ops.wm.read_factory_settings(use_empty=True);old(k)
else:
 objs=[]
 for name,func in [('Door',main),('Wall',wall),('Column',column)]:
    g=Geometry(name)
    if name=='Wall':tiles[4:6]=['glow','door']
    func();objs.append(g.finish())
 door,w,col=objs
 w.location.x=7.12;col.location.x=3.56
 for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.type='MATERIAL'
        area.spaces.active.overlay.show_overlays=False
        a=area.spaces.active.region_3d;a.view_distance=10;a.view_location=(1.2,0,2.15);a.view_rotation=V((-.32,-1,-.24)).to_track_quat('-Z','Y');a.view_perspective='ORTHO'
 bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=door
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(D/'Skin16.blend'))
 if 'render' in args:
    w.hide_render=True;col.hide_render=True
    render('door28');render('door0',0,0)
    w.hide_render=False;col.hide_render=False
    def duplicate(o,x):
        a=o.copy();a.location.x=x;bpy.context.scene.collection.objects.link(a)
    w.location.x=7.12
    for sgn in [1,-1]:
        if sgn<0:duplicate(w,-7.14);duplicate(col,-3.56)
        duplicate(col,sgn*10.70)
        duplicate(w,sgn*14.27-.01)
    render('tavern',5,15,True)





