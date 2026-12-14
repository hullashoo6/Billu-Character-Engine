import concurrent.futures, hashlib, os, subprocess, sys, tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]; cache=root/'.tool-cache'
v='4.5.17'; name=f'blender-{v}-windows-x64.zip'
url=f'https://download.blender.org/release/Blender4.5/{name}'
size=398351060; step=4*1024*1024
curl=str(Path(os.environ['SystemRoot'])/'System32/curl.exe')
with tempfile.TemporaryDirectory(prefix='blender-ranges-',dir=cache) as temp:
    tmp=Path(temp)
    def part(start):
        end=min(start+step,size)-1; path=tmp/f'{start}.part'
        res=subprocess.run([curl,'-fLsS','--retry','3','--max-time','95','--range',f'{start}-{end}','--output',str(path),url],capture_output=True)
        if res.returncode or not path.exists() or path.stat().st_size!=end-start+1:
            raise RuntimeError(f'range {start}-{end}: {res.stderr.decode(errors="replace")} {path.stat().st_size if path.exists() else 0}')
        return path
    digest=hashlib.sha256(); target=cache/('verified-'+name)
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool, target.open('wb') as fout:
        for i,path in enumerate(pool.map(part,range(0,size,step)),1):
            data=path.read_bytes();digest.update(data);fout.write(data);path.unlink()
            if i%8==0: print(f'Downloaded {i} ranges',flush=True)
    expected=next(x.split()[0] for x in (cache/f'blender-{v}.sha256').read_text().splitlines() if x.endswith(name))
    if digest.hexdigest().lower()!=expected.lower():
        target.unlink()
        raise RuntimeError('Invalid checksum')
    print('Verified SHA256',digest.hexdigest(),flush=True)
    subprocess.run([str(Path(os.environ['SystemRoot'])/'System32/tar.exe'),'-xf',str(target),'-C',str(cache)],check=True)
    target.unlink()

