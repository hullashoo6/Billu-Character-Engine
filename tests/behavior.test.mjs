import test from 'node:test';
import assert from 'node:assert/strict';
import {Behavior,command} from '../engine/behavior.mjs';
test('Hindi and exact commands',()=>{for(const [s,a] of [['बिल्लू, दौड़ो।','run'],['बिल्लू, नाचो।','dance'],['सो जाओ','doze'],['बिल्लू, रुको','idle'],['दौड़ो और कुछ और','null']])assert.equal(command(s),a==='null'?null:a);});
test('interrupt and return to idle',()=>{const b=new Behavior(0,()=>0);assert.ok(b.set('run',3));assert.ok(b.set('idle',5));assert.equal(b.state,'idle');b.set('listen',50);assert.equal(b.tick(3851,false),'idle');});
test('auto cadence and disabled auto',()=>{const b=new Behavior(0,()=>0);assert.equal(b.tick(9000,false),null);assert.equal(b.tick(9000,true),'listen');assert.equal(b.tick(9001,true),null);assert.equal(b.tick(13000,true),'idle');});
