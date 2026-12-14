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


 await send('Emulation.setDeviceMetricsOverride',{width:390,height:850,deviceScaleFactor:1,mobile:false});
 await send('Page.navigate',{url:url+'rig-v2'});
 await wait(async()=>await ev("document.querySelector('#stage')?.dataset.ready==='true'"),60);
 if(Number(await ev("document.querySelector('#stage').dataset.animationCount"))!==28)throw Error('Expected 28 playable clips');
 const act=async(n)=>{await ev('document.querySelector("[data-action='+n+']").click();true');await wait(async()=>await ev('document.querySelector("#stage").dataset.mode==='+JSON.stringify(n)),9);};
 const shot=async(name)=>{const {data}=await send('Page.captureScreenshot',{format:'png',fromSurface:true});await fs.writeFile(path.join(root,'previews','v2',name+'.png'),Buffer.from(data,'base64'));};
 await ev("document.querySelector('#auto').checked=false;true");
 await sleep(450);await shot('Billu-3D-phone');
 const x=await ev("Number(document.querySelector('#stage').dataset.x)");await act('Run');await sleep(640);
 const x2=await ev("Number(document.querySelector('#stage').dataset.x)");if(Math.abs(x2-x)<12)throw Error('Run did not move cat');
 await act('Idle');await act('Sleep').catch(async()=>{await wait(async()=>await ev("document.querySelector('#stage').dataset.mode==='Sleep'"),15);});await shot('Billu-3D-sleep');
 await act('Wake');await wait(async()=>await ev("document.querySelector('#stage').dataset.mode==='Idle'"),15);
 await ev("document.querySelector('#detail').click();true");await act('Knock');await sleep(1260);await shot('Billu-3D-knock');
 await act('Dance');await sleep(650);await shot('Billu-3D-dance');await act('Jump');await sleep(510);await shot('Billu-3D-jump');
 await act('Groom');await sleep(870);await shot('Billu-3D-groom');
 await ev("document.querySelector('#line').value='बिल्लू, रुको।';document.querySelector('#cmd').requestSubmit();true");await wait(async()=>await ev("document.querySelector('#stage').dataset.mode==='Idle'"),8);
 console.log('Verified 28 clips loaded; run moved',Math.round(Math.abs(x2-x)),'px; sleep, wake, knock, dance, jump, groom and Hindi stop triggered. Browser errors:',issues);
 if(issues.length)throw Error(issues.join(' / '));

 await send('Browser.close').catch(()=>{});
}catch(e){console.error(e);process.exitCode=1;}
finally{ws?.close();child.kill();await sleep(500);if(path.dirname(profiles)===cache&&path.basename(profiles).startsWith('smoke-profile-'))await fs.rm(profiles,{recursive:true,force:true}).catch(()=>{});}






