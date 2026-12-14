"""Run inside Blender with the factory startup scene."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meshcheck import audit, inspect_mesh


def check(condition):
    if not condition:
        raise AssertionError("MeshCheck regression")


def inspect(faces, verts=None, edges=()):
    mesh = bpy.data.meshes.new("fixture")
    try:
        mesh.from_pydata(verts or points, edges, faces)
        mesh.update()
        return inspect_mesh(mesh)
    finally:
        bpy.data.meshes.remove(mesh)


points = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, -1, 0)]
tri = (0, 1, 2)
check(audit(bpy.context.scene.objects)["findings"] == 0)
check(len(inspect([tri])["boundary_edges"]) == 3)
check(inspect([tri])["isolated_vertices"] == [3, 4])
check(len(inspect([], edges=[(0, 1)])["wire_edges"]) == 1)
check(inspect([tri, (2, 1, 0)])["duplicate_faces"] == [[0, 1]])
check(len(inspect([tri, (0, 1, 3)])["winding_conflicts"]) == 1)
check("winding_conflicts" not in inspect([tri, (1, 0, 3)]))
check(len(inspect([tri, (1, 0, 3), (0, 1, 4)])["overused_edges"]) == 1)
check(inspect([tri], points[:3] + [points[0]])["coincident_vertices"] == [[0, 3]])
check(inspect([(0, 2, 4)])["zero_area_faces"] == [0])
try:
    audit([])
except ValueError:
    pass
else:
    raise AssertionError("Empty scene accepted")
empty = bpy.data.meshes.new("Empty")
obj = bpy.data.objects.new("Empty", empty)
try:
    audit([obj])
except ValueError:
    pass
else:
    raise AssertionError("Empty mesh accepted")
finally:
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(empty)
print("12 regression checks passed")
