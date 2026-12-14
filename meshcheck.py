"""MeshCheck: read-only, indexed topology diagnostics for Blender."""
import argparse
import collections
import json
import sys

import bpy


def inspect_mesh(mesh):
    issues = collections.defaultdict(list)
    incidence = collections.defaultdict(list)
    positions = {}
    used = set()
    for vertex in mesh.vertices:
        key = tuple(vertex.co)
        first = positions.setdefault(key, vertex.index)
        if first != vertex.index:
            issues["coincident_vertices"].append([first, vertex.index])

    seen = {}
    for face in mesh.polygons:
        ring = list(face.vertices)
        key = tuple(sorted(face.edge_keys))
        first = seen.setdefault(key, face.index)
        if first != face.index:
            issues["duplicate_faces"].append([first, face.index])
        if face.area == 0:
            issues["zero_area_faces"].append(face.index)
        for a, b in zip(ring, ring[1:] + ring[:1]):
            incidence[min(a, b), max(a, b)].append(a < b)

    for edge in mesh.edges:
        used.update(edge.vertices)
        sides = incidence[edge.key]
        if not sides:
            issues["wire_edges"].append(edge.index)
        elif len(sides) == 1:
            issues["boundary_edges"].append(edge.index)
        elif len(sides) > 2:
            issues["overused_edges"].append(edge.index)
        elif sides[0] == sides[1]:
            issues["winding_conflicts"].append(edge.index)

    for vertex in mesh.vertices:
        if vertex.index not in used:
            issues["isolated_vertices"].append(vertex.index)
    return dict(issues)


def audit(objects):
    rows = []
    for obj in sorted(objects, key=lambda o: o.name):
        if obj.type != "MESH":
            continue
        if not obj.data.vertices:
            raise ValueError(f"Empty mesh: {obj.name}")
        if obj.mode == "EDIT":
            raise ValueError("Exit Edit Mode before inspection")
        rows.append({"object": obj.name, "issues": inspect_mesh(obj.data)})
    if not rows:
        raise ValueError("No mesh objects in scene")
    return {"schema": 1, "objects": rows,
            "findings": sum(len(v) for r in rows for v in r["issues"].values())}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    report = audit(bpy.context.scene.objects)
    with open(args.out, "x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, ensure_ascii=False, sort_keys=True)
        stream.write("\n")
    print("MeshCheck findings:", report["findings"])
    if args.strict and report["findings"]:
        raise RuntimeError("MeshCheck strict check failed")


if __name__ == "__main__":
    main()
