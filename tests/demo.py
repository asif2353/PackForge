"""Build a reproducible example scene and render; run in background Blender."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import packforge

OUT = ROOT/'examples'
OUT.mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
packforge.register()

def material(name,color,metallic=0):
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    shader=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value=(*color,1)
    shader.inputs['Roughness'].default_value=.32
    shader.inputs['Metallic'].default_value=metallic
    return mat

cream=material('Warm paper',(.76,.66,.44))
green=material('Forest green',(.025,.13,.10))
gold=material('Brushed gold',(.55,.35,.12),.7)
for kind,x in [('BOX',-.12),('BOTTLE',0),('JAR',.12)]:
    bpy.context.scene.cursor.location=(x,0,0)
    objs=packforge.create(bpy.context,kind,70,45,160 if kind!='JAR' else 95)
    for obj in objs:
        obj.data.materials.append(cream if obj==objs[0] else gold if 'Cap' in obj.name else green)
    if kind=='BOX':
        bevel=objs[0].modifiers.new('Soft box edges','BEVEL')
        bevel.width=.0007
        bevel.segments=3

bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.001))
bpy.context.object.data.materials.append(material('Backdrop',(.065,.085,.10)))
bpy.ops.object.camera_add(location=(.38,-.65,.35))
camera=bpy.context.object
camera.rotation_euler=(Vector((0,0,.075))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.type='ORTHO'
camera.data.ortho_scale=.48
bpy.context.scene.camera=camera
for location,power,size in [((.1,-.3,.5),35,.35),((-.3,-.1,.25),15,.25),((.1,.3,.4),45,.25)]:
    bpy.ops.object.light_add(type='AREA',location=location)
    lamp=bpy.context.object
    lamp.data.energy=power
    lamp.data.shape='DISK'
    lamp.data.size=size
    lamp.rotation_euler=(Vector((0,0,.08))-lamp.location).to_track_quat('-Z','Y').to_euler()
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=32
scene.render.resolution_x=1200
scene.render.resolution_y=800
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.filepath=str(OUT/'packforge-preview.png')
scene.world.color=(.2,.2,.2)
packforge.unregister()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'packforge-examples.blend'))
bpy.ops.render.render(write_still=True)
