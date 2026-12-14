import * as T from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const states=[['Idle','रुको'],['Walk','चलो'],['Run','दौड़ो'],['Sit','बैठो'],['Sleep','सो जाओ'],['Wake','जागो'],['Stretch','अंगड़ाई लो'],['Jump','कूदो'],['Groom','साफ़ करो'],['Play','खेलो'],['Dance','नाचो'],['Listen','सुनो'],['Knock','काँच थपथपाओ'],['Meow','म्याऊँ']];
const cleaned=s=>s.normalize('NFC').toLowerCase().trim().replace(/^(बिल्लू|billu)[,\s]+/u,'').replace(/[।.!?]+$/u,'').trim();
const aliases=new Map(states.flatMap(([id,hi])=>[[id.toLowerCase(),id],[hi,id]]));for(const [a,b] of [['knock','Knock'],['ठक ठक','Knock'],['आराम करो','Sleep'],['दौडो','Run'],['उठो','Wake'],['बैठ जाओ','Sit'],['बस','Idle']])aliases.set(a,b);
const stage=document.querySelector('#stage'),status=document.querySelector('#state'),auto=document.querySelector('#auto'),detail=document.querySelector('#detail');
try{
const renderer=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:location.search.includes('capture=1')});renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));renderer.setClearColor(0x000000,0);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.10;stage.append(renderer.domElement);
const scene=new T.Scene(),camera=new T.OrthographicCamera();camera.position.set(0,.28,4);camera.lookAt(0,.28,0);
scene.add(new T.HemisphereLight(0xffefe3,0x8c6b50,2.1));const add=(p,c,e)=>{const l=new T.DirectionalLight(c,e);l.position.set(...p);scene.add(l);};add([-1,2,2],0xffe1b5,2.6);add([1,0,1],0xc8d9f2,.8);add([.2,2,-1],0xffffff,1.35);
const pet=new T.Group();scene.add(pet); const holder=new T.Group();pet.add(holder);
const shadowCanvas=document.createElement('canvas');shadowCanvas.width=shadowCanvas.height=64;
const sx=shadowCanvas.getContext('2d'), gradient=sx.createRadialGradient(32,32,1,32,32,31);
gradient.addColorStop(0,'rgba(72,44,24,.28)');gradient.addColorStop(1,'rgba(72,44,24,0)');sx.fillStyle=gradient;sx.fillRect(0,0,64,64);
const shadow=new T.Sprite(new T.SpriteMaterial({map:new T.CanvasTexture(shadowCanvas),transparent:true,depthWrite:false}));shadow.scale.set(.54,.045,1);shadow.position.set(0,.017,-.6);pet.add(shadow);
const glass=document.createElement('span');glass.className='glass';glass.setAttribute('aria-hidden','true');stage.append(glass);
let tapIndex=0;const pawPos=new T.Vector3();
const model=await new GLTFLoader().loadAsync('/billu-rigged.glb');holder.add(model.scene);holder.rotation.y=-.34;const mixer=new T.AnimationMixer(model.scene);
const clips=new Map(model.animations.map(x=>[x.name,mixer.clipAction(x)]));
const paw=model.scene.getObjectByName("FrontPawR")||model.scene.getObjectByName("Front.Paw.R")||model.scene.getObjectByName("Front_Paw_R");
let mode='Idle',action=null,w=0,h=0,clock=0,last=0,start=0,due=0,next=5700,x=0,dir=-1,heading=-.34,queued=null,rest=false;
const labels=new Map(states), loops=new Set(['Idle','Walk','Run','Trot','Sleep']);const ls=n=>labels.get(n)||({'LieDown':'लेट रहा है','Stand':'उठ रहा है','EarFlick':'सुन रहा है','Touch':'ध्यान दे रहा है'}[n]||n);
let uvx=0,uvy=0;
function size(){w=stage.clientWidth;h=stage.clientHeight;renderer.setSize(w,h,false);const xscale=detail.checked?.88:Math.max(1.65,w*.0066);const ys=xscale*h/w;camera.left=-xscale/2;camera.right=xscale/2;camera.top=ys/2;camera.bottom=-ys/2;camera.updateProjectionMatrix();}
new ResizeObserver(size).observe(stage);detail.onchange=()=>{size();if(detail.checked)x=0;};size();
function play(name,finish=null){
 if(!clips.has(name)){status.value='यह हरकत उपलब्ध नहीं है';return;}
 const b=clips.get(name);tapIndex=0;mode=name;queued=finish;start=clock;stage.dataset.mode=name;status.value=ls(name);
 if(b!==action){if(action)action.fadeOut(.20);action=b;b.reset().fadeIn(.20).play();}else b.reset().play();
 b.setLoop(loops.has(name)?T.LoopRepeat:T.LoopOnce,loops.has(name)?Infinity:1);b.clampWhenFinished=!loops.has(name);
 due=(name==='Run'?3800:name==='Walk'?5200:name==='Idle'||name==='Sleep'?Infinity:Math.max(100,b.getClip().duration*1000-35));
 next=clock+4800+Math.random()*7500;
}
function request(n){
 if(n==='Sleep'){if(!rest){rest=true;play('LieDown','Sleep');}return;}
 if(rest){rest=false;play('Wake',n==='Wake'?'Idle':n);return;}
 if(mode==='Sit'&&['Idle','Walk','Run','Jump','Play','Dance','Knock'].includes(n)){play('Stand',n);return;}
 play(n==='Wake'?'Idle':n);
}
for(const [n,h] of states){const b=document.createElement('button');b.textContent=h;b.dataset.action=n;document.querySelector('#controls').append(b);}
document.querySelector('#controls').onclick=e=>{if(e.target.dataset.action)request(e.target.dataset.action);};
document.querySelector('#cmd').onsubmit=e=>{e.preventDefault();const v=aliases.get(cleaned(document.querySelector('#line').value));if(v)request(v);else status.value='कमांड समझ नहीं आई';};
renderer.domElement.onpointerdown=e=>{const a=renderer.domElement.getBoundingClientRect(),px=e.clientX-a.left,py=e.clientY-a.top;if(Math.abs(px-uvx)<Math.min(59,w*.16)&&py>=uvy-110&&py<=uvy+10)request('Touch');};
const anchor=new T.Vector3();play('Idle');stage.dataset.ready='true';stage.dataset.animationCount=clips.size;
const frame=t=>{
 const dt=last?Math.min(.04,(t-last)/1000):0;last=t;if(document.hidden)return;clock+=dt*1000;
 if(clock-start>=due){if(mode==='Sit'){due=Infinity;}else play(queued||'Idle');}
 if(auto.checked&&mode==='Idle'&&clock>next){const arr=['EarFlick','TailFlick','Listen','LookLeft','LookRight'];play(arr[Math.floor(Math.random()*arr.length)]);}
 const wide=camera.right, home=detail.checked?0:wide*.60, floor=detail.checked?.04:camera.bottom+.28+.19;
 if(mode==='Walk'||mode==='Run'){const speed=mode==='Run'?.58:.27;if(x>wide*.12)dir=-1;if(x<-wide*1.17)dir=1;x+=dir*speed*dt;}
 else if(detail.checked)x+=(0-x)*Math.min(1,dt*4);
 const yaw=(mode==='Walk'||mode==='Run')?dir*1.28:-.41;heading+=(yaw-heading)*Math.min(1,dt*5);
 pet.position.set(home+x,floor,0);holder.rotation.y=heading;mixer.update(dt);
 anchor.set(pet.position.x,floor,0).project(camera);uvx=(anchor.x*.5+.5)*w;uvy=(-anchor.y*.5+.5)*h;
  if(mode==='Knock'&&paw&&tapIndex<2&&clock-start>=[1320,1810][tapIndex]){
   ++tapIndex;pet.updateMatrixWorld(true);paw.getWorldPosition(pawPos);pawPos.project(camera);
   glass.style.left=((pawPos.x*.5+.5)*w)+'px';glass.style.top=((-pawPos.y*.5+.5)*h)+'px';
   glass.classList.remove('tap');void glass.offsetWidth;glass.classList.add('tap');
 }
stage.dataset.x=String(uvx);renderer.render(scene,camera);}; if(location.search.includes('manual=1'))window.billuFrame=frame;else renderer.setAnimationLoop(frame);
}catch(e){status.value='3D नमूना नहीं खुला: '+e.message;console.error(e);}




