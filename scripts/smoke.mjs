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
 await send('Emulation.setDeviceMetricsOverride',{width:1024,height:950,deviceScaleFactor:1,mobile:false});
 await send('Page.navigate',{url});
 try{await wait(async()=>await ev("document.querySelector('#stage')?.dataset.ready==='true'"),40);}catch(e){console.error(await ev("document.querySelector('#state')?.textContent"),issues);throw e;}
 await ev("document.querySelector('#auto').checked=false; true");
 const snap=async name=>{
   const {data}=await send('Page.captureScreenshot',{format:'png',fromSurface:true});await fs.writeFile(path.join(root,'previews',name+'.png'),Buffer.from(data,'base64'));
 };
 await sleep(750);await snap('billu-preview');
 for(const [a,c] of [['run','बिल्लू, दौड़ो।'],['dance','बिल्लू, नाचो।'],['doze','आराम करो'],['idle','बिल्लू, रुको।']]){
   await ev('document.querySelector("#line").value='+JSON.stringify(c)+'; document.querySelector("#cmd").requestSubmit(); true');
   await wait(async()=>await ev('document.querySelector("#stage").dataset.action==='+JSON.stringify(a)),8);
   if(a==='dance'){await sleep(450);await snap('billu-dance');}
   if(a==='doze'){await sleep(450);await snap('billu-doze');}
 }
 if(process.env.BILLU_RECORD==='1'){
 const expression=`(async()=>{const canvas=document.querySelector('#stage canvas');const stream=canvas.captureStream(24);
 const type='video/webm;codecs=vp8'; const rec=new MediaRecorder(stream,{mimeType:type,videoBitsPerSecond:1900000});
 const parts=[]; rec.ondataavailable=e=>parts.push(e.data);const stopped=new Promise(r=>rec.onstop=r);rec.start();
 const delay=ms=>new Promise(r=>setTimeout(r,ms));
 for(const [a,t] of [['idle',1800],['listen',2000],['run',3300],['dance',2400],['doze',2200]]){
 document.querySelector('[data-action='+a+']').click();await delay(t);}
 rec.stop();await stopped;for(const t of stream.getTracks())t.stop();
 if(!parts.reduce((n,p)=>n+p.size,0))throw Error('No encoded frames'); return await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(new Blob(parts,{type}));});})()`;
 const rec=(await send('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true})).result?.value;
 if(!rec)throw Error('Recording missing');
 const [head,bytes]=rec.split(',');const ext=head.includes('video/mp4')?'mp4':'webm';
 await fs.writeFile(path.join(root,'previews','Billu-motion-preview.'+ext),Buffer.from(bytes,'base64'));
 console.log('Motion preview saved: '+ext);
 }
 console.log('3D model loaded; typed Hindi run, dance, doze and stop passed.');
 console.log('Browser errors:',issues);
 if(issues.some(x=>!String(x).includes('404')))process.exitCode=1;
 await send('Browser.close').catch(()=>{});
}catch(e){console.error(e);process.exitCode=1;}
finally{ws?.close();child.kill();await sleep(500);if(path.dirname(profiles)===cache&&path.basename(profiles).startsWith('smoke-profile-'))await fs.rm(profiles,{recursive:true,force:true}).catch(()=>{});}



