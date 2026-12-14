import os,zipfile,hashlib
from pathlib import Path
p=Path.cwd();d=p/'exports/rigged-v2'
arc=p/'exports/Billu-Rigged-3D.zip'
pack={'Start-3D-Billu.cmd':'Start-3D-Billu.cmd','README.md':'exports/rigged-v2/README.md',
      'blender/Billu-Rigged.blend':'blender/v2/Billu-Rigged.blend','exports/rigged-v2/Billu-Rigged.glb':'exports/rigged-v2/Billu-Rigged.glb',
      'assets/source/v2/calico.glb':'assets/source/v2/calico.glb','scripts/build_billu_rigged.py':'scripts/build_billu_rigged.py','scripts/preview.mjs':'scripts/preview.mjs',
      'billu-animations.json':'exports/rigged-v2/billu-animations.json','validation.json':'exports/rigged-v2/validation.json',
      'documentation/ANDROID_INTEGRATION.md':'documentation/ANDROID_INTEGRATION.md','previews/Billu-3D-portrait.png':'previews/v2/Billu-3D-portrait.png'}
for f in ('viewer/rig-v2.html','viewer/rig-v2.css','viewer/rig-v2.mjs','node_modules/three/build/three.module.js','node_modules/three/build/three.core.js','node_modules/three/examples/jsm/loaders/GLTFLoader.js','node_modules/three/examples/jsm/utils/BufferGeometryUtils.js','node_modules/three/examples/jsm/utils/SkeletonUtils.js','node_modules/three/LICENSE'):
 pack[f]=f
apk=p/'android-preview/app/build/outputs/apk/debug/app-debug.apk'
if apk.is_file():pack['Billu-3D-preview-debug.apk']=str(apk)
for f in ('settings.gradle.kts','build.gradle.kts','gradle.properties','gradlew.bat','gradle/wrapper/gradle-wrapper.jar','gradle/wrapper/gradle-wrapper.properties','app/build.gradle.kts','app/src/main/AndroidManifest.xml','app/src/main/java/dev/billu/preview/MainActivity.java'):
 a='android-preview/'+f
 if (p/a).is_file():pack[a]=a
with zipfile.ZipFile(arc,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for name,source in pack.items():z.write(p/source,'Billu-Rigged-3D/'+name)
 z.writestr('Billu-Rigged-3D/BUILDER.txt','The prebuilt Windows renderer needs Node.js only. Use Start-3D-Billu.cmd, or set BILLU_PORT=8423 and run node scripts/preview.mjs. Blender and the source mesh are not required for playback. For rebuilding with Blender, copy the .blend and GLB to your own export paths by editing scripts/build_billu_rigged.py as needed. For rebuilding the separate Android harness, copy the viewer JS/CSS/HTML, GLB, and bundled Three.js modules into android-preview/app/src/main/assets by basename; set the installed Android SDK path, then assembleDebug. No part requires editing the main assistant.\n')
with zipfile.ZipFile(arc) as z:assert z.testzip() is None
print('ZIP',arc.stat().st_size,'APK included',apk.is_file(),'SHA256',hashlib.sha256(arc.read_bytes()).hexdigest())
