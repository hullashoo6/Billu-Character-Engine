import http from 'node:http';
import fs from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
const root = new URL('../',import.meta.url);
const routes = {
  '/rig-v2':['viewer/rig-v2.html','text/html; charset=utf-8'],
  '/rig-v2.css':['viewer/rig-v2.css','text/css; charset=utf-8'],
  '/rig-v2.mjs':['viewer/rig-v2.mjs','text/javascript; charset=utf-8'],
  '/billu-rigged.glb':['exports/rigged-v2/Billu-Rigged.glb','model/gltf-binary'],

  '/pocket.css':['viewer/pocket.css','text/css; charset=utf-8'],
  '/pocket.mjs':['viewer/pocket.mjs','text/javascript; charset=utf-8'],
  '/billu-study.png':['assets/source/billu-study.png','image/png'],
  '/rig-study':['viewer/index.html','text/html; charset=utf-8'],

  '/':['viewer/pocket.html','text/html; charset=utf-8'],
  '/app.mjs':['viewer/app.mjs','text/javascript; charset=utf-8'],
  '/behavior.mjs':['engine/behavior.mjs','text/javascript; charset=utf-8'],
  '/style.css':['viewer/style.css','text/css; charset=utf-8'],
  '/billu.glb':['exports/android/billu-ginger.glb','model/gltf-binary'],
  '/three.module.js':['node_modules/three/build/three.module.js','text/javascript'],
  '/three.core.js':['node_modules/three/build/three.core.js','text/javascript'],
  '/addons/loaders/GLTFLoader.js':['node_modules/three/examples/jsm/loaders/GLTFLoader.js','text/javascript'],
  '/addons/utils/BufferGeometryUtils.js':['node_modules/three/examples/jsm/utils/BufferGeometryUtils.js','text/javascript'],
  '/addons/utils/SkeletonUtils.js':['node_modules/three/examples/jsm/utils/SkeletonUtils.js','text/javascript']
};
http.createServer(async (req,res)=>{
 const path=new URL(req.url,'http://127.0.0.1').pathname; if(path==='/favicon.ico'){res.writeHead(204);res.end();return;} const route=Object.hasOwn(routes,path)?routes[path]:null;
 if(req.method!=='GET'||!route){res.writeHead(404);res.end('Not found');return;}
 try{const data=await fs.readFile(fileURLToPath(new URL(route[0],root)));res.writeHead(200,{'Content-Type':route[1],'X-Content-Type-Options':'nosniff','Cache-Control':'no-store'});res.end(data);}
 catch{res.writeHead(404);res.end('Missing local asset');}
}).listen(Number(process.env.BILLU_PORT||8421),'127.0.0.1',()=>console.log('Billu preview: http://127.0.0.1:'+(process.env.BILLU_PORT||8421)));





