import bmesh,numpy as np
def refine(o):
    bm=bmesh.new()
    bm.from_mesh(o.data)
    uv=bm.loops.layers.uv.active
    img=o.data.materials[0].node_tree.nodes.get('Image Texture').image
    pixels=np.array(img.pixels[:],dtype='f').reshape(-1,4)[:,:3]
    def color(rgb):
        target=(np.array(rgb)/255)**2.2
        i=int(((pixels-target)**2).sum(1).argmin())
        return ((i%1024+.5)/1024,(i//1024+.5)/1024)
    hues=list(map(color,[(255,229,130),(241,158,42),(255,245,191),(201,115,32),(94,71,103),(171,146,156)]))
    def tri(a,b,c,k):
        f=bm.faces.new((a,b,c))
        for loop,(u,v) in zip(f.loops,[(0,0),(.00006,0),(0,.00006)]):
            x,y=hues[k]
            loop[uv].uv=(x+u,y+v)
    def remove(p):
        x,y,z=p
        return z>3.92 or (abs(x)<1.83 and abs(x)>1.41 and -.3<y<0 and z>(3.14 if x>0 else 2.94))
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if remove(v.co)],context='VERTS')
    from math import sin,cos,pi
    V=bm.verts.new
    ring=[]
    for i in range(16):
        a=i*pi/8
        r=[.36,.099,.266,.099][i%4]
        ring.append(V((r*cos(a),-.156,4.17+r*sin(a))))
    front=V((0,-.064,4.17));back=V((0,-.248,4.17))
    for i in range(16):
        tri(front,ring[i],ring[i-1],i%4)
        tri(back,ring[i-1],ring[i],(i+1)%4)
    for x,z in [(1.587,3.118),(-1.625,2.89)]:
        top=V((x,-.142,z+.235))
        base=[V((x+.104*cos(i*pi/2),-.142+.104*sin(i*pi/2),z-.012)) for i in range(4)]
        for i in range(4):tri(top,base[i-1],base[i],4+i%2)
    for v in bm.verts:
        x,y,z=v.co
        if 1.66<abs(x)<1.71 and y<-.65 and 2.59<z<2.62:v.co.z=2.46
    print('REFINE',len(bm.faces))
    assert len(bm.faces)<=6000
    bm.to_mesh(o.data);bm.free()
