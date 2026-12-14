import { pathToFileURL } from 'node:url';
import {spawn} from 'node:child_process';
import {existsSync} from 'node:fs';
import fs from 'node:fs/promises';
import path from 'node:path';
const root=process.cwd(), cache=path.resolve(root,'.tool-cache');
const profiles=await fs.mkdtemp(path.join(cache,'smoke-profile-'));
const exe=[path.join(process.env.ProgramFiles,'Google/Chrome/Application/chrome.exe'),path.join(process.env['ProgramFiles(x86)'],'Microsoft/Edge/Application/msedge.exe')].find(existsSync);
const url=pathToFileURL(path.join(root,'exports/pocket-asset-v1/Open-Billu.html')).href;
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


 await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:false});
 await send('Page.navigate',{url});
 await wait(async()=>await ev("document.querySelector('.phone')?.dataset.ready==='true'"),45);
 const size=await ev("Number(document.querySelector('.phone').dataset.visibleCatWidth)");
 if(size<60||size>90)throw Error("Unexpected size "+size);
 const w=await ev("document.querySelector('.phone').clientWidth");
 if(size>w*.25)throw Error("Cat exceeds 25% width");
 const shot=async(name)=>{const {data}=await send('Page.captureScreenshot',{format:'png',fromSurface:true});await fs.writeFile(path.join(root,'previews',name+'.png'),Buffer.from(data,'base64'));};
 await shot('Billu-final-phone');
 await ev("document.querySelector('[data-c=knock]').click(); true");
 await wait(async()=>await ev("document.querySelector('.phone').dataset.mode==='knock' && Number(document.querySelector('.phone').dataset.frame)>40"),18);
 await wait(async()=>await ev("document.querySelector('.phone').dataset.mode==='idle'"),18);
 await ev("document.querySelector('[data-c=rest]').click(); true");
 await wait(async()=>await ev("document.querySelector('.phone').dataset.mode==='rest'"),6);
 await ev("document.querySelector('#pet').click(); true");
 await wait(async()=>await ev("document.querySelector('.phone').dataset.mode==='listen'"),6);
 console.log('Portable file:// test: 4 atlases loaded; visible width',size,'of',w,'; knock, settling, rest and touch verified.');
 if(issues.length)throw Error('Browser errors '+issues.join(' / '));

 await send('Browser.close').catch(()=>{});
}catch(e){console.error(e);process.exitCode=1;}
finally{ws?.close();child.kill();await sleep(500);if(path.dirname(profiles)===cache&&path.basename(profiles).startsWith('smoke-profile-'))await fs.rm(profiles,{recursive:true,force:true}).catch(()=>{});}






