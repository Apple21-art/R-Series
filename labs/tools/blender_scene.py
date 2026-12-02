"""Build a native Blender inspection scene from the supplied GLBs.
Run: blender -b -t 4 --python tools/blender_scene.py
Or run this script in Blender's scripting workspace (save it on disk first).
"""
import bpy
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'; scene.unit_settings.length_unit='METERS'
for name,x in [('blunt',-.42),('cone',0),('sharp',.42)]:
    previous=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'models'/f'{name}.glb'))
    imported=set(bpy.data.objects)-previous
    group=bpy.data.collections.new(name.title()+' / controlled'); scene.collection.children.link(group)
    for obj in imported:
        for c in list(obj.users_collection): c.objects.unlink(obj)
        group.objects.link(obj)
        if obj.parent not in imported: obj.location.x+=x
        if obj.type=='MESH': obj.name=name.title()+' — controlled visual specimen'
    curve=bpy.data.curves.new(name+' label','FONT');curve.body=name.upper();curve.size=.055;curve.align_x='CENTER';obj=bpy.data.objects.new(name+' label',curve);scene.collection.objects.link(obj);obj.location=(x,-.16,-.035);obj.rotation_euler=(1.570796,0,0)
def aim(obj,point): obj.rotation_euler=(Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(1.65,-3.2,1.45));cam=bpy.context.object;aim(cam,(0,0,.55));cam.data.type='ORTHO';cam.data.ortho_scale=1.65;scene.camera=cam
for location,energy,size in [((1,-2,2.5),350,2),((-2,-1,1.7),220,2),((.3,2,1.8),250,1.5)]:
    bpy.ops.object.light_add(type='AREA',location=location);obj=bpy.context.object;obj.data.energy=energy;obj.data.shape='DISK';obj.data.size=size;aim(obj,(0,0,.6))
scene.world.color=(.12,.12,.12);scene.render.resolution_x=1600;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_distance=2.3;area.spaces.active.region_3d.view_location=(0,0,.55);area.spaces.active.region_3d.view_rotation=cam.rotation_euler.to_quaternion();area.spaces.active.shading.color_type='VERTEX'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'RocketLab-Inspection.blend'))
