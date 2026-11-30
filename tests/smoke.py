"""Integration tests run by Blender, without touching an existing user scene."""
import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import bpy
import bmesh

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import packforge

OUT = ROOT / 'test-output'
OUT.mkdir(exist_ok=True)
packforge.register()
checks = 0


def check(condition, message):
    global checks
    assert condition, message
    checks += 1


def inspect(obj, closed):
    mesh = obj.data
    check(not mesh.validate(), 'Mesh required repair')
    bm = bmesh.new()
    bm.from_mesh(mesh)
    check(all(e.is_manifold for e in bm.edges) if closed else
          sum(e.is_boundary for e in bm.edges) == 128, 'Unexpected topology')
    if closed:
        check(bm.calc_volume(signed=True) > 0, 'Inward face winding')
    bm.free()
    check(all(math.isfinite(v) and -.00001 <= v <= 1.00001
              for loop in mesh.uv_layers.active.data for v in loop.uv), 'Invalid UV')
    check(all(p.area > 0 for p in mesh.polygons), 'Degenerate faces')


for scale in (1, .01):
    bpy.context.scene.unit_settings.scale_length = scale
    for kind in ('BOX','BOTTLE','JAR'):
        check(bpy.ops.packforge.create(kind=kind,width_mm=70,depth_mm=45,height_mm=160) == {'FINISHED'},'Operator failed')
        active = bpy.context.object
        body = active if kind == 'BOX' else active.parent
        bpy.context.view_layer.update()
        check(abs(body.dimensions.x*scale-.07) < 1e-6, 'Wrong physical width')
        objects = [body]+list(body.children)
        top = max((o.matrix_world @ v.co).z for o in objects for v in o.data.vertices)
        check(abs(top*scale-.16)<1e-6,'Wrong total height')
        for obj in objects:
            inspect(obj, 'label_width_mm' not in obj)
        path = OUT / f'{kind}-{scale}.svg'
        check(bpy.ops.packforge.export_uv(filepath=str(path)) == {'FINISHED'},'UV export failed')
        check(ET.parse(path).getroot().tag.endswith('svg'), 'Invalid SVG')

image = bpy.data.images.new('Test artwork',width=32,height=16)
image.filepath_raw = str(OUT/'artwork.png')
image.file_format = 'PNG'
image.save()
check(bpy.ops.packforge.load_label(filepath=image.filepath_raw)=={'FINISHED'},'Image load failed')
mat = bpy.context.object.active_material
check(any(n.type == 'TEX_IMAGE' and n.image for n in mat.node_tree.nodes),'Missing image node')
try:
    packforge.create(bpy.context,'BOX',0,2,3)
    raise AssertionError('Invalid dimensions accepted')
except ValueError:
    checks += 1

packforge.unregister()
packforge.register()
check(hasattr(bpy.types,'PACKFORGE_PT_panel'),'Registration cycle failed')
packforge.unregister()
print(f'PACKFORGE PASS: {checks} checks; Blender {bpy.app.version_string}')
