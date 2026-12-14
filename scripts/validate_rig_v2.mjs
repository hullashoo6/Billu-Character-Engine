import fs from 'node:fs/promises';import {validateBytes} from 'gltf-validator';
const bytes=await fs.readFile('exports/rigged-v2/Billu-Rigged.glb');
const o=JSON.parse(bytes.subarray(20,20+bytes.readUInt32LE(12)));
const r=await validateBytes(new Uint8Array(bytes),{uri:'Billu-Rigged.glb',maxIssues:100});
await fs.writeFile('exports/rigged-v2/validation.json',JSON.stringify(r,null,2));
console.log({bytes:bytes.length,clips:o.animations.map(x=>x.name),joints:o.skins[0].joints.length,errors:r.issues.numErrors,warnings:r.issues.numWarnings,triangles:r.info.totalTriangleCount,warningTypes:[...new Set(r.issues.messages.map(x=>x.code))]});process.exitCode=r.issues.numErrors?1:0;
