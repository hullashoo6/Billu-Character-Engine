import sys,math,subprocess,json,hashlib,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.tool-cache/motiondeps'))
import numpy as np,cv2,imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont,ImageFilter
cv2.setNumThreads(2)
S=192; FPS=24; EXPORT=ROOT/'exports/pocket-asset-v1'; EXPORT.mkdir(parents=True,exist_ok=True)
SRC=ROOT/'assets/source/billu-study.png'
sheet=Image.open(SRC).convert('RGBA')
# Register the planted white paw between seated shots. Keep one scale and a common ground line.
anchors=[(343,467),(331,467),(343,467),(350,474),(303,474),(388,446)]
def artwork(i):
 x=(i%3)*512;y=(i//3)*512
 src=sheet.crop((x,y,x+512,y+512)); ax,ay=anchors[i]
 scale=.349 if i != 5 else .322
 im=src.resize((int(512*scale),int(512*scale)),Image.Resampling.LANCZOS)
 frame=Image.new('RGBA',(S,S))
 frame.alpha_composite(im,(round(122-ax*scale),round(171-ay*scale)))
 a=np.asarray(frame,dtype=np.float32)/255
 a[:,:,:3]*=a[:,:,3:4]
 return a
P=[artwork(i) for i in range(6)]
X,Y=np.meshgrid(np.arange(S,dtype=np.float32),np.arange(S,dtype=np.float32))
def map_px(a,mx,my):
 return cv2.remap(a,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
def view(a):
 a=np.clip(a,0,1); rgb=np.divide(a[:,:,:3],a[:,:,3:4],out=np.zeros_like(a[:,:,:3]),where=a[:,:,3:4]>.001)
 return Image.fromarray(np.uint8(np.round(255*np.concatenate((np.clip(rgb,0,1),a[:,:,3:4]),axis=-1))))
def gray(a):
 return cv2.cvtColor(np.uint8(np.clip((a[:,:,:3]+(1-a[:,:,3:4])*.25)*255,0,255)),cv2.COLOR_RGB2GRAY)
flow=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);flow.setFinestScale(0)
F={}
for i,j in ((0,2),(0,1),(2,3),(3,4),(3,0)):
 for a,b in ((i,j),(j,i)):
  v=flow.calc(gray(P[a]),gray(P[b]),None)
  F[a,b]=np.clip(cv2.GaussianBlur(v,(0,0),1.05),-37,37)
def ease(t): t=max(0,min(1,t));return t*t*(3-2*t)
def tween(i,j,t):
 if i==j or t<=0:return P[i]
 if t>=1:return P[j]
 v,u=F[i,j],F[j,i]
 a=map_px(P[i],X-t*v[:,:,0],Y-t*v[:,:,1]); b=map_px(P[j],X-(1-t)*u[:,:,0],Y-(1-t)*u[:,:,1])
 # Premultiplied blending prevents dark halos; a tight exposure curve avoids double contours.
 mix=ease(t)
 return a*(1-mix)+b*mix
def alive(a,t,quiet=False):
 breath=math.sin(2*math.pi*t/(3.7 if quiet else 3.2))
 ribs=np.exp(-((X-98)/38)**2-((Y-(140 if quiet else 119))/38)**2)
 planted=np.clip((171-Y)/30,0,1)
 tail=np.exp(-((X-47)/21)**2-((Y-163)/14)**2)
 twitch=math.sin(2*math.pi*t/4.8)*(.45 if quiet else .75)
 return map_px(a,X-breath*.55*ribs-twitch*tail,Y+breath*.78*ribs*planted)
def eval_keys(keys,t):
 for (left,i),(right,j) in zip(keys,keys[1:]):
  if t<=right:return tween(i,j,ease((t-left)/(right-left)))
 return P[keys[-1][1]]
clips={}
def render(name,seconds,fn):
 n=round(seconds*FPS);clips[name]=[view(fn(f/FPS)) for f in range(n)]
render('idle',3.20,lambda t:alive(eval_keys([(0,0),(1.23,0),(1.34,1),(1.43,1),(1.65,0),(3.20,0)],t),t))
render('listen',1.80,lambda t:alive(eval_keys([(0,0),(.13,0),(.57,2),(1.22,2),(1.80,0)],t),t))
knock=[(0,0),(.19,0),(.58,2),(.84,2),(1.27,3),(1.47,3),(1.68,4),(1.75,4),(1.98,3),(2.11,3),(2.30,4),(2.35,4),(2.55,3),(3.12,0),(3.50,0)]
render('knock',3.50,lambda t:alive(eval_keys(knock,t),t))
render('rest',3.70,lambda t:alive(P[5],t,True))

# Transparent runtime sheets; fixed pixel cell and foot origin, split by clip for lazy decoding.
meta={'schema':'billu.atlas.v1','art':'Original ginger-and-white pocket study','fps':FPS,'cellPx':[160,160],'originPx':[102,143],'suggestedWidthDp':84,'alpha':'straight','clips':{},'knockAudio':'optional; never autoplay','defaultKnock':'explicit trigger only'}
for name,seq in clips.items():
 cols=8;rows=math.ceil(len(seq)/cols); atlas=Image.new('RGBA',(160*cols,160*rows))
 for i,frame in enumerate(seq):atlas.paste(frame.resize((160,160),Image.Resampling.LANCZOS),((i%cols)*160,(i//cols)*160))
 outfile=f'billu-{name}.webp';atlas.save(EXPORT/outfile,format='WEBP',lossless=True,method=4)
 meta['clips'][name]={'image':outfile,'frames':len(seq),'columns':cols,'loop':name in ('idle','rest'),'next':'idle' if name in ('knock','listen') else None}
meta['clips']['knock']['events']=[{'frame':40,'name':'glass_tap','strength':1.0},{'frame':55,'name':'glass_tap','strength':.65}]
(EXPORT/'billu-motion.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
clips['idle'][0].save(EXPORT/'billu-idle.png')

# Phone-size review export. Pause between beats to make the character feel unhurried.
W,H=540,960
bg=Image.new('RGB',(W,H),'#f4ece1');draw=ImageDraw.Draw(bg)
font=Path('C:/Windows/Fonts/segoeui.ttf');bold=Path('C:/Windows/Fonts/segoeuib.ttf')
def ft(sz,b=False):return ImageFont.truetype(str(bold if b else font),sz)
draw.text((47,35),'BILLU',font=ft(34,True),fill='#372b24'); draw.text((48,84),'GLASS TAP  /  CHARACTER STUDY',font=ft(13),fill='#936147')
phone=(43,126,497,869);draw.rounded_rectangle(phone,radius=39,fill='#322820')
for iy in range(132,863):
 t=(iy-132)/731;c=tuple(round((1-t)*a+t*b) for a,b in zip((240,196,166),(246,223,194)))
 # Clip each horizontal segment to the round phone border.
 edge=min(iy-132,862-iy,35)
 inset=round(35-math.sqrt(max(0,35**2-(35-edge)**2)))
 draw.line((49+inset,iy,490-inset,iy),fill=c)
draw.text((70,151),'9:41',font=ft(15,True),fill='#472e20')
draw.text((70,237),'Good morning.',font=ft(36,True),fill='#452b1e')
draw.text((72,290),'A quiet moment before the day starts.',font=ft(16),fill='#6b4530')
for ix,y in enumerate((345,409,473)):
 draw.rounded_rectangle((71,y,465-ix*67,y+47),radius=15,fill='#fff0de',outline='#fff9ef',width=2)
draw.rounded_rectangle((214,842,327,846),radius=2,fill='#816754')
draw.text((48,903),'Local animation asset  /  no sound required',font=ft(14),fill='#70513e')
def composite(im,knock_frame=None):
 b=bg.copy();sc=.91
 sz=round(S*sc);layer=im.resize((sz,sz),Image.Resampling.LANCZOS)
 # 110px tall character inside a 454px phone; no drawn UI crosses its corner.
 x,y=333,654
 sh=Image.new('RGBA',(W,H));sd=ImageDraw.Draw(sh)
 sd.ellipse((382,804,468,812),fill=(57,39,19,36));sh=sh.filter(ImageFilter.GaussianBlur(4))
 b.paste(sh,(0,0),sh);b.paste(layer,(x,y),layer)
 if knock_frame is not None:
  a=min((knock_frame-f for f in (40,55) if knock_frame>=f),default=99)
  if a<6:
   g=Image.new('RGBA',(W,H));gd=ImageDraw.Draw(g)
   gd.ellipse((414-6-a,729-5-a,414+6+a,729+5+a),outline=(255,248,235,int(145*(1-a/6))),width=2)
   b.paste(g,(0,0),g)
 return b
demo=[('idle',48),('knock',84),('idle',60)]
preview=ROOT/'previews/Billu-glass-tap-preview.mp4'
exe=imageio_ffmpeg.get_ffmpeg_exe()
sub=subprocess.Popen([exe,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','2','-preset','medium','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(preview)],stdin=subprocess.PIPE)
for name,n in demo:
 for i in range(n):sub.stdin.write(composite(clips[name][i%len(clips[name])],i if name=='knock' else None).tobytes())
sub.stdin.close()
if sub.wait():raise RuntimeError('video encoding failed')
# Contact sheet from the actual composited frames, not unrelated concept art.
q=Image.new('RGB',(288*4,310),'#f4ece1')
for j,i in enumerate((22,32,40,66)):
 frame=composite(clips['knock'][i],i).crop((276,608,510,872)).resize((276,290),Image.Resampling.LANCZOS)
 q.paste(frame,(j*288+6,8))
q.save(ROOT/'previews/Billu-motion-contact.png')
print(json.dumps({'frames':{k:len(v) for k,v in clips.items()},'preview_bytes':preview.stat().st_size,'source_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest()}))

