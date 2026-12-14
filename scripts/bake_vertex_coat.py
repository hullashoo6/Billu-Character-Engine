import hashlib,struct
from adapt_coat import ROOT,access,decode,encode,smooth
p=ROOT/'assets/source/orange-tabby.glb'
g,b=decode(p)
def blob(x,y,z,c,r):
    q=sum(((v-u)/d)**2 for v,u,d in zip((x,y,z),c,r))
    return smooth((1.34-q)/.54)
def white(x,y,z):
    paws=1-smooth((y-(.036 if z>0 else .028))/.019) if abs(z)>.069 else 0
    chest=blob(x,y,z,(0,.188,.133),(.053,.072,.077))*smooth((z-.075)/.028)
    muzzle=max(blob(x,y,z,(.016,.226,.248),(.027,.024,.036)),blob(x,y,z,(-.016,.226,.248),(.027,.024,.036)))
    chin=blob(x,y,z,(0,.205,.228),(.029,.032,.037))
    return max(paws,chest,muzzle,chin)
prim=g['meshes'][0]['primitives'][0]; attrs=prim['attributes']
pos=access(g,b,attrs['POSITION']);colors=access(g,b,attrs['COLOR_0'])
a=g['accessors'][attrs['COLOR_0']];v=g['bufferViews'][a['bufferView']]
offset=v.get('byteOffset',0)+a.get('byteOffset',0)
for i,(point,color) in enumerate(zip(pos,colors)):
    m=white(*point)
    # Source COLORS_0 carry the orange stripes; preserve them outside white patches.
    pale=tuple(max(0,min(65535,int(k+(color[0]-38000)*.12))) for k in (60500,57200,52600))
    final=[round((1-m)*x+m*y) for x,y in zip(color[:3],pale)]
    struct.pack_into('<4H',b,offset+i*v['byteStride'],*final,color[3])
g['asset']['copyright']+='; Billu coat adaptation'
g['asset']['extras'].update({'title':'Billu, ginger and white','modifications':'Vertex-baked ginger-and-white coat markings.','sourceAssetSha256':hashlib.sha256(p.read_bytes()).hexdigest()})
g['materials'][1].pop('extensions',None);g.pop('extensionsUsed',None)
g.setdefault('scene',0)
encode(g,b,ROOT/'exports/android/billu-ginger.glb')
