import bpy, math, json
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
import numpy as np
R=Path(__file__).resolve().parents[1]
source=R/'assets/source/v2/calico.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
obj=next(o for o in bpy.context.scene.objects if o.type=='MESH')
m=obj.matrix_world.copy()
S=.25
def B(v):return Vector((v[0]*S,v[1]*S,(v[2]+.9448)*S))
for v in obj.data.vertices:v.co=B(m@v.co)
obj.parent=None;obj.matrix_world=Matrix.Identity(4);obj.name='Billu • ginger coat'
bpy.context.view_layer.update()
for p in obj.data.polygons:p.use_smooth=True
for mat in obj.data.materials:
 if not mat or not mat.use_nodes:continue
 for n in mat.node_tree.nodes:
  if n.type=='BSDF_PRINCIPLED':
   n.inputs['Specular IOR Level'].default_value=.22
  if n.type=='TEX_IMAGE' and n.image and n.image.colorspace_settings.name=='sRGB':
   im=n.image; w,h=im.size
   if not w or not h:continue
   rgb=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(rgb)
   p=rgb.reshape((-1,4));c=p[:,:3].copy()
   l=c@np.array([.22,.7,.08],dtype=np.float32)
   # Tint the old near-black fur into natural darker cinnamon stripes; preserve eyes, nose, and socks.
   sat=c.max(axis=1)-c.min(axis=1)
   mask=np.clip((.33-l)/.24,0,1)*np.clip((.30-sat)/.22,0,1)
   target=np.stack((.46+l*.58,.175+l*.54,.064+l*.34),axis=1)
   p[:,:3]=np.clip(c*(1-mask[:,None]*.77)+target*mask[:,None]*.77,0,1)
   im.pixels.foreach_set(rgb);im.update();im.pack()
   im.name='Billu cinnamon fur'
A={
 'Root':((0,0,-.9448),(0,0,-.65),None),
 'Pelvis':((-.02,.34,-.045),(-.055,.18,.18),'Root'),
 'Spine':((-.055,.18,.18),(-.125,-.13,.19),'Pelvis'),
 'Chest':((-.125,-.13,.19),(-.168,-.39,.19),'Spine'),
 'Neck':((-.168,-.39,.19),(-.167,-.59,.43),'Chest'),
 'Head':((-.167,-.59,.43),(-.166,-.81,.56),'Neck'),
 'Jaw':((-.168,-.68,.34),(-.166,-.86,.34),'Head'),
 'Ear.L':((-.34,-.59,.67),(-.42,-.59,.91),'Head'),
 'Ear.R':((.015,-.59,.67),(.06,-.59,.91),'Head'),
 'Tail.01':((.025,.51,.095),(.06,.64,-.05),'Pelvis'),
 'Tail.02':((.06,.64,-.05),(.15,.76,-.27),'Tail.01'),
 'Tail.03':((.15,.76,-.27),(.27,.85,-.43),'Tail.02'),
 'Tail.04':((.27,.85,-.43),(.40,.89,-.42),'Tail.03'),
 'Tail.05':((.40,.89,-.42),(.49,.90,-.27),'Tail.04'),
}
legs={}
for side,fx,hx in [('L',-.322,-.16),('R',-.01,.155)]:
 for key,par,pts in [
  ('Front','Chest',[(fx,-.395,.13),(fx,-.375,-.28),(fx,-.48,-.755),(fx,-.535,-.884)]),
  ('Hind','Pelvis',[(hx,.35,.09),(hx,.18,-.36),(hx,.455,-.57),(hx,.293,-.865)])]:
   names=[f'{key}.{k}.{side}' for k in ['Upper','Lower','Pastern','Paw']]
   for i,n in enumerate(names):
    end=pts[i+1] if i<3 else (pts[i][0],pts[i][1]-.10,pts[i][2]-.005)
    A[n]=(pts[i],end,par if i==0 else names[i-1])
   legs[(key,side)]=(names,pts)
arm=bpy.data.armatures.new('Billu quadruped skeleton')
rig=bpy.data.objects.new('BilluRig',arm);bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True);obj.select_set(False)
bpy.ops.object.mode_set(mode='EDIT')
for n,(h,t,parent) in A.items():
 b=arm.edit_bones.new(n);b.head=B(h);b.tail=B(t);b.use_deform=n!='Root'
 if parent:b.parent=arm.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
# Region-restricted normalized weights prevent bleed between opposite paws and between tail and haunch.
def smooth(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def dist(p,a,b):
 p=Vector(p);u=Vector(a);v=Vector(b)-u
 return (p-u-max(0,min(1,(p-u).dot(v)/v.length_squared))*v).length
names=list(A.keys())[1:];groups={n:obj.vertex_groups.new(name=n) for n in names}
for v in obj.data.vertices:
 x,y,z=(v.co.x/S,v.co.y/S,v.co.z/S-.9448);p=(x,y,z)
 cat=[]
 if y>.55 and (x>.075 or y>.675):cat.extend(n for n in names if n.startswith('Tail'))
 else:
  if y>.36 and z<.29:cat.extend(n for n in names if n.startswith('Tail.01'))
  if z>.22:cat.extend(['Head','Neck'])
  if z>.64 and y<-.41 and abs(x+.167)>.078:cat.append('Ear.L' if x<-.17 else 'Ear.R')
  if y<-.70 and .23<z<.39:cat.append('Jaw')
  if z>-.37:cat+=['Chest','Spine','Pelvis']
  if z<.32:
   leg='Front' if y<-.06 else 'Hind'; mid=-.17 if leg=='Front' else -.005
   side='L' if x<mid else 'R'
   cat.extend(legs[(leg,side)][0])
 if not cat:cat=names
 d=[]
 for n in cat:
  q=dist(p,*A[n][:2]);bias=1.0
  if n.startswith('Ear') and z>.71:bias=.62
  elif n=='Jaw':bias=.94 if z<.34 and y<-.76 else 1.40
  if n in ('Chest','Spine','Pelvis') and z<-.18:bias=1.6
  if n=='Tail.01' and y<.60:bias=1.40
  d.append((q*bias,n))
 d.sort();d=d[:4];ws=[1/(.026+q)**4 for q,n in d];total=sum(ws)
 for w,(_,n) in zip(ws,d):groups[n].add([v.index],w/total,'REPLACE')
mod=obj.modifiers.new('Four-weight skin','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=False;obj.parent=rig

# Thin tapered whisker geometry follows the head bone in both Blender and glTF.
verts=[]; faces=[]
for side in (-1,1):
 for j in range(4):
  start=Vector((-.167+side*.078,-.865+j*.005,.349+j*.025))
  length=(.205,.25,.26,.216)[j]
  offset=len(verts)
  for k in range(7):
   t=k/6
   p=start+Vector((side*length*t,.032*t+.065*t*t,(j-1.55)*.031*t-.028*t*t))
   rr=.0043*(1-.92*t)
   for ci in range(4):
    a=ci*math.tau/4
    verts.append(tuple(B(p+Vector((0,rr*math.cos(a),rr*math.sin(a))))))
  for k in range(6):
   for c in range(4):faces.append((offset+4*k+c,offset+4*k+(c+1)%4,offset+4*(k+1)+(c+1)%4,offset+4*(k+1)+c))
wm=bpy.data.meshes.new('Whisker cage');wm.from_pydata(verts,[],faces);wm.update()
wh=bpy.data.objects.new('Pale tapered whiskers',wm);bpy.context.collection.objects.link(wh)
wmat=bpy.data.materials.new('Warm ivory');wmat.diffuse_color=(.87,.82,.72,1);wh.data.materials.append(wmat)
vg=wh.vertex_groups.new(name='Head');vg.add(list(range(len(verts))),1.,'REPLACE');wmod=wh.modifiers.new('Head skin','ARMATURE');wmod.object=rig;wh.parent=rig

# Vertical eyelid morphs are deliberately local to each eye; no whole-head squash.
obj.shape_key_add(name='Basis');blink=obj.shape_key_add(name='Blink')
for v in obj.data.vertices:
 x,y,z=v.co.x/S,v.co.y/S,v.co.z/S-.9448
 factor=0;delta=0
 for e in (-.275,-.075):
  q=((x-e)/.088)**2+((z-.516)/.092)**2+((y+.79)/.145)**2
  f=smooth((1.16-q)/.65)
  if f>factor:factor=f;delta=.516-z
 blink.data[v.index].co.z+=S*delta*factor*.79
# Relative transforms in anatomical world axes, avoiding arbitrary bone-roll dependence.
def turn(n,degs):
 p=rig.pose.bones[n];p.rotation_mode='QUATERNION'
 w=Quaternion((1,0,0),math.radians(degs[0]))@Quaternion((0,1,0),math.radians(degs[1]))@Quaternion((0,0,1),math.radians(degs[2]))
 q=p.bone.matrix_local.to_quaternion()
 p.rotation_quaternion=q.inverted()@w@q
def root(dx,dy,dz):
 pb=rig.pose.bones['Root'];pb.location=pb.bone.matrix_local.to_quaternion().inverted()@Vector((S*dx,S*dy,S*dz))
def set_world(n,rot):
 p=rig.pose.bones[n]; p.rotation_mode='QUATERNION'
 rest=p.bone.matrix_local.to_quaternion()
 parent=p.parent.matrix.to_quaternion()@p.parent.bone.matrix_local.to_quaternion().inverted()
 p.rotation_quaternion=rest.inverted()@parent.inverted()@rot@rest
def paws(key,side,forward,lift,spread=0):
 bones,raw=legs[(key,side)];a,b,c,d=[B(q) for q in raw]
 hip=rig.pose.bones[bones[0]].head.copy()
 target=c+Vector((spread*S,forward*S,lift*S))
 ab=(b-a).length;bc=(c-b).length
 axis=target-hip;length=max(.001,min((axis.length),ab+bc-.001));axis.normalize()
 pull=(b-a)-axis*(b-a).dot(axis)
 if pull.length<.0001:pull=Vector((0,1,0))-axis*axis.y
 pull.normalize()
 along=(ab*ab-bc*bc+length*length)/(2*length)
 mid=hip+axis*along+pull*math.sqrt(max(0,ab*ab-along*along))
 end=hip+axis*length
 for n,v0,v1 in [(bones[0],b-a,mid-hip),(bones[1],c-b,end-mid)]:
  if v1.length>1e-6:set_world(n,v0.rotation_difference(v1));bpy.context.view_layer.update()
 # Reorient wrist/paw to the floor plane even while the knee flexes.
 set_world(bones[2],Quaternion((1,0,0),min(.36,lift*.75)));bpy.context.view_layer.update()
 set_world(bones[3],Quaternion((1,0,0),0))
def env(t,a,b,c,d):return smooth((t-a)/max(.001,b-a))*(1-smooth((t-c)/max(.001,d-c)))
def lerp(a,b,t):return a+(b-a)*t
durations={'Idle':4.2,'Walk':1.13,'Trot':.76,'Run':.61,'Sit':1.6,'Stand':1.6,'LieDown':2.,'Sleep':4.4,'Wake':2.,'Stretch':2.7,'Jump':1.35,'Land':.55,'Groom':3.4,'Pounce':1.4,'Play':2.6,'Dance':2.8,'Listen':1.7,'Think':2.4,'Speak':.86,'Meow':1.3,'Knock':2.9,'Blink':.47,'EarFlick':.7,'TailFlick':1.15,'LookLeft':1.15,'LookRight':1.15,'Touch':1.2,'Happy':1.5}
FPS=24
def pose(name,t,D):
 r=rig.pose.bones
 for p in r:p.location=(0,0,0);p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0);p.scale=(1,1,1)
 pulse=math.sin(math.tau*t);breath=math.sin(math.tau*t*(1 if name in ('Idle','Sleep') else .65))
 dz=.006*breath;dy=0;dx=0
 head=[0,0,0];ch=[0,0,0];pel=[0,0,0]
 tail=2.4*pulse;ear=0;jaw=0;closed=0
 goals={k:[0.,0.,0.] for k in legs}
 if name in ('Walk','Trot','Run'):
  stride={'Walk':.255,'Trot':.31,'Run':.40}[name]
  for j,k in enumerate(goals):
   phase={('Front','L'):0,('Front','R'):.5,('Hind','L'):.71,('Hind','R'):.21}[k] if name=='Walk' else {('Front','L'):0,('Front','R'):.50,('Hind','L'):.50,('Hind','R'):0}[k]
   u=(t+phase)%1;a=.64 if name=='Walk' else .56
   if u<a: goals[k]=[lerp(-stride,stride,u/a),0,0]
   else:
    v=(u-a)/(1-a);goals[k]=[lerp(stride,-stride,smooth(v)),math.sin(math.pi*v)*(.13 if name=='Walk' else .25),0]
  dz=(.022 if name=='Walk' else .055)*math.cos(4*math.pi*t);ch[0]=3*pulse;pel[0]=-4*pulse;head[0]=-2*pulse
 if name in ('Sit','Stand','LieDown','Wake','Sleep','Groom'):
  u=smooth(t) if name in ('Sit','LieDown') else 1-smooth(t) if name in ('Stand','Wake') else 1
  low=.55 if name in ('LieDown','Wake','Sleep') else .32
  dz-=low*u;dy+=.13*u;pel[0]=13*u;ch[0]=-16*u
  for key,side in goals:goals[key,side]=[(-.09 if key=='Front' else -.12)*u,0,(.08 if side=='R' else -.08)*u] 
  if name=='Sleep':head[0]=28;head[1]=7;closed=1;tail*=.38
  if name=='Wake':closed=1-smooth(t*2);head[0]=26*u
  if name=='Groom':
   p=env(t,.11,.23,.81,1);goals['Front','R']=[-.34*p,.38*p,0];head[0]=22*p+5*p*math.sin(8*math.pi*t);head[2]=6*p;jaw=.13*p
 if name in ('Jump','Pounce','Land','Stretch'):
  a=env(t,.02,.22,.65,.98)
  if name in ('Jump','Pounce'):
   fly=max(0,math.sin(math.pi*min(1,max(0,(t-.24)/.55))))
   dz+=.43*fly-.15*env(t,0,.12,.19,.29)-.085*env(t,.73,.80,.84,1);ch[0]=16*fly
   for k in goals:goals[k]=[(-.17 if k[0]=='Front' else .06)*fly,max(0,dz)+.18*fly,0]
  if name=='Land':dz-=.10*a;ch[0]=12*a
  if name=='Stretch':
   dz-=.19*a;dy-=.12*a;ch[0]=16*a;head[0]=14*a
   for k in goals:goals[k]=[(-.32 if k[0]=='Front' else .05)*a,0,0]
 if name in ('Listen','Think','LookLeft','LookRight','Touch','Happy'):
  u=env(t,.03,.27,.66,1)
  ear=11*u;head[2]=(16 if name=='LookLeft' else -16 if name=='LookRight' else 8)*u
  head[1]=4*u;head[0]=5*u
  if name=='Happy':tail+=12*u;closed=.3*u
 if name in ('Knock','Play','Dance'):
  if name=='Knock':
   ready=env(t,.17,.37,.72,.95)
   bumps=env(t,.38,.46,.48,.53)+.73*env(t,.56,.625,.65,.70)
   p=ready*.72+bumps*.28;head[2]=6*ready;ear=8*ready
  else:
   p=env(t,.07,.24,.7,1)*(.7+.28*math.sin(4*math.pi*t));head[2]=8*pulse
  dx=-.055*p;ch[1]=6*p
  goals['Front','R']=[-.36*p,.46*p,0]
  if name=='Dance':goals['Front','L']=[-.12*(1-p),.10*max(0,-pulse),0];tail+=9*pulse
 if name in ('Speak','Meow'):
  u=env(t,.08,.22,.63,.96);jaw=u*(.27+.48*(1 if name=='Meow' else abs(math.sin(3*math.pi*t))));head[0]=4*u
 if name in ('Blink','Idle'):
  k=t if name=='Blink' else (t-.39)/.14
  closed=env(k,.12,.32,.47,.79)
 if name=='EarFlick':ear=24*env(t,.08,.32,.42,.85)
 if name=='TailFlick':tail+=19*env(t,.07,.22,.36,.86)*math.sin(2*math.pi*t)
 root(dx,dy,dz)
 for n,d in [('Chest',ch),('Pelvis',pel),('Head',head),('Neck',[.18*head[0],0,.34*head[2]]),('Ear.L',[0,ear*.32,-ear]),('Ear.R',[0,-ear*.33,ear]),('Jaw',[-19*jaw,0,0])]+[(f'Tail.{i:02}',[0,.35*tail,tail/(1+.27*i)]) for i in range(1,6)]:
  turn(n,d)
 bpy.context.view_layer.update()
 for k,g in goals.items():paws(*k,*g);bpy.context.view_layer.update()
 blink.value=closed

scene=bpy.context.scene;scene.render.fps=FPS
clips={}
# Each skeletal action exports on a dedicated NLA track with sampled curves.
for name,D in durations.items():
 a=bpy.data.actions.new(name)
 rig.animation_data_create();rig.animation_data.action=a
 for f in range(1,round(D*FPS)+2,2):
  t=min(1,(f-1)/max(1,round(D*FPS)))
  pose(name,t,D)
  for pb in rig.pose.bones:
   pb.keyframe_insert(data_path='rotation_quaternion',frame=f,group=pb.name)
   if pb.name=='Root':pb.keyframe_insert(data_path='location',frame=f,group=pb.name)
  if name in ('Blink','Idle','Sleep','Wake','Happy'):
   blink.keyframe_insert(data_path='value',frame=f,group='Face')
 clips[name]={'frames':int(a.frame_range[1]),'seconds':round(float(a.frame_range[1]-a.frame_range[0])/FPS,3),'loop':name in ('Idle','Walk','Trot','Run','Sleep')}
 rig.animation_data.action=None
 track=rig.animation_data.nla_tracks.new();track.name=name;track.strips.new(name,1,a);track.mute=True
 if obj.data.shape_keys.animation_data and obj.data.shape_keys.animation_data.action:
  ad=obj.data.shape_keys.animation_data; sk=ad.action;sk.name=name+' Face';ad.action=None
  tr=ad.nla_tracks.new();tr.name=name;tr.strips.new(name,1,sk);tr.mute=True
 print('Clip',name,flush=True)
bpy.context.view_layer.update()
# Reset bind pose before export. glTF NLA name merges face and body channels of the same clip.
for p in rig.pose.bones:
 p.location=(0,0,0);p.rotation_quaternion=(1,0,0,0);p.scale=(1,1,1)
blink.value=0
bpy.context.view_layer.update()
for ad in [rig.animation_data,obj.data.shape_keys.animation_data]:
 if ad:
  for n in ad.nla_tracks:n.mute=False
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);obj.select_set(True);wh.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(R/'exports/rigged-v2/Billu-Rigged.glb'),export_format='GLB',use_selection=True,export_animation_mode='NLA_TRACKS',export_animations=True,export_morph=True,export_morph_animation=True,export_extras=True)
(R/'exports/rigged-v2/billu-animations.json').write_text(json.dumps({'fps':FPS,'actions':clips,'visual':'Mint CC0 calico geometry, warm-coat adaptation','axis':'glTF Y up, +Z forward','recommendedWidthDp':84},indent=2))
# Render production source, not a different character.
for ad in [rig.animation_data,obj.data.shape_keys.animation_data]:
 if ad:
  for n in ad.nla_tracks:n.mute=True
for ad in [rig.animation_data,obj.data.shape_keys.animation_data]:
 if ad:
  tr=ad.nla_tracks.get('Idle')
  if tr:tr.mute=False
s=scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=630;s.render.resolution_y=560;s.render.film_transparent=False;s.render.image_settings.file_format='PNG'
s.world=bpy.data.worlds.new('Warm paper');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.31,.28,.23,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.55
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,x,power,size,color):
 l=bpy.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=size;l.color=color;o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=x;aim(o,(0,0,.22))
area('Window',(0.1,-.67,.75),20,.65,(1,.83,.68));area('Bounce',(-.62,-.20,.47),8,.55,(.83,.9,1));area('Edge',(.28,.55,.6),19,.36,(1,.76,.56))
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-.004))
floor=bpy.context.object;floor.name='Render floor';mat=bpy.data.materials.new('Warm white linen');mat.diffuse_color=(.51,.43,.33,1);floor.data.materials.append(mat)
c=bpy.data.objects.new('Portrait camera',bpy.data.cameras.new('Portrait camera'));s.collection.objects.link(c);c.location=(.61,-1.15,.50);aim(c,(0,0,.229));s.camera=c;c.data.type='ORTHO';c.data.ortho_scale=.71
s.frame_start=1;s.frame_end=100;s.frame_set(10)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'blender/v2/Billu-Rigged.blend'))
s.render.filepath=str(R/'previews/v2/Billu-3D-portrait.png');bpy.ops.render.render(write_still=True)


