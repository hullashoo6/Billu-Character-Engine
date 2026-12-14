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


 await send('Emulation.setDeviceMetricsOverride',{width:430,height:820,deviceScaleFactor:1,mobile:false});
 await send('Page.navigate',{url:url+'rig-v2?manual=1&capture=1'});
 await wait(async()=>await ev("document.querySelector('#stage')?.dataset.ready==='true' && typeof billuFrame==='function'"),60);
 const dir=path.join(root,'previews','v2','frames');await fs.mkdir(dir,{recursive:true});
 await ev("document.querySelector('#auto').checked=false;document.querySelector('#detail').checked=true;document.querySelector('#detail').dispatchEvent(new Event('change'));billuFrame(1);true");
 const seq=[[0,'Idle','A quiet moment'],[21,'Listen','Notices you'],[44,'Knock','Two light taps'],[89,'Walk','Walk'],[116,'Jump','Jump'],[140,'Dance','Playful sway'],[180,'Sleep','Settle down']];
 const N=239;let label=seq[0][2];await ev(`window.out=document.createElement('canvas');out.width=540;out.height=712;window.ox=out.getContext('2d');true`);
 for(let i=0;i<N;i++){
   const event=seq.find(x=>x[0]===i);if(event){label=event[2];await ev('document.querySelector("[data-action='+event[1]+']").click();true');}
   const t=1+(i+1)*1000/15;
   const expr=`(()=>{billuFrame(${t-1000/30});billuFrame(${t});const c=document.querySelector('#stage canvas'); const g=ox.createLinearGradient(0,0,540,712);g.addColorStop(0,'#f3deca');g.addColorStop(1,'#ead2b8');ox.fillStyle=g;ox.fillRect(0,0,540,712);ox.drawImage(c,30,70,480,568);ox.fillStyle='#422c21';ox.font='bold 28px Segoe UI';ox.fillText('BILLU',30,56);ox.font='16px Segoe UI';ox.fillText(${JSON.stringify(label)},32,666);ox.fillStyle='#7e6356';ox.font='13px Segoe UI';ox.fillText('Real-time 3D  /  Character preview',32,685); return out.toDataURL('image/jpeg',.88).split(',')[1];})()`;
   const p=await ev(expr);if(!p)throw Error('Missing frame '+i);
   await fs.writeFile(path.join(dir,`frame-${String(i).padStart(4,'0')}.jpg`),Buffer.from(p,'base64'));
 }
 console.log('Rendered',N,'controlled frames. Browser errors:',issues);if(issues.length)throw Error(issues.join(' / '));

 await send('Browser.close').catch(()=>{});
}catch(e){console.error(e);process.exitCode=1;}
finally{ws?.close();child.kill();await sleep(500);if(path.dirname(profiles)===cache&&path.basename(profiles).startsWith('smoke-profile-'))await fs.rm(profiles,{recursive:true,force:true}).catch(()=>{});}






