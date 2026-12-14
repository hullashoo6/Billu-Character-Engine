import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {Behavior, actions, command} from '/behavior.mjs';
const stage=document.querySelector('#stage'), msg=document.querySelector('#state'), auto=document.querySelector('#auto');
try{
 const scene=new T.Scene(), camera=new T.PerspectiveCamera(28,1,.02,30);
 camera.position.set(.87,.39,1.02);camera.lookAt(0,.16,0);
 const renderer=new T.WebGLRenderer({antialias:true,alpha:false});renderer.setClearColor(0x292f24);renderer.setPixelRatio(Math.min(devicePixelRatio||1,1.5));renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.14;
 stage.append(renderer.domElement);
 const size=()=>{renderer.setSize(stage.clientWidth,stage.clientHeight,false);camera.aspect=stage.clientWidth/stage.clientHeight;camera.updateProjectionMatrix();};new ResizeObserver(size).observe(stage);size();
 scene.add(new T.HemisphereLight(0xeef6ff,0x63482c,1.35));
 const key=new T.DirectionalLight(0xffdfad,2.55);key.position.set(-1,2,2);scene.add(key);
 const fill=new T.DirectionalLight(0xc7d8ff,1.2);fill.position.set(0,1,-2);scene.add(fill);
 const body=new T.Group();scene.add(body);
 const shadowCanvas=document.createElement('canvas');shadowCanvas.width=shadowCanvas.height=64;
 const cx=shadowCanvas.getContext('2d'), gr=cx.createRadialGradient(32,32,2,32,32,30);gr.addColorStop(0,'rgba(0,0,0,.64)');gr.addColorStop(1,'rgba(0,0,0,0)');cx.fillStyle=gr;cx.fillRect(0,0,64,64);
 const shadow=new T.Mesh(new T.PlaneGeometry(.32,.62),new T.MeshBasicMaterial({map:new T.CanvasTexture(shadowCanvas),transparent:true,depthWrite:false}));shadow.rotation.x=-Math.PI/2;shadow.position.y=-.012;body.add(shadow);
 const model=await new GLTFLoader().loadAsync('/billu.glb');body.add(model.scene);
 const mixer=new T.AnimationMixer(model.scene);
 const clips=new Map(model.animations.map(c=>[c.name,mixer.clipAction(c)]));
 const bh=new Behavior(performance.now()); let active=null, elapsed=0, old=performance.now(), heading=-.24; body.rotation.y=heading;
 const display={idle:'चुपचाप · Idle',walk:'चल रहा है · Walk',run:'दौड़ रहा है · Run',sit:'बैठ रहा है · Sit',listen:'सुन रहा है · Listen',meow:'म्याऊँ · Meow',dance:'नाच रहा है · Dance',doze:'आराम कर रहा है · Doze'};
 function play(s){const next=clips.get(actions[s]);if(!next){msg.value='Not yet available';return;}if(next!==active){ if(active)active.fadeOut(.24);next.reset().fadeIn(.24).play();active=next; }else if(['sit','meow'].includes(s)){next.reset().play();}
 if(['sit','meow'].includes(s)){next.setLoop(T.LoopOnce,1);next.clampWhenFinished=true;}else{next.setLoop(T.LoopRepeat,Infinity);next.clampWhenFinished=false;}
 elapsed=0;msg.value=display[s];stage.dataset.action=s;
 }
 function request(s){if(!s){msg.value='Command not recognised';return;}bh.set(s,performance.now());play(s);}
 document.querySelector('#controls').addEventListener('click',e=>{if(e.target.dataset.action)request(e.target.dataset.action);});
 document.querySelector('#cmd').addEventListener('submit',e=>{e.preventDefault();request(command(document.querySelector('#line').value));});
 renderer.domElement.addEventListener('pointerdown',()=>request('listen'));
 play('idle');stage.dataset.ready='true';
 renderer.setAnimationLoop(now=>{if(document.hidden){old=now;return;}const dt=Math.min(.05,(now-old)/1000);old=now;elapsed+=dt;
 const next=bh.tick(now,auto.checked);if(next)play(next);
 if(bh.state==='walk'||bh.state==='run'){
   const speed=bh.state==='run'?.43:.24, dir=body.position.x>.45?-1:body.position.x<-.45?1:Math.sign(Math.sin(heading))||1;
   const goal=dir*(Math.PI/2);const d=Math.atan2(Math.sin(goal-heading),Math.cos(goal-heading));heading+=d*Math.min(dt*5,1);
   body.position.x+=Math.sin(heading)*speed*dt;body.position.x=T.MathUtils.clamp(body.position.x,-.52,.52);
 }else{const d=Math.atan2(Math.sin(-.24-heading),Math.cos(-.24-heading));heading+=d*Math.min(dt*3,1);}
 body.rotation.y=heading;mixer.update(dt);renderer.render(scene,camera);
 });
}catch(e){msg.value='Preview failed: '+e.message;stage.dataset.error=e.message;console.error(e);}

