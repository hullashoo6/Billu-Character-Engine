import sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path('.tool-cache/motiondeps').resolve()));import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
fs=list(Path('previews/v2/frames').glob('frame-*.jpg'))
assert len(fs)==239,len(fs)
out='previews/v2/Billu-3D-full-motion.mp4'
subprocess.run([ff,'-v','error','-y','-framerate','15','-start_number','0','-i','previews/v2/frames/frame-%04d.jpg','-c:v','libx264','-threads','2','-preset','medium','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',out],check=True)
subprocess.run([ff,'-v','error','-y','-i',out,'-vf','fps=1/2.6,scale=216:-1,tile=3x2','-frames:v','1','-update','1','previews/v2/Billu-3D-full-contact.png'],check=True)
q=subprocess.run([ff,'-hide_banner','-i',out,'-f','null','-'],capture_output=True,text=True,check=True)
print('Verified MP4',Path(out).stat().st_size,'bytes, 239 input frames')
print(next(s.strip() for s in q.stderr.splitlines() if 'Duration:' in s))
