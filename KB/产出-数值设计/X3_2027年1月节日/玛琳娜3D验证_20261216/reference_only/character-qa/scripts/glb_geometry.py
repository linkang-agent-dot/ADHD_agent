"""Check dense GLB 2.0 TRIANGLES in the bind mesh. No engine or third-party modules."""
import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

from qa import require


def unpack(data):
    magic, version, size = struct.unpack_from("<4sII", data)
    require((magic, version, size) == (b"glTF", 2, len(data)), "invalid GLB header")
    size, tag = struct.unpack_from("<I4s", data, 12)
    require(tag == b"JSON", "missing JSON")
    doc = json.loads(data[20:20 + size])
    start = 20 + size
    n, tag = struct.unpack_from("<I4s", data, start)
    buf = memoryview(data)[start+8:start+8+n]
    require(tag == b"BIN\0" and len(buf) == n, "invalid BIN chunk")
    require(len(doc["buffers"]) == 1 and "uri" not in doc["buffers"][0], "need embedded buffer")
    return doc, buf


def array(doc, buf, index, vector):
    a = doc["accessors"][index]
    require("sparse" not in a and "bufferView" in a, "unsupported sparse/implicit accessor")
    v = doc["bufferViews"][a["bufferView"]]
    require(v["buffer"] == 0 and "EXT_meshopt_compression" not in v.get("extensions", {}),
            "external or compressed data")
    if vector:
        require((a["type"], a["componentType"]) == ("VEC3", 5126), "need float32 POSITION")
        item = struct.Struct("<fff")
    else:
        require(a["type"] == "SCALAR" and a["componentType"] in (5121, 5123, 5125), "bad index type")
        item = struct.Struct("<" + {5121:"B", 5123:"H", 5125:"I"}[a["componentType"]])
    stride = v.get("byteStride", item.size)
    base, off, n = v.get("byteOffset", 0), a.get("byteOffset", 0), a["count"]
    end = off + stride*(n-1) + item.size
    require(n > 0 and stride >= item.size and min(base, off) >= 0 and end <= v["byteLength"]
            and base + v["byteLength"] <= len(buf), "bad accessor range")
    return [item.unpack_from(buf, base+off+i*stride) for i in range(n)]


def reason(points, tri):
    if min(tri) < 0 or max(tri) >= len(points):
        return "index_out_of_bounds"
    a, b, c = (points[i] for i in tri)
    u, v, w = (p-q for p, q in zip(b, a))
    x, y, z = (p-q for p, q in zip(c, a))
    if (v*z-w*y, w*x-u*z, u*y-v*x) == (0, 0, 0):
        return "zero_area"


def measure(data):
    doc, buf = unpack(data)
    counts = dict(nonfinite_position=0, index_out_of_bounds=0, zero_area=0)
    examples, control = [], None
    total = 0
    for m, mesh in enumerate(doc["meshes"]):
        for p, prim in enumerate(mesh["primitives"]):
            require(prim.get("mode", 4) == 4 and "KHR_draco_mesh_compression" not in prim.get("extensions", {}),
                    "requires uncompressed TRIANGLES")
            pts = array(doc, buf, prim["attributes"]["POSITION"], True)
            ids = ([x[0] for x in array(doc, buf, prim["indices"], False)]
                   if "indices" in prim else list(range(len(pts))))
            require(len(ids) % 3 == 0, "incomplete triangle")
            bad = {i for i, xyz in enumerate(pts) if not all(map(math.isfinite, xyz))}
            counts["nonfinite_position"] += len(bad)
            for i in sorted(bad)[:max(0, 8-len(examples))]:
                examples.append(dict(mesh=m, primitive=p, vertex=i, error="nonfinite_position"))
            for i in range(0, len(ids), 3):
                tri = ids[i:i+3]
                total += 1
                fault = reason(pts, tri)
                if fault:
                    counts[fault] += 1
                    if len(examples) < 8:
                        examples.append(dict(mesh=m, primitive=p, triangle=i//3, error=fault))
                elif control is None and bad.isdisjoint(tri):
                    changed = [tri[0], tri[0], tri[2]]
                    control = dict(mesh=m, primitive=p, triangle=i//3, original=tri, changed=changed,
                                   detected=reason(pts, changed) == "zero_area")
    require(total > 0, "empty mesh")
    value = sum(counts.values())
    if control is not None:
        control["value"] = value + int(control["detected"])
    return dict(candidate_sha256=hashlib.sha256(data).hexdigest(), triangles=total,
                counts=counts, value=value, examples=examples, negative=control)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset", type=Path)
    args = parser.parse_args()
    try:
        result = measure(args.asset.read_bytes())
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, struct.error, OverflowError) as e:
        parser.exit(2, f"REVIEW: {e}\n")
    print(json.dumps(result, indent=2))
    raise SystemExit(1 if result["value"] or not result["negative"] or not result["negative"]["detected"] else 0)
