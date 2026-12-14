import bpy,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'blender/Billu.blend'))
rig=next(x for x in bpy.context.scene.objects if x.type=='ARMATURE')
assert len(rig.data.bones)==32
assert len(bpy.data.actions)==9
s=bpy.data.scenes.new('Recorded motion check')
editor=s.sequence_editor_create()
clip=editor.strips.new_movie('Billu motion',str(root/'previews/Billu-motion-preview.webm'),1,1)
assert clip.frame_duration>40
print('Reopened rig and nine clips. Video frames:',clip.frame_duration, 'source fps:',clip.fps)
