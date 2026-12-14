"""Build an in-memory triangle in a disposable background Blender session."""
import sys
from pathlib import Path

import bpy

if not bpy.app.background:
    raise RuntimeError("Run demo in background mode only")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from meshcheck import main

scene = bpy.data.scenes.new("Example")
bpy.context.window.scene = scene
mesh = bpy.data.meshes.new("Triangle")
mesh.from_pydata([(0, 0, 0), (1, 0, 0), (0, 1, 0)], [], [(0, 1, 2)])
scene.collection.objects.link(bpy.data.objects.new("Triangle", mesh))
main()
