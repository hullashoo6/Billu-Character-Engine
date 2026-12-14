import sys,json,zipfile,hashlib,subprocess,re
from pathlib import Path
from PIL import Image,ImageChops
root=Path.cwd();sys.path.insert(0,str(root/'.tool-cache/motiondeps'));import imageio_ffmpeg
d=root/'exports/pocket-asset-v1';m=json.loads((d/'billu-motion.json').read_text())
for k,v in m['clips'].items():
 im=Image.open(d/v['image']).convert('RGBA')
 assert im.width==v['columns']*160 and im.height>=((v['frames']+v['columns']-1)//v['columns'])*160
 def frame(i): 
  x=(i%v['columns'])*160;y=(i//v['columns'])*160
  return im.crop((x,y,x+160,y+160))
 for i in range(v['frames']):
  a=frame(i).getchannel('A');lo,hi=a.getextrema();bounds=a.point(lambda v:255 if v>80 else 0).getbbox()
  assert lo==0 and hi>240 and bounds and min(bounds[:2])>=2 and max(bounds[2:])<=158,(k,i,bounds)
 assert any(ImageChops.difference(frame(0).getchannel('A'),frame(i).getchannel('A')).getbbox() for i in range(1,v['frames']))
 print(k,v['frames'],im.size,(d/v['image']).stat().st_size)
mp4=root/'previews/Billu-glass-tap-preview.mp4'
dec=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-i',str(mp4),'-f','null','-'],capture_output=True,text=True,check=True)
assert 'Duration: 00:00:08.00' in dec.stderr and re.search(r'frame=\s*192',dec.stderr),dec.stderr
archive=root/'exports/Billu-Glass-Tap-Asset.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for f in sorted(d.iterdir()):
  if f.is_file():z.write(f,'Billu-Glass-Tap/'+f.name)
 z.write(root/'assets/source/billu-study.png','Billu-Glass-Tap/source/billu-original-poses.png')
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
print('MP4 decoded: 192 frames, 8.00s. Archive:',archive.stat().st_size,'bytes.')
