"""Offline VRM 1.0 + glTF 2.0 writer and independent binary decoder."""
from collections import defaultdict
import base64
import io
import json
import struct
import argparse
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image
from geometry import skin_for
from raster import Scene, HEAD_GROUPS, tangents_for
from surfaces import materials, atlas, atlas_uv
from support import OUT, CACHE, read_json, write_json, rgb

COMP={5120:"i1",5121:"u1",5122:"<i2",5123:"<u2",5125:"<u4",5126:"<f4"}
TYPES={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}
NAMES=("Albedo · sRGB","Occlusion / Roughness / Metallic","Normal · tangent space")
VRM="VRMC_vrm"
MTOON="VRMC_materials_mtoon"
UNLIT="KHR_materials_unlit"

def linear(color):
    a=np.array(rgb(color),float)/255.
    return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).round(7).tolist()

def to_rgb(linear_rgb):
    v=np.asarray(linear_rgb)
    a=np.where(v<=.0031308,12.92*v,1.055*v**(1/2.4)-.055)
    return "#%02X%02X%02X"%tuple(np.rint(np.clip(a,0,1)*255).astype(int))

def material_json(mat,unlit=True):
    mtoon=dict(specVersion="1.0",transparentWithZWrite=False,renderQueueOffsetNumber=0,
        shadeColorFactor=mat["shade"],shadeMultiplyTexture={"index":0},
        shadingShiftFactor=.12,shadingToonyFactor=.93,giEqualizationFactor=.88,
        parametricRimColorFactor=[mat["rim"]]*3,rimLightingMixFactor=.7,
        parametricRimFresnelPowerFactor=2.,parametricRimLiftFactor=.0,
        outlineWidthMode="worldCoordinates" if mat["width_mm"]>0 else "none",
        outlineWidthFactor=mat["width_mm"]*.001,outlineColorFactor=linear(mat["outline"]),
        outlineLightingMixFactor=.08,uvAnimationScrollXSpeedFactor=0,
        uvAnimationScrollYSpeedFactor=0,uvAnimationRotationSpeedFactor=0)
    ext={MTOON:mtoon}
    if unlit:
        ext[UNLIT]={}
    return dict(name=mat["name"],
        pbrMetallicRoughness=dict(baseColorFactor=[1,1,1,1],baseColorTexture={"index":0},
                metallicFactor=1,roughnessFactor=1,metallicRoughnessTexture={"index":1}),
        normalTexture=dict(index=2,scale=.62),occlusionTexture=dict(index=1,strength=1.),
        alphaMode="OPAQUE",doubleSided=False,extensions=ext,
        extras={k:mat[k] for k in ("clay","flat","color","rect")})

def unpack_material(m):
    t=m["extensions"][MTOON]
    return dict(name=m["name"],shade=t["shadeColorFactor"],outline=to_rgb(t["outlineColorFactor"]),
            width_mm=t["outlineWidthFactor"]*1000,rim=t["parametricRimColorFactor"][0],**m["extras"])

def png_bytes(a):
    buf=io.BytesIO()
    Image.fromarray(a).save(buf,format="PNG",compress_level=7)
    return buf.getvalue()

@lru_cache(maxsize=2)
def texture_bytes(palette_items,refine):
    return tuple(png_bytes(a) for a in atlas(materials(dict(palette_items)),refine))

class Binary:
    def __init__(self):
        self.views=[]
        self.accessors=[]
        self.data=bytearray()

    def pad(self):
        self.data.extend(b"\x00"*(-len(self.data)%4))

    def view(self,raw,target=0):
        self.pad()
        spec=dict(buffer=0,byteOffset=len(self.data),byteLength=len(raw))
        if target:
            spec["target"]=target
        self.views.append(spec)
        self.data+=raw
        return len(self.views)-1

    def array(self,values,kind,fmt=5126,target=34962,bounds=False):
        a=np.asarray(values,dtype=COMP[fmt]).reshape(-1,TYPES[kind])
        index=self.view(a.tobytes(),target)
        ac=dict(bufferView=index,byteOffset=0,componentType=fmt,count=len(a),type=kind)
        if bounds:
            ac.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        self.accessors.append(ac)
        return len(self.accessors)-1

    def pack(self,obj):
        self.pad()
        obj.update(buffers=[dict(byteLength=len(self.data))],bufferViews=self.views,accessors=self.accessors)
        raw=json.dumps(obj,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")
        raw+=b" "*(-len(raw)%4)
        return struct.pack("<4sII",b"glTF",2,28+len(raw)+len(self.data))+struct.pack(
            "<I4s",len(raw),b"JSON")+raw+struct.pack("<I4s",len(self.data),b"BIN\0")+self.data

def compose(model,spec):
    bin=Binary()
    joints=spec["joints"]
    ids={j["name"]:i for i,j in enumerate(joints)}
    bones={name:dict(node=i) for name,i in ids.items()}
    xyz=np.array([v["position_m"] for v in joints])
    nodes=[]
    for i,j in enumerate(joints):
        par=j["parent"]
        if par is not None:
            nodes[ids[par]].setdefault("children",[]).append(i)
        tr=xyz[i] if par is None else xyz[i]-xyz[ids[par]]
        nodes.append(dict(name=j["name"],translation=tr.round(8).tolist()))
    ibm=np.tile(np.eye(4),(len(nodes),1,1))
    ibm[:,3,:3]=-xyz   # Column-major glTF
    skin=dict(name="Humanoid / bind",joints=list(range(len(nodes))),skeleton=ids["hips"],
              inverseBindMatrices=bin.array(ibm,"MAT4",target=0))
    nodes.append(dict(name="Mika / skinned surfaces",mesh=0,skin=0))
    used={part.mat for part in model.parts}
    palette=spec["palette"]
    mats={k:v for k,v in materials(palette).items() if k in used}
    mattable=[material_json(m) for m in mats.values()]
    # A single indexed primitive per material. Extras preserve piece boundaries for diagnostics.
    primitives=[]
    for mi,mat in enumerate(mats):
        by_attr=defaultdict(list)
        vbase,fbase=0,0
        pieces=[]
        for order,part in enumerate(model.parts):
            if part.mat!=mat:
                continue
            ids_,ws=skin_for(part,joints)
            n=part.vertex_normals()
            uv=atlas_uv(part.uv,mats[mat]["rect"])
            by_attr["POSITION"].append(part.v*.001)
            by_attr["NORMAL"].append(n)
            by_attr["TANGENT"].append(tangents_for(part.v,n,uv,part.f))
            by_attr["TEXCOORD_0"].append(uv)
            by_attr["JOINTS_0"].append(ids_)
            by_attr["WEIGHTS_0"].append(ws)
            by_attr["faces"].append(part.f+vbase)
            pieces.append(dict(name=part.name,group=part.group,order=order,semantic=part.semantic,
                               startVertex=vbase,vertices=len(part.v),startFace=fbase,faces=len(part.f)))
            vbase+=len(part.v)
            fbase+=len(part.f)
        attrs={}
        for name,kind in zip(("POSITION","NORMAL","TANGENT","TEXCOORD_0","JOINTS_0","WEIGHTS_0"),
                             ("VEC3","VEC3","VEC4","VEC2","VEC4","VEC4")):
            attrs[name]=bin.array(np.vstack(by_attr[name]),kind,5123 if name=="JOINTS_0" else 5126,
                                  bounds=(name=="POSITION"))
        index=bin.array(np.vstack(by_attr["faces"]),"SCALAR",5123,target=34963)
        primitives.append(dict(mode=4,attributes=attrs,indices=index,material=mi,extras=dict(pieces=pieces)))
    imgs=[dict(name=name,mimeType="image/png",bufferView=bin.view(raw))
          for name,raw in zip(NAMES,texture_bytes(tuple(palette.items()),'Halter / ivory and navy' in model.names))]
    meta=dict(name="Mika / Eight-view study",version="1.0",authors=["X3 procedural study"],
              references=["Character drawing and calibration sheets supplied with the study"],
              licenseUrl="https://vrm.dev/licenses/1.0/",avatarPermission="onlyAuthor",
              allowExcessivelyViolentUsage=False,allowExcessivelySexualUsage=False,
              commercialUsage="personalNonProfit",allowPoliticalOrReligiousUsage=False,
              allowAntisocialOrHateUsage=False,creditNotation="required",allowRedistribution=False,
              modification="prohibited")
    vrm=dict(specVersion="1.0",meta=meta,humanoid=dict(humanBones=bones))
    obj=dict(asset=dict(version="2.0",generator="X3 / numeric lofts + UV painter (Python)"),
        scene=0,scenes=[dict(name="Character",nodes=[ids["hips"],len(joints)])],nodes=nodes,
        skins=[skin],meshes=[dict(name="Mika",primitives=primitives)],
        materials=mattable,samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],
        images=imgs,textures=[dict(sampler=0,source=i,name=nm) for i,nm in enumerate(NAMES)],
        extensionsUsed=[VRM,MTOON,UNLIT],extensions={VRM:vrm})
    return obj,bin

def save_model(model,spec,path,also_glb=False):
    obj,buf=compose(model,spec)
    path=Path(path)
    path.write_bytes(buf.pack(obj))
    if also_glb:
        # Preserve the extension in both. Generic glTF viewers can light the PBR counterpart.
        obj["extensionsUsed"].remove(UNLIT)
        for m in obj["materials"]:
            del m["extensions"][UNLIT]
        path.with_suffix(".glb").write_bytes(buf.pack(obj))
    return path

def read_chunks(path):
    data=Path(path).read_bytes()
    if len(data)<28:
        raise ValueError("Truncated GLB")
    magic,ver,size=struct.unpack_from("<4sII",data)
    if (magic,ver,size)!=(b"glTF",2,len(data)):
        raise ValueError("Bad GLB header or total length")
    where=12
    parts=[]
    for tag in (b"JSON",b"BIN\0"):
        length,got=struct.unpack_from("<I4s",data,where)
        where+=8
        if got!=tag or length%4 or length<=0 or where+length>size:
            raise ValueError("Invalid chunk "+str(got))
        parts.append(data[where:where+length])
        where+=length
    if where!=size:
        raise ValueError("Unexpected trailing data")
    doc=json.loads(parts[0].decode("utf-8"))
    if doc["buffers"]!=[dict(byteLength=len(parts[1]))]:
        raise ValueError("Not a self-contained GLB")
    return doc,parts[1]

def view_data(doc,blob,idx):
    v=doc["bufferViews"][idx]
    off=v.get("byteOffset",0)
    length=v["byteLength"]
    if v["buffer"]!=0 or off<0 or length<=0 or off+length>len(blob) or off%4:
        raise ValueError("Invalid glTF view extent")
    return memoryview(blob)[off:off+length]

def accessor(doc,blob,idx):
    ac=doc["accessors"][idx]
    data=view_data(doc,blob,ac["bufferView"])
    offset=ac.get("byteOffset",0)
    dtype=np.dtype(COMP[ac["componentType"]])
    w=TYPES[ac["type"]]
    count=ac["count"]
    if offset<0 or count<=0 or offset+w*count*dtype.itemsize>len(data):
        raise ValueError("Invalid accessor extent")
    return np.frombuffer(data,dtype=dtype,count=w*count,offset=offset).reshape(count,w)

def read_scene(path,with_images=True):
    doc,blob=read_chunks(path)
    chunks=[]
    for prim in doc["meshes"][0]["primitives"]:
        att={name:accessor(doc,blob,i) for name,i in prim["attributes"].items()}
        f=accessor(doc,blob,prim["indices"]).astype(np.int32).reshape(-1,3)
        for rec in prim["extras"]["pieces"]:
            a=rec["startVertex"]
            b=rec["startFace"]
            tris=f[b:b+rec["faces"]]-a
            v=slice(a,a+rec["vertices"])
            chunks.append((rec["order"],rec,prim["material"],tris,att["POSITION"][v],
                           att["NORMAL"][v],att["TEXCOORD_0"][v],att["TANGENT"][v]))
    chunks.sort(key=lambda q:q[0])
    base=total=head=0
    faces=[]; ids=[]; mats=[]; parts=[]
    for order,rec,mat,f,v,*other in chunks:
        if order!=len(parts) or f.min()<0 or f.max()>=len(v):
            raise ValueError("Piece extents or order are inconsistent with glTF indices")
        faces.append(f+base)
        ids.extend([rec["semantic"]]*len(f))
        mats.extend([mat]*len(f))
        parts.append((rec["name"],rec["group"],total,len(f),base,len(v)))
        base+=len(v)
        total+=len(f)
        if rec["group"] in HEAD_GROUPS:
            head=total
    textures=()
    if with_images:
        textures=tuple(np.asarray(Image.open(io.BytesIO(view_data(doc,blob,k["bufferView"]))).convert("RGB"))
                       for k in doc["images"])
    merge=lambda i:np.vstack([r[i] for r in chunks]).astype(float)
    return Scene(merge(4)*1000,merge(5),merge(6),np.vstack(faces),np.array(ids,np.uint8),
                 np.array(mats,np.int32),head,[unpack_material(m) for m in doc["materials"]],
                 textures,parts,merge(7))


def save_web(path):
    """One indexed triangle list. Offsets and counts are in indices, not triangles or bytes."""
    sc=read_scene(path)
    doc,binbuf=read_chunks(path)
    png=view_data(doc,binbuf,doc["images"][0]["bufferView"])
    # 5,000 steps over 256.7 mm, 32,723 over 1.68 m. Preserve the full
    # height and chin within 0.2 micrometres on the common int16 grid.
    scale=1.68/round(5000*1680/256.7)
    out=dict(version=1,units="m",up="+Y",front="+Z",winding="CCW",
         positionScale=scale,normalScale=1/127,uvScale=1/65535,
         vertices=np.rint(sc.vertices*.001/scale).astype(np.int32).ravel().tolist(),
        normals=np.rint(sc.normals*127).astype(np.int8).ravel().tolist(),
        uvs=np.rint(sc.uv*65535).astype(np.uint16).ravel().tolist(),
        indices=sc.faces.ravel().tolist(),parts=[],materials=[
            dict(name=m["name"],color=m["color"],outline=m["outline"],outlineWidth=m["width_mm"]*.001,
                shade=m["shade"],rim=m["rim"]) for m in sc.materials],
        albedo="data:image/png;base64,"+base64.b64encode(png).decode("ascii"))
    for name,group,a,n,_,_ in sc.parts:
        out["parts"].append(dict(name=name,group=group,material=int(sc.material[a]),start=3*a,count=3*n))
    dest=Path(path).with_name("turntable_mesh.json")
    write_json(dest,out,compact=True)
    if dest.stat().st_size>1_500_000:
        raise ValueError("WebGL payload exceeds 1.5 MB")
    return dest

def export(params=None,refine=True,path=OUT/"character.vrm"):
    from build_mesh import build, check
    spec=read_json(OUT/"spec.json")
    m=build(params,refine=refine)
    check(m)
    save_model(m,spec,path,True)
    web=save_web(path)
    for item in [path,path.with_suffix(".glb"),web]:
        print(item.name,item.stat().st_size,"bytes")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--params",type=Path,default=OUT/"fit.json")
    args=parser.parse_args()
    if not args.params.is_file():
        parser.error("Missing fit controls. Run python -B build_all.py first.")
    export(read_json(args.params))
