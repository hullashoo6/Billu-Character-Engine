import {readFile,writeFile} from 'node:fs/promises';
import {validateBytes} from 'gltf-validator';
const f=new URL('../exports/android/billu-ginger.glb',import.meta.url);
const r=await validateBytes(new Uint8Array(await readFile(f)),{uri:'billu-ginger.glb',maxIssues:100});
await writeFile(new URL('../documentation/GLB-validation.json',import.meta.url),JSON.stringify(r,null,2));
console.log(JSON.stringify({errors:r.issues.numErrors,warnings:r.issues.numWarnings,info:r.info},null,2));
process.exitCode=r.issues.numErrors?1:0;
