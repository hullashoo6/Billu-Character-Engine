import math,struct
from adapt_coat import ROOT,decode,encode,access
p=ROOT/'exports/android/billu-ginger.glb';g,b=decode(p)
nodes={n['name']:i for i,n in enumerate(g['nodes'])}
def quat(x,y,z):
    x,y,z=[math.radians(t)/2 for t in (x,y,z)]
    X,Y,Z=math.sin(x),math.sin(y),math.sin(z)
    a,c,d=math.cos(x),math.cos(y),math.cos(z)
    return (X*c*d-a*Y*Z,a*Y*d+X*c*Z,a*c*Z-X*Y*d,a*c*d+X*Y*Z)
def mul(q,r):
    x,y,z,w=q;a,c,d,f=r
    return (w*a+x*f+y*d-z*c,w*c-x*d+y*f+z*a,w*d+x*c-y*a+z*f,w*f-x*a-y*c-z*d)
def add_acc(vals,kind):
    while len(b)%4:b.append(0)
    raw=struct.pack('<'+'f'*sum(map(len,vals)),*(x for row in vals for x in row))
    idx=len(g['bufferViews']);g['bufferViews'].append({'buffer':0,'byteOffset':len(b),'byteLength':len(raw)});b.extend(raw)
    a={'bufferView':idx,'componentType':5126,'count':len(vals),'type':kind}
    if kind=='SCALAR':a.update({'min':[vals[0][0]],'max':[vals[-1][0]]})
    g['accessors'].append(a);return len(g['accessors'])-1
def make(name,duration,curves,base=None):
    anim={'name':name,'channels':[],'samplers':[]}
    base_channels={}
    if base:
        src=next(a for a in g['animations'] if a['name']==base)
        for c in src['channels']:
            n=g['nodes'][c['target']['node']]['name']; attr=c['target']['path']; sample=src['samplers'][c['sampler']]
            base_channels[(n,attr)]=access(g,b,sample['output'])[-1]
    times=[round(i*duration/40,6) for i in range(41)]
    t=add_acc([(x,) for x in times],'SCALAR')
    tracks=sorted(set(base_channels)|{(x,'rotation') for x in curves})
    for n,path in tracks:
        basis=base_channels.get((n,path),tuple(g['nodes'][nodes[n]].get(path,(0,0,0,1))))
        f=curves.get(n)
        vals=[mul(basis,quat(*f(i/40))) if path=='rotation' and f else basis for i in range(41)]
        out=add_acc(vals, 'VEC4' if path=='rotation' else 'VEC3')
        anim['channels'].append({'sampler':len(anim['samplers']),'target':{'node':nodes[n],'path':path}})
        anim['samplers'].append({'input':t,'output':out,'interpolation':'LINEAR'})
    g['animations'].append(anim)
tau=math.tau
make('Listen',3.2,{'Head':lambda t:(-5*math.sin(math.pi*t)**2,7*math.sin(tau*t),-4*math.sin(math.pi*t)**2),'Ear_L':lambda t:(-5*math.sin(math.pi*t)**2,8*math.sin(tau*t),0),'Ear_R':lambda t:(0,5*math.sin(tau*t+.4),4),'Tail3':lambda t:(0,9*math.sin(tau*t),0)})
make('Dance',2.25,{'Chest':lambda t:(1.8*math.sin(4*tau*t),2.4*math.sin(2*tau*t),2.0*math.sin(2*tau*t)),'Spine':lambda t:(0,2.6*math.sin(2*tau*t+.5),1.5*math.sin(2*tau*t+.4)),'Head':lambda t:(5*math.sin(4*tau*t),7*math.sin(2*tau*t+.35),6*math.sin(2*tau*t)),'Ear_L':lambda t:(3*math.sin(4*tau*t),0,0),'Ear_R':lambda t:(3*math.sin(4*tau*t+.6),0,0),'Tail2':lambda t:(0,14*math.sin(2*tau*t-.5),0),'Tail4':lambda t:(0,12*math.sin(2*tau*t-1),0)})
make('Doze',4.6,{'Head':lambda t:(10+1.8*math.sin(tau*t),0,3),'Neck2':lambda t:(4+1.1*math.sin(tau*t-.5),0,0),'Tail4':lambda t:(0,1.5*math.sin(tau*t),0)},base='Sit')

def knock_pose(t):
    keys=[(0,0),(.15,0),(.32,.63),(.43,1),(.53,.65),(.68,1),(.76,.66),(1,0)]
    for (a,x),(c,y) in zip(keys,keys[1:]):
        if t<=c:
            q=(t-a)/(c-a)
            return x+(y-x)*(q*q*(3-2*q))
    return 0
def tap(pitch,yaw=0,roll=0):
    return lambda t: tuple(x*knock_pose(t) for x in (pitch,yaw,roll))
make('Knock',1.55,{'Front_Upper_R':tap(-49,-4,4),'Front_Lower_R':tap(-37),'Front_Pastern_R':tap(21),'Front_Paw_R':tap(21,0,-9),'Chest':tap(-2,0,3),'Head':tap(5,3,-4),'Ear_R':tap(1,-6,0),'Tail3':tap(1,5,0)})

g['asset']['extras']['modifications']+=' Added Listen, Dance, seated Doze and Knock clips.'
encode(g,b,p)
print('Animations:',[x['name'] for x in g['animations']])

