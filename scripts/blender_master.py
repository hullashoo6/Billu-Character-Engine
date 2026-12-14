import bpy,sys,json
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root/'exports/android/billu-ginger.glb'))
scene=bpy.context.scene
rig=next(x for x in scene.objects if x.type=='ARMATURE')
scene.render.engine='CYCLES'
scene.cycles.device='CPU';scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.render.threads_mode='FIXED';scene.render.threads=2
scene.render.resolution_x=840;scene.render.resolution_y=700;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.render.fps=24
scene.view_settings.view_transform='AgX'
scene.world=bpy.data.worlds.new('Warm dark studio');scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.17,.19,.15,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.38
def aim(obj,target):obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,power,size,color):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;data.color=color
    obj=bpy.data.objects.new(name,data);scene.collection.objects.link(obj);obj.location=loc;aim(obj,(0,0,.15))
light('Warm key',(.38,-.65,.8),63,.64,(1,.80,.62))
light('Soft neutral fill',(-.5,-.25,.47),30,.8,(.82,.91,1))
light('Warm back edge',(.35,.56,.64),50,.45,(1,.89,.67))
bpy.ops.mesh.primitive_plane_add(size=180,location=(0,0,-.004))
floor=bpy.context.object;floor.name='Preview floor (not in mobile asset)'
mat=bpy.data.materials.new('Olive studio');mat.diffuse_color=(.12,.17,.108,1);floor.data.materials.append(mat)
camera=bpy.data.objects.new('Three-quarter portrait',bpy.data.cameras.new('Preview lens'));scene.collection.objects.link(camera);camera.location=(.65,-.87,.46);aim(camera,(0,-.002,.14));camera.data.type='ORTHO';camera.data.ortho_scale=.69;scene.camera=camera
ad=rig.animation_data; chosen=next((x for x in bpy.data.actions if x.name.casefold().split('.')[0].startswith('idle')),None)
if chosen is not None:
    for track in ad.nla_tracks:track.mute=True
    ad.action=chosen
    if chosen.slots:ad.action_slot=chosen.slots[0]
scene.frame_start=1;scene.frame_end=73;scene.frame_set(19)
bpy.ops.file.pack_all()
if not (root/'blender/Billu.blend').exists():
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/Billu.blend'))
report={'bones':len(rig.data.bones),'mesh_objects':[(x.name,len(x.data.vertices)) for x in scene.objects if x.type=='MESH' and x!=floor],'actions':[a.name for a in bpy.data.actions],'render_engine':scene.render.engine}
(root/'documentation/blender-inspection.json').write_text(json.dumps(report,indent=2),encoding='utf8')
scene.render.filepath=str(root/'previews/Billu-portrait.png')
bpy.ops.render.render(write_still=True)
print(json.dumps(report))

