export const actions = { idle:'Idle', walk:'Walk', run:'Run', sit:'Sit', meow:'Meow', listen:'Listen', dance:'Dance', doze:'Doze' };
export const aliases = [
 [/^(रुको|बस|stop)$/u,'idle'],[/^(दौड़ो|दौडो|भागो|run)$/u,'run'],[/^(चलो|walk)$/u,'walk'],
 [/^(बैठो|बैठ जाओ|sit)$/u,'sit'],[/^(म्याऊँ|म्याऊं|म्याऊ|बोलो|meow)$/u,'meow'],
 [/^(सुनो|listen)$/u,'listen'],[/^(नाचो|डांस करो|dance)$/u,'dance'],
 [/^(आराम करो|सो जाओ|doze)$/u,'doze'],[/^(जागो|उठो|wake)$/u,'idle']
];
export function command(text){const cleaned=String(text).normalize('NFC').toLowerCase().trim().replace(/^(बिल्लू|बिल्‍लू|billu)[,，\s]+/u,'').replace(/[.!?।]+$/u,'').trim();return aliases.find(([re])=>re.test(cleaned))?.[1]??null;}
export class Behavior {
 constructor(now=0,random=Math.random){this.random=random;this.state='idle';this.until=Infinity;this.next=now+8000;}
 set(state,now){if(!Object.hasOwn(actions,state))return false;this.state=state; this.until=now+({idle:9000,walk:4100,run:3800,sit:4800,meow:1600,listen:3800,dance:6900,doze:12500}[state]);this.next=this.until+4000+this.random()*3500;return true;}
 tick(now,auto=true){if(this.state!=='idle'&&now>=this.until){this.state='idle';return 'idle';}
 if(auto&&this.state==='idle'&&now>=this.next){const x=['listen','walk','sit','doze'][Math.floor(this.random()*4)];this.set(x,now);return x;}return null;}
}
