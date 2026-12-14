import json, struct
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
def decode(p):
    raw = p.read_bytes()
    magic, ver, total, jlen, jtype = struct.unpack_from('<5I',raw)
    assert (magic,ver,total,jtype)==(0x46546c67,2,len(raw),0x4e4f534a)
    off=20+jlen; blen,btype=struct.unpack_from('<2I',raw,off)
    assert btype==0x004e4942 and off+8+blen==total
    return json.loads(raw[20:off]),bytearray(raw[off+8:])
def encode(g,buf,p):
    g['buffers'][0]['byteLength']=len(buf)
    meta=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
    meta+=b' '*((-len(meta))%4); buf+=b'\0'*((-len(buf))%4)
    p.write_bytes(struct.pack('<5I',0x46546c67,2,28+len(meta)+len(buf),len(meta),0x4e4f534a)+meta+struct.pack('<2I',len(buf),0x004e4942)+buf)
def access(g,b,i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]
    kind={5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']]
    fmt='<'+kind*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    off=v.get('byteOffset',0)+a.get('byteOffset',0); stride=v.get('byteStride',struct.calcsize(fmt))
    return [struct.unpack_from(fmt,b,off+k*stride) for k in range(a['count'])]
def smooth(t):
    t=max(0,min(1,t)); return t*t*(3-2*t)

