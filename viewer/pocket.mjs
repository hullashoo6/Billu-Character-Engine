const stage=document.querySelector('#phone'), canvas=document.querySelector('#pet'), context=canvas.getContext('2d'), state=document.querySelector('#state'), sound=document.querySelector('#sound');
const sheet=new Image();sheet.src='/billu-study.png';await sheet.decode();
const pix=document.createElement('canvas');pix.width=sheet.width;pix.height=sheet.height;const pc=pix.getContext('2d',{willReadFrequently:true});pc.drawImage(sheet,0,0);
const rgba=pc.getImageData(0,0,pix.width,pix.height).data;
function frame(i){
  const cw=pix.width/3,ch=pix.height/2,left=Math.round(i%3*cw),top=Math.round(Math.floor(i/3)*ch),right=Math.round(left+cw),bottom=Math.round(top+ch);
  let l=right,r=left,t=bottom,b=top;
  for(let y=top+2;y<bottom-2;y++)for(let x=left+2;x<right-2;x++)if(rgba[(y*pix.width+x)*4+3]>110){l=Math.min(x,l);r=Math.max(x,r);t=Math.min(y,t);b=Math.max(y,b);}
  if(r<=l||b<=t)throw Error('Missing pose '+i);
  return {x:Math.max(left,l-3),y:Math.max(top,t-3),w:r-l+7,h:b-t+7};
}
const frames=Array.from({length:6},(_,i)=>frame(i));let w=0,h=0,dpr=1;
function sync(){w=stage.clientWidth;h=stage.clientHeight;dpr=Math.min(window.devicePixelRatio||1,2);canvas.width=w*dpr;canvas.height=h*dpr;}
new ResizeObserver(sync).observe(stage);sync();
let mode='idle', started=performance.now(), nextBlink=started+2500, nextLook=started+5300, blinkEnd=0,lookEnd=0,lastTouch=started,old=started,clock=started,hit=-1,ringAt=0,ping=null,audio;
const labels={idle:'अपने कोने में',listen:'सुन रहा है',knock:'काँच पर दो हल्की थपकियाँ',rest:'सो रहा है'};
function set(m){mode=m;started=clock;stage.dataset.mode=m;state.value=labels[m];if(m==='knock')hit=-1;}
function softTap(){
  if(!sound.checked||!audio||audio.state!=='running')return;
  const a=audio.currentTime, o=audio.createOscillator(),g=audio.createGain();
  o.type='sine';o.frequency.setValueAtTime(440,a);o.frequency.exponentialRampToValueAtTime(250,a+.055);
  g.gain.setValueAtTime(.001,a);g.gain.linearRampToValueAtTime(.02,a+.008);g.gain.exponentialRampToValueAtTime(.0001,a+.075);o.connect(g);g.connect(audio.destination);o.start(a);o.stop(a+.085);
}
function interact(m){
 lastTouch=clock;if(sound.checked){audio??=new AudioContext();audio.resume().catch(()=>{});}
 if(m==='knock'&&mode==='knock')return;set(m);
}
document.querySelector('#touch').addEventListener('click',()=>interact('listen'));
document.querySelector('.controls').addEventListener('click',e=>{if(e.target.dataset.act)interact(e.target.dataset.act);});
set('idle');stage.dataset.ready='true';
function render(now){
  requestAnimationFrame(render);const dt=Math.min(50,Math.max(0,now-old));old=now;
  if(document.hidden)return;clock+=dt;
  if(clock>=nextBlink){blinkEnd=clock+145+(Math.random()*120);nextBlink=clock+2800+Math.random()*5700;}
  if(clock>=nextLook){lookEnd=clock+1000;nextLook=clock+7000+Math.random()*8900;}
  if(mode==='idle'&&clock-lastTouch>=52000)set('rest');
  if(mode==='listen'&&clock-started>1750)set('idle');
  if(mode==='knock'&&clock-started>1590)set('idle');
  const t=clock-started;
  let i=mode==='rest'?5:mode==='listen'||(mode==='idle'&&clock<lookEnd)?2:clock<blinkEnd?1:0;
  if(mode==='knock'){
    i=t<290?2:t<525?3:t<692?4:t<880?3:t<1044?4:t<1270?3:0;
    if(i===4&&hit!== (t<800?0:1)){hit=t<800?0:1;ringAt=clock;softTap();}
  }
  const f=frames[i], base=frames[0], maxW=Math.min(98,w*.245), scale=maxW/Math.max(...frames.slice(0,5).map(x=>x.w)), size=f.w*scale;
  const x=w-maxW*.60,y=h-Math.max(43,h*.114);
  const breath=1+(.012*Math.sin(clock/(mode==='rest'?920:735)));
  context.setTransform(dpr,0,0,dpr,0,0);context.clearRect(0,0,w,h);
  const shade=context.createRadialGradient(x,y+1,0,x,y+1,maxW*.53);shade.addColorStop(0,'#39302743');shade.addColorStop(1,'#39302700');context.save();context.translate(x,y);context.scale(1,.23);context.translate(-x,-y);context.fillStyle=shade;context.fillRect(x-maxW,y-maxW,maxW*2,maxW*2);context.restore();
  context.drawImage(sheet,f.x,f.y,f.w,f.h,x-size*.54,y-f.h*scale*breath,size,f.h*scale*breath);
  if(i===4)ping={x:x+size*.11,y:y-f.h*scale*.49};
  if(ping&&clock-ringAt<240){const u=(clock-ringAt)/240;context.beginPath();context.ellipse(ping.x,ping.y,4+u*12,3+u*8,0,0,Math.PI*2);context.strokeStyle='rgba(255,255,255,'+(0.66*(1-u))+')';context.lineWidth=1.1;context.stroke();}
  stage.dataset.pose=String(i);stage.dataset.petWidth=String(Math.round(size));
}
requestAnimationFrame(render);
