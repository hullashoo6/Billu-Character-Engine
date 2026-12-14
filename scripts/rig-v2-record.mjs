import {spawn} from 'node:child_process';
import {existsSync} from 'node:fs';
import fs from 'node:fs/promises';
import path from 'node:path';
const root=process.cwd(), cache=path.resolve(root,'.tool-cache');
const profiles=await fs.mkdtemp(path.join(cache,'smoke-profile-'));
const exe=[path.join(process.env.ProgramFiles,'Google/Chrome/Application/chrome.exe'),path.join(process.env['ProgramFiles(x86)'],'Microsoft/Edge/Application/msedge.exe')].find(existsSync);
const port=process.argv[2]||'8417', url='http://127.0.0.1:'+port+'/';
if(!exe)throw new Error('No Chromium found');
const child=spawn(exe,['--headless=new','--no-first-run','--disable-background-networking','--remote-debugging-address=127.0.0.1','--remote-debugging-port=0','--enable-unsafe-swiftshader','--use-angle=swiftshader','--user-data-dir='+profiles,'--window-size=1024,950','about:blank'],{windowsHide:true,stdio:'ignore'});
const sleep=(n)=>new Promise(r=>setTimeout(r,n));
const wait=async(fn,n=90)=>{for(let i=0;i<n;i++){try{const v=await fn();if(v)return v;}catch{}await sleep(300);}throw Error('Browser smoke timed out');};
let ws;
try{
 const dp=await wait(async()=> (await fs.readFile(path.join(profiles,'DevToolsActivePort'),'utf8')).split('\n')[0]);
 const tab=await wait(async()=> (await (await fetch('http://127.0.0.1:'+dp+'/json/list')).json()).find(x=>x.type==='page'));
 ws=new WebSocket(tab.webSocketDebuggerUrl);
 await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true});ws.addEventListener('error',j,{once:true});});
 let i=0; const pending=new Map(), issues=[];
 ws.addEventListener('message',e=>{const q=JSON.parse(e.data);if(q.method==='Runtime.exceptionThrown')issues.push(q.params.exceptionDetails.exception?.description??q.params.exceptionDetails.text);
 if(q.method==='Log.entryAdded'&&q.params.entry.level==='error')issues.push(q.params.entry.text);
 if(q.id&&pending.has(q.id)){const {resolve,reject}=pending.get(q.id);pending.delete(q.id);q.error?reject(Error(q.error.message)):resolve(q.result);}});
 const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++i;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});
 const ev=async(expression)=>(await send('Runtime.evaluate',{expression,returnByValue:true})).result?.value;
 await send('Runtime.enable');await send('Log.enable');await send('Page.enable');


 await send('Emulation.setDeviceMetricsOverride',{width:480,height:800,deviceScaleFactor:1,mobile:false});
 await send('Page.navigate',{url:url+'rig-v2?capture=1'});
 await wait(async()=>await ev("document.querySelector('#stage')?.dataset.ready==='true'"),60);
 const expression=`(async()=>{const stage=document.querySelector('#stage'),source=stage.querySelector('canvas');
  document.querySelector('#auto').checked=false; document.querySelector('#detail').click();
  const canvas=document.createElement('canvas');canvas.width=540;canvas.height=712;const ctx=canvas.getContext('2d');
  const stream=canvas.captureStream(24);const rec=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp8',videoBitsPerSecond:1700000});
  const parts=[];rec.ondataavailable=e=>parts.push(e.data);const done=new Promise(r=>rec.onstop=r);let handle=0,label='Idle';
  function repaint(){const g=ctx.createLinearGradient(0,0,540,712);g.addColorStop(0,'#f4ddc8');g.addColorStop(1,'#ead0b5');ctx.fillStyle=g;ctx.fillRect(0,0,540,712);
    ctx.drawImage(source,45,84,450,548);ctx.fillStyle='#432d24';ctx.font='bold 28px Segoe UI';ctx.fillText('BILLU',33,56);ctx.font='16px Segoe UI';ctx.fillText(label,34,666);ctx.fillStyle='#846451';ctx.font='13px Segoe UI';ctx.fillText('Real-time 3D • Windows preview',34,686);
    handle=requestAnimationFrame(repaint);}
  repaint();rec.start();
  for(const [a,l,n] of [['Idle','A quiet moment',1300],['Listen','Notices you',1550],['Knock','Two light taps',3050],['Walk','Walk',1600],['Idle','Settle',420],['Jump','Jump',1520],['Dance','Playful sway',2450],['Sleep','Lie down and rest',4350]]){
    document.querySelector('[data-action='+a+']').click();label=l;await new Promise(r=>setTimeout(r,n));}
  rec.stop();await done;cancelAnimationFrame(handle);for(const t of stream.getTracks())t.stop();
  if(!parts.some(x=>x.size))throw Error('No video frames');
  return await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(new Blob(parts,{type:'video/webm'}));});})()`;
 const res=await send('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});const rec=res.result?.value;
 if(!rec)throw Error(res.exceptionDetails?.exception?.description||'No recording returned');
 await fs.writeFile(path.join(root,'previews','v2','Billu-3D-review.webm'),Buffer.from(rec.slice(rec.indexOf(',')+1),'base64'));
 console.log('Rendered a real-time preview; browser errors:',issues);
 if(issues.length)throw Error(issues.join(' / '));

 await send('Browser.close').catch(()=>{});
}catch(e){console.error(e);process.exitCode=1;}
finally{ws?.close();child.kill();await sleep(500);if(path.dirname(profiles)===cache&&path.basename(profiles).startsWith('smoke-profile-'))await fs.rm(profiles,{recursive:true,force:true}).catch(()=>{});}






