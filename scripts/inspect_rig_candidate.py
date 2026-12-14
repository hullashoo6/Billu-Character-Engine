import bpy,json,sys,math
from mathutils import Vector
from pathlib import Path
r=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(r/'assets/source/v2/calico.glb'))
obj=next(o for o in bpy.context.scene.objects if o.type=='MESH')
coords=[list(obj.matrix_world@v.co) for v in obj.data.vertices]
(r/'previews/v2/calico-vertices.json').write_text(json.dumps(coords))
mins=[min(x[i] for x in coords) for i in range(3)]
maxs=[max(x[i] for x in coords) for i in range(3)]
print('bounds',mins,maxs,'object',obj.name)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=5;s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=480;s.render.resolution_y=440;s.render.image_settings.file_format='PNG';s.render.film_transparent=True
s.world=bpy.data.worlds.new('world');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.72,.66,.57,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.85
def look(o,x):o.rotation_euler=(Vector(x)-o.location).to_track_quat('-Z','Y').to_euler()
p=bpy.data.lights.new('Window','AREA');p.energy=85;p.shape='DISK';p.size=3;l=bpy.data.objects.new('Window',p);s.collection.objects.link(l);l.location=(1,-3,4);look(l,(0,0,.5))
cam=bpy.data.objects.new('Inspection',bpy.data.cameras.new('Inspection'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=max(b-a for a,b in zip(mins,maxs))*1.14
target=[(a+b)/2 for a,b in zip(mins,maxs)]
for name,loc in [('side',(3,0,target[2]+.08)),('front',(0,-4,target[2]+.10)),('hero',(2,-3,target[2]+.52))]:
 cam.location=loc;look(cam,target);s.render.filepath=str(r/f'previews/v2/calico-{name}.png');bpy.ops.render.render(write_still=True)

