import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from scene import *
clear()
verts=[];faces=[];uv=[]
def poly(points,key):
    start=len(verts)
    verts.extend(points)
    faces.append(tuple(range(start,len(verts))))
    x,y,w,h=rect[key]
    uv.append([(a/1024,1-b/1024) for a,b in [(x,y+h),(x+w,y+h),(x+w,y),(x,y)]][:len(points)])
def block(x,y,z,w,d,h,key,top=None,bevel=0,ratio=1):
    l=w/2;r=d/2;c=bevel
    outline=[(-l,-r),(l,-r),(l,r),(-l,r)] if not c else [(-l+c,-r),(l-c,-r),(l,-r+c),(l,r-c),(l-c,r),(-l+c,r),(-l,r-c),(-l,-r+c)]
    a=[(x+i,y+j,z) for i,j in outline]
    b=[(x+i*ratio,y+j*ratio,z+h) for i,j in outline]
    for i in range(len(a)):poly([a[i-1],a[i],b[i],b[i-1]],key)
    for i in range(1,len(a)-1):
        poly([a[0],a[i+1],a[i]],key)
        cap=[b[0],b[i],b[i+1]]
        poly(cap,top or key)
        u,v,W,H=rect[top or key]
        uv[-1]=[((u+W*(.5+(px-x)/(w*ratio)))/1024,1-(v+H*(.5+(py-y)/(d*ratio)))/1024) for px,py,_ in cap]
def gem(x,y,z,w,h,key):
    a=[(x+w,y,z),(x,y,z+h),(x-w,y,z),(x,y,z-h)]
    for i in range(4):poly([a[i],a[i-1],(x,y+.062,z)],key)
def finish(k,limit):
    me=bpy.data.meshes.new(k)
    me.from_pydata(verts,[],faces)
    layer=me.uv_layers.new()
    for p,coords in zip(me.polygons,uv):
        for i,t in zip(p.loop_indices,coords):layer.data[i].uv=t
    o=bpy.data.objects.new(k,me)
    bpy.context.collection.objects.link(o)
    surface(o,'Wall_Column')
    me.calc_loop_triangles()
    print(k,len(me.loop_triangles))
    assert len(me.loop_triangles)<=limit
    export(o,k)
    verts.clear();faces.clear();uv.clear()
rect=json.loads((D/'regions.json').read_text())
for i in range(4):
    x=.01+(i-1.5)*1.525
    block(x,0,.27,1.525,.32,1.41,'blue')
    if i in (0,3):
        block(x,.172,.435,1.20,.04,1.05,'window')
        for h in (.4,1.48):block(x,.19,h,1.31,.06,.08,'brass')
    else:
        block(x,.167,.44,1.27,.03,1.04,'blue')
        block(x,.19,.635,.66,.032,.66,'ice')
        for h in (.405,1.48):block(x,.19,h,1.31,.06,.07,'gold')
for i in range(1,4):
    x=-3.04+i*1.525
    block(x,0,.24,.15,.42,1.46,'blue')
    gem(x,.187,.98,.086,.23,'ice')
    for z in [.38,1.45]:block(x,0,z,.21,.46,.12,'gold')
for z,h,d,k in [(0,.22,.49,'stone'),(.22,.08,.46,'gold'),(1.65,.07,.46,'gold'),(1.72,.2,.48,'tile'),(1.92,.08,.5,'snow')]:
    for i in range(4):block(.01+(i-1.5)*1.525,0,z,1.525,d,h,k)
finish('Wall',600)
for z,h,w,key,r in [(0,.18,1.04,'stone',1),(.18,.08,1,'gold',1),(.26,.2,.96,'blue',.78),(.46,.08,.82,'brass',1),(.54,.92,.73,'pane',1),(1.46,.09,.84,'gold',1),(1.55,.17,.8,'blue',1.22),(1.72,.08,1,'brass',1),(1.8,.32,.91,'window',1),(2.12,.06,1,'gold',1),(2.18,.08,1.04,'snow',.9)]:
    block(0,0,z,w,w,h,key,bevel=w*.16,ratio=r)
for i in [-1,1]:
    for j in [-1,1]:
        block(.26*i,.26*j,.52,.14,.14,.98,'brass')
gem(0,.365,1,.218,.405,'gold')
gem(0,.392,1,.159,.33,'ice')
finish('Column',800)
