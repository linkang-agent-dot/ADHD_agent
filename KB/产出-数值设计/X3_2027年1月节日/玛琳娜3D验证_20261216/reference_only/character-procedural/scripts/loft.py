"""Closed axis-aligned section lofts, authored in mm. Exports static glTF 2.0."""
import hashlib
import json
import math
import re
import struct

import numpy as np


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def loft(part):
    name = part["id"]
    require(set(part) == {"id", "axis", "segments", "color", "rings"}, f"{name}: unsupported part keys")
    n, rows = part["segments"], part["rings"]
    require(type(n) is int and n >= 4 and n % 4 == 0, f"{name}: segments must be a multiple of four")
    require(len(rows) >= 2, f"{name}: at least two rings required")
    order = {"y": (0, 1, 2), "x": (1, 0, 2), "z": (0, 2, 1)}[part["axis"]]
    angle = np.arange(n)*math.tau/n
    s, c = np.sin(angle), np.cos(angle)
    # Keep the cardinal meridians exact even for fractional exponents.
    s[::n//2] = 0
    c[n//4::n//2] = 0
    prev, rings, local = -math.inf, [], {}
    for row in rows:
        label, along, center, half, back, front, power = row
        require(isinstance(label, str) and label.strip() and label not in local, f"{name}: duplicate/empty ring")
        require(all(type(v) in (float, int) and math.isfinite(v) for v in row[1:]), f"{name}: invalid number")
        require(along > prev and half > 0 and back < front and power > 0, f"{name}/{label}: invalid section")
        prev = along
        lateral = center + half*np.sign(s)*np.abs(s)**power
        depth = (front+back)/2 + (front-back)/2*np.sign(c)*np.abs(c)**power
        rings.append(np.column_stack((lateral, np.full(n, along), depth))[:, order])
        local[label] = len(local)*n
    vertices = np.vstack([*rings, rings[0].mean(axis=0), rings[-1].mean(axis=0)])
    # Test the rounded coordinates which the consumer will actually read.
    vertices = (vertices/1000).astype("<f4")
    require(np.isfinite(vertices).all(), f"{name}: out of float32 range")
    end = len(vertices)-2
    faces = []
    for i in range(n):
        j = (i+1) % n
        for k in range(0, end-n, n):
            a, b = k+i, k+j
            faces.extend(((a, b, a+n), (b, b+n, a+n)))
        faces.extend(((end, j, i), (end+1, end-n+i, end-n+j)))
    tri = np.asarray(faces, dtype="<u4")
    if part["axis"] != "y":
        tri = tri[:, ::-1].copy()
    v = vertices.astype(float)
    a, b, c = v[tri].transpose(1, 0, 2)
    cross = np.cross(b-a, c-a)
    require(np.all(np.linalg.norm(cross, axis=1) > 0), f"{name}: degenerate face")
    require(np.sum((a-v.mean(axis=0))*cross) > 0, f"{name}: invalid signed volume")
    normals = np.zeros_like(v)
    for col in tri.T:
        np.add.at(normals, col, cross)
    length = np.linalg.norm(normals, axis=1, keepdims=True)
    require(np.all(length > 0), f"{name}: invalid normals")
    return vertices, (normals/length).astype("<f4"), tri, local


def linear(color):
    require(re.fullmatch(r"#[0-9a-fA-F]{6}", color), "need #RRGGBB")
    rgb = [v/255 for v in bytes.fromhex(color[1:])]
    return [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in rgb] + [1.0]


def compose(spec):
    require(set(spec) == {"parts"} and spec["parts"], "expected a nonempty parts list")
    doc = dict(asset={"version": "2.0"}, scene=0, scenes=[{"nodes": []}], nodes=[],
               meshes=[], materials=[], accessors=[], bufferViews=[])
    blob, records = bytearray(), {}

    def accessor(arr, indices=False, bounds=False):
        view = len(doc["bufferViews"])
        doc["bufferViews"].append(dict(buffer=0, byteOffset=len(blob), byteLength=arr.nbytes,
                                       target=34963 if indices else 34962))
        blob.extend(arr.tobytes())
        entry = dict(bufferView=view, count=arr.size if indices else len(arr),
                     componentType=5125 if indices else 5126, type="SCALAR" if indices else "VEC3")
        if bounds:
            entry.update(min=arr.min(axis=0).tolist(), max=arr.max(axis=0).tolist())
        doc["accessors"].append(entry)
        return len(doc["accessors"])-1

    for i, part in enumerate(spec["parts"]):
        name = part["id"]
        require(isinstance(name, str) and name.strip() and name not in records, "duplicate/empty part id")
        vertices, normals, tri, local = loft(part)
        color = linear(part["color"])
        attr = dict(POSITION=accessor(vertices, bounds=True), NORMAL=accessor(normals))
        prim = dict(attributes=attr, indices=accessor(tri, indices=True), material=i)
        doc["materials"].append(dict(name=name, pbrMetallicRoughness=dict(
            baseColorFactor=color, metallicFactor=0., roughnessFactor=.78)))
        doc["meshes"].append(dict(name=name, primitives=[prim]))
        doc["nodes"].append(dict(name=name, mesh=i))
        doc["scenes"][0]["nodes"].append(i)
        records[name] = dict(mesh=i, triangles=len(tri), vertices=len(vertices),
                             ring_start=local, segments=part["segments"],
                             geometry_sha256=hashlib.sha256(vertices.tobytes()+normals.tobytes()+tri.tobytes()).hexdigest())
    doc["buffers"] = [dict(byteLength=len(blob))]
    data = json.dumps(doc, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()
    data += b" " * (-len(data) % 4)
    header = struct.pack("<4sIII4s", b"glTF", 2, 28+len(data)+len(blob), len(data), b"JSON")
    return header + data + struct.pack("<I4s", len(blob), b"BIN\0") + blob, records
