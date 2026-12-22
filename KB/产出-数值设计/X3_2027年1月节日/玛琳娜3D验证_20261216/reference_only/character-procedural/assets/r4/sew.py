"""Sew the animated leather jacket into one indexed, closed surface, with shared armholes."""
import numpy as np
from geometry import sheet_faces, normals
from export_vrm import accessor
from raster import tangents_for

def check_shell(f,n):
    # Each directed edge must appear exactly once and have a reverse.
    links=np.vstack([f[:,[k,(k+1)%3]] for k in range(3)])
    edges=set(map(tuple,links.tolist()))
    assert len(edges)==len(links) and all((b,a) in edges for a,b in edges)
    neighbours=[[] for _ in range(n)]
    for a,b in edges:neighbours[a].append(b)
    reached={0}
    stack=[0]
    while stack:
        for b in neighbours[stack.pop()]:
            if b not in reached:
                stack.append(b)
                reached.add(b)
    assert len(reached)==n and n-len(edges)//2+len(f)==2

def sew(doc,data):
    prim=next(p for p in doc['meshes'][0]['primitives']
              if any(r['order']==84 for r in p['extras']['pieces']))
    records={r['order']:r for r in prim['extras']['pieces']}
    assert set(records)=={84,86,89,93,98,113}
    attr={k:accessor(doc,data,i) for k,i in prim['attributes'].items()}
    faces=accessor(doc,data,prim['indices']).reshape(-1,3)
    def vertices(i):
        r=records[i]
        return np.arange(r['vertices'])+r['startVertex']
    def triangles(i):
        r=records[i]
        return faces[r['startFace']:r['startFace']+r['faces']].astype(int)
    # Weld the two previously overlapping rows along the collar seam.
    body=vertices(84).reshape(2,7,15)
    collar=vertices(86).reshape(2,2,15)
    grid=np.concatenate((body,collar[:,1:]),axis=1)
    surf=grid.ravel()[sheet_faces(8,15)[:,::-1]]
    keep=np.ones(len(surf),bool)
    panels={}
    # Remove a window in the outer shell, retain the inner lining.
    for i,s in [(98,1),(113,-1)]:
        def at(row,j):return grid[0,row-1,7+s*j]
        window=[at(h,j) for h in range(5,9) for j in range(2,7)]
        keep&=~np.isin(surf,window).all(1)
        cuff=vertices(i)
        sleeve=triangles(i)
        # Open the lower fan of the sleeve. Upper rim remains folded over the arm.
        mouth=cuff[[4,5,6,7,8,9,0,-2]]
        panels[i]=sleeve[~np.isin(sleeve,mouth).all(1)]
        # Triangulate the underarm from back to front and close its top return.
        # Each step advances one side of the two differently sampled edge loops.
        shell=[at(h,j) for h,j in [(8,2),(7,2),(6,2),(5,2),(5,3),(5,4),(5,5),
                (5,6),(6,6),(7,6),(8,6),(8,5),(8,4),(8,3)]]
        path=[0,1,1,2,2,3,4,4,5,5,6,7,7,7,8]
        strip=[]
        for k,(a,b) in enumerate(zip(path,path[1:])):
            u,v=shell[k],shell[(k+1)%len(shell)]
            p,q=mouth[a%8],mouth[b%8]
            strip.append([u,v,p])
            if a!=b:strip.append([p,v,q])
        strip=np.array(strip)
        panels[170 if s==1 else 171]=strip[:,::-1] if s==1 else strip
    is_collar=np.isin(surf,grid[:,7]).any(1)
    panels[84]=surf[keep&~is_collar]
    panels[86]=surf[keep&is_collar]
    joined=np.vstack(list(panels.values()))
    used,remap=np.unique(joined.ravel(),return_inverse=True)
    f=remap.reshape(-1,3)
    check_shell(f,len(used))
    sub=[]
    first=0
    for k,t in panels.items():
        name=records[k]['name'] if k in records else ('L' if k==170 else 'R')+' / underarm'
        sub.append(dict(id=k,name=name,first=first,count=len(t)))
        first+=len(t)
    rec=dict(records[84],name='Jacket / sewn body and sleeves',startVertex=0,
             vertices=len(used),startFace=0,faces=len(f),panels=sub)
    items=[rec]
    order=list(used)
    combined=[f]
    for i in (89,93):
        old=records[i]
        items.append(dict(old,startVertex=len(order),startFace=first))
        combined.append(triangles(i)-old['startVertex']+len(order))
        order.extend(vertices(i))
        first+=old['faces']
    prim['extras']['pieces']=items
    # Repack within the old buffer allocations and update glTF view lengths.
    def shrink(i,array,values):
        n=len(values)
        assert n<=len(array)
        array[:n]=values
        ac=doc['accessors'][i]
        ac['count']=n
        doc['bufferViews'][ac['bufferView']]['byteLength']=array[:n].nbytes
        if 'min' in ac:
            ac.update(min=array[:n].min(0).tolist(),max=array[:n].max(0).tolist())
    for k,i in prim['attributes'].items():
        shrink(i,attr[k],attr[k][order])
    shrink(prim['indices'],faces.reshape(-1,1),np.vstack(combined).reshape(-1,1))
    v=attr['POSITION'][:len(used)].astype(float)*1000
    a,b,c=v[f].transpose(1,0,2)
    assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1e-5
    n=normals(v,f)
    attr['NORMAL'][:len(v)]=n
    attr['TANGENT'][:len(v)]=tangents_for(v,n,attr['TEXCOORD_0'][:len(v)],f)
    # Preserve stable source IDs for regression reports, including the merged panels.
    all_parts=[r for p in doc['meshes'][0]['primitives'] for r in p['extras']['pieces']]
    for idx,item in enumerate(sorted(all_parts,key=lambda r:r['order'])):
        item['sourceOrder']=item['order']
        item['order']=idx

