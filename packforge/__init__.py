"""PackForge: packaging visualization primitives. SPDX-License-Identifier: MIT."""
import math
import os
import bpy
from bpy.props import EnumProperty, FloatProperty, IntProperty, StringProperty
from bpy_extras.io_utils import ImportHelper, ExportHelper

bl_info = {"name": "PackForge", "author": "PackForge contributors", "version": (0, 1, 0),
           "blender": (4, 2, 0), "location": "View3D > Sidebar > PackForge",
           "description": "Packaging boxes, bottles and jars with label UVs", "category": "Add Mesh"}


def mesh_object(context, name, verts, faces, uvs):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    layer = mesh.uv_layers.new(name="PackForgeUV")
    for poly, coords in zip(mesh.polygons, uvs):
        for loop, coord in zip(poly.loop_indices, coords):
            layer.data[loop].uv = coord
    obj = bpy.data.objects.new(name, mesh)
    context.collection.objects.link(obj)
    obj.location = context.scene.cursor.location
    obj["packforge_version"] = "0.1.0"
    return obj


def box(context, width, depth, height):
    x, y, z = width / 2, depth / 2, height
    verts = [(-x,-y,0),(x,-y,0),(x,y,0),(-x,y,0),
             (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    faces = [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)]
    sizes = [(width,height),(depth,height),(width,height),(depth,height),(width,depth),(width,depth)]
    # Equal scale in both UV axes, with a gap between every face island.
    cell = max(width, depth, height) * 1.08
    side = 3 * cell
    uvs = []
    for i, (w, h) in enumerate(sizes):
        u, v = ((i % 3)*cell + .04*cell)/side, ((i//3)*cell + .04*cell)/side
        uvs.append([(u,v),(u+w/side,v),(u+w/side,v+h/side),(u,v+h/side)])
    obj = mesh_object(context, "PackForge Box", verts, faces, uvs)
    obj["face_order"] = "Front (-Y), Right, Back, Left, Top, Bottom"
    return obj


def revolve(context, name, profile, segments, closed=True):
    verts = [(r*math.cos(2*math.pi*i/segments), r*math.sin(2*math.pi*i/segments), z)
             for r,z in profile for i in range(segments)]
    faces, uvs = [], []
    z0, z1 = profile[0][1], profile[-1][1]
    for j in range(len(profile)-1):
        for i in range(segments):
            k = (i+1) % segments
            faces.append((j*segments+i,j*segments+k,(j+1)*segments+k,(j+1)*segments+i))
            u0,u1 = i/segments,(i+1)/segments
            v0,v1 = (profile[j][1]-z0)/(z1-z0),(profile[j+1][1]-z0)/(z1-z0)
            uvs.append([(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
    if closed:
        for j, reverse in [(0,True),(len(profile)-1,False)]:
            ids = list(range(j*segments,(j+1)*segments))
            if reverse:
                ids.reverse()
            faces.append(ids)
            uvs.append([(.5+.48*math.cos(2*math.pi*(i%segments)/segments),
                         .5+.48*math.sin(2*math.pi*(i%segments)/segments)) for i in ids])
    obj = mesh_object(context, name, verts, faces, uvs)
    for poly in obj.data.polygons[:(len(profile)-1)*segments]:
        poly.use_smooth = True
    return obj


def create(context, kind, width_mm, depth_mm, height_mm, segments=64, label_fraction=.65):
    if kind not in {"BOX", "BOTTLE", "JAR"}:
        raise ValueError("Unknown packaging kind")
    if (not all(math.isfinite(v) and v > 0 for v in (width_mm,depth_mm,height_mm))
            or not isinstance(segments,int) or not 12 <= segments <= 256):
        raise ValueError("Dimensions must be positive; segments must be 12–256")
    # Blender RNA stores floats with single precision; allow endpoint rounding.
    if not math.isfinite(label_fraction) or not .1-1e-6 <= label_fraction <= .85+1e-6:
        raise ValueError("Label height fraction must be .1–.85")
    scale = .001 / context.scene.unit_settings.scale_length
    w,d,h = [v*scale for v in (width_mm,depth_mm,height_mm)]
    if kind == "BOX":
        return [box(context,w,d,h)]
    r = w/2
    body_top = .78*h if kind == "BOTTLE" else .88*h
    profile = [(r,0),(r,body_top)]
    if kind == "BOTTLE":
        profile += [(r*.46,.9*h),(r*.46,.95*h)]
        cap_r, cap_z = r*.5, .95*h
    else:
        cap_r, cap_z = r*1.02, body_top
    body = revolve(context,"PackForge "+kind.title(),profile,segments)
    cap = revolve(context,"PackForge Cap",[(cap_r,cap_z),(cap_r,h)],segments)
    label_h = body_top*label_fraction
    lower = (body_top-label_h)/2
    gap = min(r*.002, h*.001)
    label = revolve(context,"PackForge Label",[(r+gap,lower),(r+gap,lower+label_h)],segments,False)
    label["label_width_mm"] = 2*math.pi*(r+gap)/scale
    label["label_height_mm"] = label_h/scale
    for child in (cap,label):
        child.parent = body
        child.location = (0,0,0)
    return [body,cap,label]


class PACKFORGE_OT_create(bpy.types.Operator):
    bl_idname = "packforge.create"
    bl_label = "Create Packaging"
    bl_options = {'REGISTER','UNDO'}
    kind: EnumProperty(name="Shape", items=[('BOX','Box',''),('BOTTLE','Bottle',''),('JAR','Jar','')])
    width_mm: FloatProperty(name="Width / Diameter (mm)", default=70, min=1, max=2000)
    depth_mm: FloatProperty(name="Box Depth (mm)", default=45, min=1, max=2000)
    height_mm: FloatProperty(name="Total Height (mm)", default=160, min=1, max=2000)
    segments: IntProperty(name="Round Segments", default=64, min=12, max=256)
    label_fraction: FloatProperty(name="Label / Straight Body", default=.65, min=.1, max=.85)

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT'

    def execute(self, context):
        objects = create(context,self.kind,self.width_mm,self.depth_mm,self.height_mm,
                         self.segments,self.label_fraction)
        for obj in context.selected_objects:
            obj.select_set(False)
        for obj in objects:
            obj.select_set(True)
        context.view_layer.objects.active = objects[-1]
        self.report({'INFO'}, "Created packaging; adjust with F9")
        return {'FINISHED'}


class PACKFORGE_OT_image(bpy.types.Operator, ImportHelper):
    bl_idname = "packforge.load_label"
    bl_label = "Load Label Image"
    bl_options = {'REGISTER','UNDO'}
    filter_glob: StringProperty(default="*.png;*.jpg;*.jpeg;*.tif;*.tiff", options={'HIDDEN'})

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT' and context.object is not None and context.object.type == 'MESH'

    def execute(self, context):
        try:
            image = bpy.data.images.load(self.filepath, check_existing=True)
        except RuntimeError as exc:
            self.report({'ERROR'},str(exc))
            return {'CANCELLED'}
        mat = bpy.data.materials.new("PackForge " + os.path.basename(self.filepath))
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        shader = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
        texture = nodes.new('ShaderNodeTexImage')
        texture.image = image
        mat.node_tree.links.new(texture.outputs['Color'],shader.inputs['Base Color'])
        shader.inputs['Roughness'].default_value = .45
        context.object.data.materials.clear()
        context.object.data.materials.append(mat)
        return {'FINISHED'}


class PACKFORGE_OT_uv(bpy.types.Operator, ExportHelper):
    bl_idname = "packforge.export_uv"
    bl_label = "Export UV Guide (SVG)"
    filename_ext = ".svg"
    filter_glob: StringProperty(default="*.svg", options={'HIDDEN'})

    @classmethod
    def poll(cls, context):
        return (context.mode == 'OBJECT' and context.object is not None
                and context.object.type == 'MESH' and context.object.data.uv_layers.active is not None)

    def execute(self, context):
        mesh = context.object.data
        uv = mesh.uv_layers.active.data
        lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="0 0 2048 2048">',
                 '<rect width="2048" height="2048" fill="white"/>',
                 '<g fill="none" stroke="#245b76" stroke-width="2">']
        for poly in mesh.polygons:
            points = ' '.join(f'{uv[i].uv.x*2048:.4f},{(1-uv[i].uv.y)*2048:.4f}' for i in poly.loop_indices)
            lines.append(f'<polygon points="{points}"/>')
        lines += ['</g>','</svg>']
        try:
            with open(self.filepath,'w',encoding='utf-8') as file:
                file.write('\n'.join(lines))
        except OSError as exc:
            self.report({'ERROR'},str(exc))
            return {'CANCELLED'}
        return {'FINISHED'}


class PACKFORGE_PT_panel(bpy.types.Panel):
    bl_label = "PackForge"
    bl_idname = "PACKFORGE_PT_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "PackForge"

    def draw(self, context):
        col = self.layout.column(align=True)
        for kind,title in [('BOX','Box'),('BOTTLE','Bottle'),('JAR','Jar')]:
            col.operator('packforge.create',text="Create "+title).kind = kind
        self.layout.label(text="Dimensions: F9 after creation")
        self.layout.operator('packforge.load_label')
        self.layout.operator('packforge.export_uv')
        obj = context.object
        if obj and 'label_width_mm' in obj:
            self.layout.label(text=f"Label: {obj['label_width_mm']:.1f} × {obj['label_height_mm']:.1f} mm")


CLASSES = (PACKFORGE_OT_create,PACKFORGE_OT_image,PACKFORGE_OT_uv,PACKFORGE_PT_panel)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)


if __name__ == '__main__':
    register()
